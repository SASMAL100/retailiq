import re,json
from typing import TypedDict
import pandas as pd
from langgraph.graph import StateGraph,END
from . import sql,fc,rag
from .rca import rca
from .data import C_
from .llm import ask
CA=["Beverages","Snacks","Dairy","Personal Care","Household"]
class S(TypedDict,total=False):q:str;t:str;o:dict;a:str
J=lambda d:json.loads(d.to_json(orient="records",date_format="iso"))
def route(s):
    q=s["q"];t=(ask("Reply with one word: sql, forecast, rca or rag. rca=why a metric changed or dropped; forecast=predict future sales; rag=metric definitions or business policy; sql=data lookup or aggregation.",q,5) or "").strip().lower()
    if t not in("sql","forecast","rca","rag"):
        l=q.lower();t="rca" if re.search(r"\bwhy\b|drop|declin|root cause|fell|decreas",l) else "forecast" if re.search(r"forecast|predict|projection|next \d+|next (week|month)",l) else "rag" if re.search(r"defin|what is a |what does|meaning|playbook|policy|how is .* (calculated|computed)|what should we do",l) else "sql"
    return {"t":t}
def n_sql(s):
    x,d,e=sql.run(C_(),s["q"]);return {"o":{"sql":x,"rows":J(d.head(25)) if d is not None else [],"error":e}}
def n_fc(s):
    q=s["q"];m=re.search(r"store (\d+)",q.lower());k=next((c for c in CA if c.lower() in q.lower()),None)
    d,w=fc.show(C_(),int(m.group(1)) if m else None,k);return {"o":{"store":m and int(m.group(1)),"category":k,"metrics":w,"backtest_days":len(d),"series":J(d)}}
def n_rca(s):
    c=C_();e=pd.Timestamp(c.execute("select max(date) from sales").fetchall()[0][0]);f=lambda n:str((e-pd.Timedelta(days=n)).date())
    o,p=rca(c,f(55),f(28),f(27),f(0));return {"o":{"window":[f(27),f(0)],"baseline":[f(55),f(28)],"top_drivers":o,"price_volume_mix":p}}
def n_rag(s):return {"o":{"passages":rag.ret(s["q"])}}
def syn(s):
    o=s["o"];t=s["t"];a=ask("You are a retail analytics copilot. Answer in 2-4 plain business sentences using only the data given. Quote the key numbers.",f"Question: {s['q']}\nTool: {t}\nData: {json.dumps(o,default=str)[:6000]}",400)
    if a is None:
        if t=="sql":a=f"Query returned {len(o['rows'])} row(s). First row: {o['rows'][0] if o['rows'] else o['error']}"
        elif t=="forecast":w=o["metrics"];a=f"Backtest over the last {o['backtest_days']} days: LightGBM WAPE {w['wape_lgbm']:.1%} vs seasonal-naive {w['wape_baseline']:.1%}."
        elif t=="rca":d=o["top_drivers"];a="Top drivers vs trend: "+"; ".join(f"{x['dim']}={x['member']} ({x['pct_change']:+.1f}% revenue)" for x in d)+f". Price/mix effect {o['price_volume_mix']['price_mix_effect']:,.0f}, volume effect {o['price_volume_mix']['volume_effect']:,.0f}."
        else:a=" ".join(o["passages"]) or "No relevant policy or definition found."
    return {"a":a}
g=StateGraph(S)
for k,f in(("r",route),("sql",n_sql),("forecast",n_fc),("rca",n_rca),("rag",n_rag),("y",syn)):g.add_node(k,f)
g.set_entry_point("r");g.add_conditional_edges("r",lambda s:s["t"],{k:k for k in("sql","forecast","rca","rag")})
for k in("sql","forecast","rca","rag"):g.add_edge(k,"y")
g.add_edge("y",END);app=g.compile()
