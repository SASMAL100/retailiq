import streamlit as st,pandas as pd
from retailiq.graph import app as G
st.set_page_config(page_title="RetailIQ",layout="wide");st.title("RetailIQ: agentic decision-intelligence copilot")
st.caption("Ask about sales (SQL), forecasts, why a metric moved (root cause), or metric definitions and policies.")
q=st.text_input("Question",placeholder="Why did revenue change in the last 4 weeks?")
for e in["Total revenue by category in 2024","Top 5 stores by revenue","Forecast sales for store 3","Why did revenue drop in the last 4 weeks?","How is WAPE defined?"]:
    if st.button(e):q=e
if q:
    r=G.invoke({"q":q});o=r["o"];st.subheader("Answer");st.write(r["a"]);st.caption(f"Routed to: {r['t']}")
    if r["t"]=="sql":st.code(o["sql"],"sql");st.dataframe(pd.DataFrame(o["rows"]))
    if r["t"]=="forecast":d=pd.DataFrame(o["series"]).set_index("d");st.line_chart(d);st.json(o["metrics"])
    if r["t"]=="rca":st.dataframe(pd.DataFrame(o["top_drivers"]));st.json(o["price_volume_mix"])
    if r["t"]=="rag":st.write(o["passages"])
