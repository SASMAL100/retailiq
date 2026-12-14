import os,numpy as np,pandas as pd,duckdb
C=["Beverages","Snacks","Dairy","Personal Care","Household"]
R={"North":["Delhi","Jaipur"],"South":["Bengaluru","Chennai","Hyderabad"],"West":["Mumbai","Pune"],"East":["Kolkata","Patna"]}
DB=os.getenv("RIQ_DB","data/retail.duckdb")
def gen(seed=0,days=730,ns=12,npd=40):
    r=np.random.default_rng(seed);L=[(c,g) for g,l in R.items() for c in l]
    S=pd.DataFrame({"store_id":range(1,ns+1),"city":[L[i%9][0] for i in range(ns)],"region":[L[i%9][1] for i in range(ns)],"fmt":r.choice(["Mini","Super","Hyper"],ns)})
    P=pd.DataFrame({"product_id":range(1,npd+1),"category":[C[i%5] for i in range(npd)],"brand":[f"B{i%8}" for i in range(npd)],"base_price":r.uniform(20,300,npd).round(2)})
    d=pd.date_range("2023-01-01",periods=days)
    a,i,j=[x.ravel() for x in np.meshgrid(np.arange(days),np.arange(ns),np.arange(npd),indexing="ij")]
    t=d[a];pm=(r.random((ns,npd,days//7+2))<.15)[i,j,a//7].astype(int)
    bp=P.base_price.values[j];pr=(bp*(1-.2*pm)).round(2)
    sc=r.uniform(.6,1.6,ns)[i];pc=r.uniform(.5,2,npd)[j]
    lam=2*sc*pc*np.array([1,.9,.9,.95,1.1,1.5,1.4])[t.dayofweek]*(1+.25*np.sin(2*np.pi*(t.dayofyear.values-80)/365)+.3*(t.month.values==12))*(1+.6*pm)*(bp/pr)**1.2
    u=r.poisson(lam)
    F=pd.DataFrame({"date":t,"store_id":i+1,"product_id":j+1,"units":u,"price":pr,"promo":pm,"revenue":(u*pr).round(2)})
    return S,P,F
def load(S,P,F,p=":memory:"):
    c=duckdb.connect(p)
    for n,t in(("stores",S),("products",P),("sales",F)):c.register("t",t);c.execute(f"create table {n} as select * from t");c.unregister("t")
    return c
def build(p=DB):
    os.makedirs(os.path.dirname(p) or ".",exist_ok=True)
    if os.path.exists(p):os.remove(p)
    load(*gen(),p=p).close()
_c=None
def C_():
    global _c
    if _c is None:
        if not os.path.exists(DB):build()
        _c=duckdb.connect(DB,read_only=True)
    return _c
if __name__=="__main__":build();print("built",DB)
