import pandas as pd
DM={"store":"s.store_id","region":"st.region","city":"st.city","category":"p.category","brand":"p.brand"}
def rca(c,a,b,x,y,m="revenue",k=3):
    q=lambda d,s,e:c.sql(f"select {DM[d]} v,sum(s.{m}) r from sales s join stores st using(store_id) join products p using(product_id) where s.date between '{s}' and '{e}' group by 1").df().set_index("v").r
    o=[];t=c.execute(f"select sum({m}) from sales where date between '{a}' and '{b}'").fetchall()[0][0];t1=c.execute(f"select sum({m}) from sales where date between '{x}' and '{y}'").fetchall()[0][0];g=t1/t-1
    for d in DM:
        B,Cu=q(d,a,b),q(d,x,y);D=Cu.sub(B,fill_value=0)
        for v in D.index:
            b0=B.get(v,0);e=D[v]-b0*g
            if b0>0:o.append({"dim":d,"member":v.item() if hasattr(v,"item") else v,"delta":float(D[v]),"pct_change":float(D[v]/b0*100),"vs_trend":float(e),"score":float(e*e/b0)})
    o=sorted(o,key=lambda z:-z["score"])[:k]
    u=lambda s,e:c.execute(f"select sum(units),sum(revenue) from sales where date between '{s}' and '{e}'").fetchall()[0]
    u0,r0=u(a,b);u1,r1=u(x,y);p0,p1=r0/u0,r1/u1
    return o,{"volume_effect":float((u1-u0)*p0),"price_mix_effect":float((p1-p0)*u1),"total_change":float(r1-r0),"overall_growth_pct":float(g*100)}
