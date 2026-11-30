"""Streamlit demo UI:  streamlit run demo/app.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import streamlit as st
from agent.core import handle
from agent.parser import parse
from agent.data import load_catalog

st.set_page_config(page_title="ClarifyCart", page_icon="🛒", layout="wide")
st.title("🛒 ClarifyCart")
st.caption("A shopping agent that completes incomplete requests — it guesses what you left out, asks at most one question, and shows its assumptions.")

with st.sidebar:
    st.subheader("Shopper profile")
    style = st.radio("Price style", ["No profile", "Budget-conscious"])
    st.markdown("**Try:**")
    examples = ["jacket for monsoon, not too expensive", "gaming laptop", "I need a gift for my brother",
                "Sony headphones under 8k", "backpack for college, affordable"]
    for e in examples:
        if st.button(e, use_container_width=True):
            st.session_state.update(query=e, pending=None, answer=None)
ctx = {"budget_style": "budget"} if style.startswith("Budget") else {}

query = st.text_input("What are you looking for?", key="query", placeholder="e.g. something for running in the rain, not too expensive")
if query:
    r = handle(query, ctx)
    if r["type"] == "clarify":
        st.info("🤖 " + r["question"])
        ans = st.text_input("Your answer", key="answer", placeholder="e.g. under 6000" if r["slot"] == "budget" else "e.g. headphones under 5000")
        if ans:
            r = handle(query + ". " + ans, ctx, allow_clarify=False)
        else:
            st.stop()
    left, right = st.columns([2, 1])
    with right:
        st.subheader("What the agent understood")
        s = r["slots"]
        st.write({"category": s["category"], "budget": s["max_price"] or (r["preds"]["max_price"] or {}).get("value"),
                  "brand": s["brand"], "explicit": s["explicit_tags"], "inferred": [p["tag"] for p in r["preds"]["tags"]]})
        st.subheader("Assumptions (correct me)")
        for a in r["assumptions"]: st.write("• " + a)
    with left:
        st.subheader("Top picks")
        if not r["items"]: st.warning("No matching products.")
        for x in r["items"]:
            with st.container(border=True):
                st.markdown(f"**{x['name']}** — ₹{x['price']:,}  ·  {x['rating']}★")
                st.caption("Why this: " + x["why"])
