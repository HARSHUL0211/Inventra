# Inventra

A multi-agent inventory assistant built with LangGraph, Gemini, FAISS, SQLite, MCP and Streamlit.

## Features
- Weather-aware reorder recommendations
- Budget-based prioritization
- Reorder tickets through a local MCP server, with duplicate prevention

## Setup
1. `python -m venv .venv` and activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your API keys
4. `python -m db.seed_data`

## Run
- Terminal 1: `python -m mcp_servers.local_tracker`
- Terminal 2: `streamlit run app.py`

## Test
`python test_edge_cases.py`

The data in this project is synthetic sample data.