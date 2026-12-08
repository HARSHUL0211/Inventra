import json
import re
import uuid

import pandas as pd
import streamlit as st

from config import BASE_DIR, DB_PATH
from graph import run_query

st.set_page_config(page_title="Inventra", page_icon="📦", layout="wide")
st.title("📦 Inventra")

if not DB_PATH.exists():
    st.error("Database not found. Run: python -m db.seed_data")
    st.stop()


def new_chat():
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.history = []
    st.session_state.last_region = None


if "session_id" not in st.session_state:
    new_chat()

with st.sidebar:
    st.button("New chat", on_click=new_chat)
    st.caption(f"Session: {st.session_state.session_id[:8]}")
    st.markdown("**Try asking**\n"
                "- What should I reorder in Mumbai?\n"
                "- What is the budget impact for Delhi?\n"
                "- Raise tickets for items likely to run low due to upcoming rainfall in all regions")


def show_table(rows):
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def show_result(result: dict):
    st.markdown(result["answer"])
    if result.get("recommendations"):
        st.subheader("Weather")
        show_table([{"region": r, "rain_mm": w["rain_mm"], "max_temp": w["max_temp"],
                     "risks": ", ".join(w["risks"]) or "none", "source": w["source"]}
                    for r, w in result["weather"].items()])
        st.subheader("Recommendations")
        cols = ["region", "name", "on_hand", "days_of_cover", "order_qty",
                "approved_qty", "approved_cost", "status"]
        show_table([{c: r[c] for c in cols} for r in result["recommendations"]])
        st.subheader("Budget impact")
        show_table([{"region": r, **s} for r, s in result["finance_summary"].items()])
        for region, s in result["finance_summary"].items():
            if s["budget_exceeded"]:
                st.warning(f"{region}: budget exceeded. The most urgent items were funded first.")
    if result.get("tickets"):
        st.subheader("Tickets")
        show_table(result["tickets"])
    for e in result.get("errors", []):
        st.info(e)


for turn in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(turn["query"])
    with st.chat_message("assistant"):
        show_result(turn["result"])

if query := st.chat_input("Ask about stock, budget or tickets"):
    with st.chat_message("user"):
        st.markdown(query)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Agents are working..."):
                # "all regions" forgets the city remembered from earlier questions
                last = None if re.search(r"\ball\b", query, re.I) else st.session_state.last_region
                result = run_query(query, st.session_state.session_id, last)
        except Exception as exc:
            st.error(f"Something went wrong: {type(exc).__name__}. See the terminal for details.")
            raise
        show_result(result)

    if len(result["regions"]) == 1:
        st.session_state.last_region = result["regions"][0]
    elif result["regions"]:
        st.session_state.last_region = None
    st.session_state.history.append({"query": query, "result": result})

    # keep a copy of the conversation on disk
    (BASE_DIR / "threads").mkdir(exist_ok=True)
    (BASE_DIR / "threads" / f"{st.session_state.session_id}.json").write_text(
        json.dumps([{"query": t["query"], "answer": t["result"]["answer"]}
                    for t in st.session_state.history], indent=2), encoding="utf-8")