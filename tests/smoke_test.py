#!/usr/bin/env python3
"""Headless smoke checks for the Streamlit AI data-analysis app.

Checks (no network, no API key required, app.py is compiled not executed):
  1. app.py exists
  2. requirements file parses (one requirement per line, if present)
  3. `python -m py_compile app.py` passes
  4. streamlit is importable (SKIP with a clear message if it is not)
  5. sample_data.csv is present with the expected header / row count

Usage:
  python3 smoke_test.py
  python3 smoke_test.py --app /path/to/app.py --requirements /path/to/requirements.txt
  python3 smoke_test.py fixtures/app.py --requirements fixtures/requirements.txt

Exit code: 0 = no FAILs (SKIP allowed), 1 = at least one FAIL.
"""

import argparse
import csv
import importlib.util
import py_compile
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent  # tests/ -> portfolio repo root

EXPECTED_COLUMNS = ["date", "product", "region", "units", "revenue"]


def find_default(candidates):
    for c in candidates:
        if c.exists():
            return c
    return None


def check_app_exists(app: Path):
    if app.is_file():
        return "PASS", f"app.py found: {app}"
    return "FAIL", f"app.py not found: {app}"


def check_py_compile(app: Path):
    if not app.is_file():
        return "SKIP", "skipped py_compile: app.py missing"
    # Compile to a temp .pyc so we don't leave __pycache__ next to the real app.
    with tempfile.TemporaryDirectory() as tmp:
        cfile = str(Path(tmp) / "app.pyc")
        try:
            py_compile.compile(str(app), cfile=cfile, doraise=True)
        except Exception as exc:  # PyCompileError or OSError
            return "FAIL", f"py_compile failed for {app}: {exc}"
    return "PASS", f"py_compile OK: {app}"


def _parse_requirement_line(line: str) -> bool:
    """Validate one requirements line without any third-party deps/network."""
    # packaging is often available alongside pip; use it if present.
    try:
        from packaging.requirements import Requirement

        Requirement(line)
        return True
    except ImportError:
        pass
    except Exception:
        return False
    # Fallback: name, optional [extras], optional version spec / marker / path.
    pattern = (
        r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[^\]]+\])?\s*"
        r"((===|==|>=|<=|~=|!=|>|<)[^;#\s]+)?\s*(;.*)?$"
    )
    if re.match(pattern, line):
        return True
    # Editable / VCS / direct-reference lines are also legitimate requirements.
    return bool(
        re.match(r"^(-e\s+|--editable\s+|https?://|git\+|file:)", line)
    )


def check_requirements(req: Path):
    if not req.is_file():
        return "SKIP", f"no requirements file found (looked for {req})"
    bad = []
    count = 0
    for raw in req.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            # blank / comment / pip options (-r, --index-url, ...) are not
            # package requirements themselves; comments handled, options skipped
            if line.startswith("-") and not line.startswith(("-e", "--editable")):
                continue
            if not line or line.startswith("#"):
                continue
        count += 1
        candidate = re.sub(r"\s+#.*$", "", line)  # strip inline comment
        if not _parse_requirement_line(candidate):
            bad.append(line)
    if bad:
        return "FAIL", f"{req}: unparseable line(s): {bad}"
    return "PASS", f"requirements parse OK: {req} ({count} requirement(s))"


def check_streamlit():
    if importlib.util.find_spec("streamlit") is None:
        return (
            "SKIP",
            "streamlit not installed in this environment - "
            "install with: pip install -r requirements.txt  (not needed for other checks)",
        )
    try:
        import streamlit

        version = getattr(streamlit, "__version__", "unknown")
        return "PASS", f"streamlit importable (version {version})"
    except Exception as exc:
        return "SKIP", f"streamlit present but failed to import ({exc}); run pip install -r requirements.txt"


def check_sample_data(path: Path):
    if not path.is_file():
        return "SKIP", f"sample data not found: {path} (regenerate: python3 make_sample.py)"
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            header = next(reader, None)
            rows = [r for r in reader if r]
    except Exception as exc:
        return "FAIL", f"sample data unreadable: {path}: {exc}"
    if header != EXPECTED_COLUMNS:
        return "FAIL", f"{path}: header {header} != expected {EXPECTED_COLUMNS}"
    if len(rows) < 25:
        return "FAIL", f"{path}: only {len(rows)} data row(s), expected >= 25"
    return "PASS", f"sample data OK: {path} ({len(rows)} rows, header {header})"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "app_positional", nargs="?", help="path to app.py (optional; see --app)"
    )
    parser.add_argument("--app", help="path to app.py")
    parser.add_argument(
        "--requirements",
        help="path to requirements.txt (default: searched near app.py / repo root)",
    )
    parser.add_argument(
        "--data",
        default=str(HERE.parent / "samples" / "sample_data.csv"),
        help="path to sample_data.csv (default: samples/sample_data.csv in repo root)",
    )
    args = parser.parse_args(argv)

    app_arg = args.app or args.app_positional
    if app_arg:
        app = Path(app_arg).expanduser()
        if not app.is_absolute():
            app = (Path.cwd() / app).resolve()
    else:
        app = find_default(
            [
                Path.cwd() / "app.py",
                REPO_ROOT / "app.py",
                REPO_ROOT / "ai-agent-portfolio" / "app.py",
            ]
        ) or (REPO_ROOT / "app.py")

    if args.requirements:
        req = Path(args.requirements).expanduser()
        if not req.is_absolute():
            req = (Path.cwd() / req).resolve()
    else:
        req = (
            find_default(
                [
                    app.parent / "requirements.txt",
                    Path.cwd() / "requirements.txt",
                    REPO_ROOT / "requirements.txt",
                    REPO_ROOT / "ai-agent-portfolio" / "requirements.txt",
                ]
            )
            or (app.parent / "requirements.txt")
        )

    print("Streamlit app smoke test (headless, no API key, no network)")
    print(f"  app:          {app}")
    print(f"  requirements: {req}")
    print(f"  sample data:  {args.data}")
    print()

    results = [
        ("app.py exists", check_app_exists(app)),
        ("requirements parse", check_requirements(req)),
        ("py_compile app.py", check_py_compile(app)),
        ("streamlit available", check_streamlit()),
        ("sample_data.csv", check_sample_data(Path(args.data))),
    ]

    failures = 0
    for name, (status, message) in results:
        print(f"[{status}] {name}: {message}")
        if status == "FAIL":
            failures += 1

    print()
    n_pass = sum(1 for _, (s, _) in results if s == "PASS")
    n_skip = sum(1 for _, (s, _) in results if s == "SKIP")
    if failures:
        print(f"RESULT: FAIL ({n_pass} pass, {n_skip} skip, {failures} fail)")
        return 1
    print(f"RESULT: PASS ({n_pass} pass, {n_skip} skip, 0 fail)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
