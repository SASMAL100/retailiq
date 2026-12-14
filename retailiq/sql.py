import re
from .llm import ask
from .data import C,R
SC="""sales(date DATE, store_id INT, product_id INT, units INT, price DOUBLE, promo INT 0/1, revenue DOUBLE)  -- daily rows, 2023-01-01..2024-12-31
stores(store_id INT, city VARCHAR, region VARCHAR, fmt VARCHAR)
products(product_id INT, category VARCHAR, brand VARCHAR, base_price DOUBLE)
join keys: store_id, product_id. regions: North,South,West,East. categories: Beverages,Snacks,Dairy,Personal Care,Household. brands: B0..B7."""
SYS="You write one DuckDB SELECT query for this schema.\n"+SC+"\nReturn only SQL, no markdown, no explanation.\nExample: Q: revenue by region in 2023 -> select st.region,sum(s.revenue) from sales s join stores st using(store_id) where year(s.date)=2023 group by 1"
CI=[c for l in R.values() for c in l]
MO=["january","february","march","april","may","june","july","august","september","october","november","december"]
DM={"city":"st.city","region":"st.region","format":"st.fmt","category":"p.category","brand":"p.brand","store":"s.store_id","product":"s.product_id","month":"strftime(s.date,'%Y-%m')","year":"year(s.date)"}
def gen(q,e=None,p=None):
    t=ask(SYS,q if not e else f"{q}\nPrevious SQL:\n{p}\nError:\n{e}\nFix it.")
    if t is None:return None
    t=re.sub(r"```(sql)?","",t);m=re.search(r"\b(select|with)\b.*",t,re.S|re.I)
    return (m.group(0) if m else t).strip().rstrip(";")
def rule(q):
    l=q.lower();w=[]
    m="sum(s.units)" if re.search(r"\bunits?\b|quantity|volume",l) else "avg(s.price)" if "average price" in l else "sum(s.revenue)"
    g=re.search(r"\b(?:by|per|each)\s+(city|region|format|category|brand|store|product|month|year)",l) or re.search(r"which (city|region|category|brand|store|product)",l) or re.search(r"top \d+ (city|cities|region|category|categories|brand|store|product)",l)
    d=g.group(1) if g else None
    if d in("cities",):d="city"
    if d=="categories":d="category"
    for c in["Beverages","Snacks","Dairy","Personal Care","Household"]:
        if c.lower() in l:w.append(f"p.category='{c}'")
    for x in R:
        if re.search(rf"\b{x.lower()}\b",l):w.append(f"st.region='{x}'")
    for x in CI:
        if x.lower() in l:w.append(f"st.city='{x}'")
    for x in re.findall(r"\bb[0-7]\b",l):w.append(f"p.brand='{x.upper()}'")
    for y in re.findall(r"\b(2023|2024)\b",l):w.append(f"year(s.date)={y}")
    for i,x in enumerate(MO):
        if x!="may" and x in l:w.append(f"month(s.date)={i+1}")
    if re.search(r"on promo|promotion|promoted",l):w.append("s.promo=1")
    n=re.search(r"top (\d+)",l);n=int(n.group(1)) if n else 1 if re.search(r"which|highest|most",l) else None
    sel=f"{DM[d]},{m}" if d else m;a=sel+" ".join(w)
    j=(" join stores st using(store_id)" if "st." in a else "")+(" join products p using(product_id)" if "p." in a else "")
    s=f"select {sel} from sales s{j}"+(" where "+" and ".join(w) if w else "")+(" group by 1" if d else "")
    if d and n:s+=f" order by 2 desc limit {n}"
    elif d:s+=" order by 1"
    return s
def run(c,q,k=2):
    p=e=None
    for _ in range(k+1):
        s=gen(q,e,p);L=s is not None
        if not L:s=rule(q)
        try:return s,c.sql(s).df(),None
        except Exception as x:
            p,e=s,str(x)
            if not L:break
    return p,None,e
def eq(a,b):
    f=lambda d:sorted((tuple(None if x!=x else round(x,2) if isinstance(x,float) else x for x in r) for r in d.itertuples(index=False)),key=repr)
    return a.shape==b.shape and f(a)==f(b)
