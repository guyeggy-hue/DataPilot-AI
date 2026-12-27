# DataPilot AI — rebranded portfolio adaptation.
# Based on `ai_data_analysis_agent` from Shubhamsaboo/awesome-llm-apps (Apache-2.0).
# Modified from upstream: page title/branding, privacy notice, footer attribution,
# and a configurable OpenAI model-ID field in the sidebar.
# Upstream entrypoint `ai_data_analyst.py` renamed to `app.py` for standard Streamlit deployment.
from code_blocks import match_code_blocks
import os
import tempfile
import csv
import streamlit as st
import pandas as pd
from agno.agent import Agent
from agno.models.openai import OpenAIResponses
from agno.tools.duckdb import DuckDbTools
from agno.tools.pandas import PandasTools

# Function to preprocess and save the uploaded file
def preprocess_and_save(file):
    try:
        # Read the uploaded file into a DataFrame
        if file.name.endswith('.csv'):
            df = pd.read_csv(file, encoding='utf-8', na_values=['NA', 'N/A', 'missing'])
        elif file.name.endswith('.xlsx'):
            df = pd.read_excel(file, na_values=['NA', 'N/A', 'missing'])
        else:
            st.error("Unsupported file format. Please upload a CSV or Excel file.")
            return None, None, None
        
        # Parse dates and numeric columns
        for col in df.columns:
            if 'date' in col.lower():
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif df[col].dtype == 'object':
                try:
                    df[col] = pd.to_numeric(df[col])
                except (ValueError, TypeError):
                    # Keep as is if conversion fails
                    pass
        
        # Create a temporary file to save the preprocessed data
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            temp_path = temp_file.name
            # Save the DataFrame to the temporary CSV file with quotes around string fields
            df.to_csv(temp_path, index=False, quoting=csv.QUOTE_ALL)
        
        return temp_path, df.columns.tolist(), df  # Return the DataFrame as well
    except Exception as e:
        st.error(f"Error processing file: {e}")
        return None, None, None

# Streamlit app
st.set_page_config(page_title="DataPilot AI — Chat with your data", page_icon="📊")
st.title("📊 DataPilot AI")
st.caption(
    "Chat with your data — AI analyst for CSV/Excel files. "
    "Upload a file, ask in plain English, and get a DuckDB-backed answer."
)
st.caption(
    "Built by Tejash Kumar · Based on `ai_data_analysis_agent` from "
    "[awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) (Apache-2.0) — see ATTRIBUTION.md"
)
st.warning(
    "Demo only: don't upload sensitive or confidential data. "
    "Your file is processed locally, but queries and results are sent to OpenAI when you submit one."
)

# Sidebar for API keys
with st.sidebar:
    st.header("API Keys")
    openai_key = st.text_input("Enter your OpenAI API key:", type="password")
    if openai_key:
        st.session_state.openai_key = openai_key
        st.success("API key saved!")
    else:
        st.warning("Please enter your OpenAI API key to proceed.")
    st.caption(
        "Bring your own key (BYOK): it is kept only in this session and "
        "sent only to OpenAI when you submit a query. Never share a key you don't own."
    )
    default_model = (os.getenv("OPENAI_MODEL") or "").strip() or "gpt-6-luna"
    openai_model_input = st.text_input(
        "OpenAI model ID:",
        value=default_model,
        help="Change this if the default model is not available on your OpenAI account.",
    )
    st.session_state.openai_model = openai_model_input.strip() or default_model

# File upload widget
uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file is not None and "openai_key" in st.session_state:
    # Preprocess and save the uploaded file
    temp_path, columns, df = preprocess_and_save(uploaded_file)
    
    if temp_path and columns and df is not None:
        # Display the uploaded data as a table
        st.write("Uploaded Data:")
        st.dataframe(df)  # Use st.dataframe for an interactive table
        
        # Display the columns of the uploaded data
        st.write("Uploaded columns:", columns)
        
        with st.expander("Plot the uploaded data"):
            numeric = df.select_dtypes(include="number").columns.tolist()
            if numeric and not df.empty:
                y = st.selectbox("Value", numeric)
                x = st.selectbox("Group or date", [None] + [c for c in columns if c != y],
                                 format_func=lambda c: "Row number" if c is None else str(c))
                chart = st.radio("Chart", ["Line", "Bar"], horizontal=True)
                draw = st.line_chart if chart == "Line" else st.bar_chart
                draw(df, x=x, y=y)
            else:
                st.info("Choose a file with at least one numeric column to plot.")

        # Initialize DuckDbTools
        duckdb_tools = DuckDbTools()
        
        # Load the CSV file into DuckDB as a table
        duckdb_tools.load_local_csv_to_table(
            path=temp_path,
            table="uploaded_data",
        )
        
        # Initialize the Agent with DuckDB and Pandas tools
        openai_model = (
            (st.session_state.get("openai_model") or "").strip()
            or (os.getenv("OPENAI_MODEL") or "").strip()
            or "gpt-6-luna"
        )
        data_analyst_agent = Agent(
            model=OpenAIResponses(id=openai_model, api_key=st.session_state.openai_key),
            tools=[duckdb_tools, PandasTools()],
            system_message="You are an expert data analyst. Use the 'uploaded_data' table to answer user queries. Generate SQL queries using DuckDB tools to solve the user's query. Provide clear and concise answers with the results.",
            markdown=True,
        )
        
        # Main query input widget
        user_query = st.text_area("Ask a query about the data:")
        
        # Upload/preview/chart are local; only Submit Query calls OpenAI.
        st.info("💡 Tip: preview and charts work locally — only \"Submit Query\" calls OpenAI (and costs credits).")
        
        if st.button("Submit Query"):
            if user_query.strip() == "":
                st.warning("Please enter a query.")
            else:
                try:
                    # Show loading spinner while processing
                    with st.spinner('Processing your query...'):
                        # Get the response from the agent
                        response = data_analyst_agent.run(user_query)

                        # Extract the content from the response object
                        if hasattr(response, 'content'):
                            response_content = response.content
                        else:
                            response_content = str(response)

                    # Display the response in Streamlit
                    st.markdown(response_content)
                    snippets = match_code_blocks(response_content)
                    if snippets:
                        st.download_button("Download Python for review", snippets, "analysis.py")
                
                    
                except Exception as e:
                    st.error(f"Error generating response from the agent: {e}")
                    st.error("Please try rephrasing your query or check if the data format is correct.")

st.markdown("---")
st.caption(
    "Built by **Tejash Kumar** · DataPilot AI is a rebranded adaptation of "
    "`ai_data_analysis_agent` from [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) "
    "(Apache-2.0). See `ATTRIBUTION.md` and `LICENSE`."
)
