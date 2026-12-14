import numpy as np,pandas as pd,lightgbm as lgb
_B={}
w=lambda a,f:float(np.abs(a-f).sum()/a.sum())
def feats(D):
    D=D.sort_values(["i","k","d"]).copy();g=D.groupby(["i","k"]).y
    for l in(28,35,42,364):D[f"l{l}"]=g.shift(l)
    D["m"]=g.transform(lambda x:x.shift(28).rolling(28).mean())
    D["w"]=D.d.dt.dayofweek;D["o"]=D.d.dt.dayofyear;D["mo"]=D.d.dt.month
    D["ik"]=D.i*10+D.k.astype("category").cat.codes
    return D
def bt(c,H=28):
    if id(c) in _B:return _B[id(c)]
    D=feats(c.sql("select s.date d,s.store_id i,p.category k,sum(s.units) y,avg(s.promo) q from sales s join products p using(product_id) group by all").df())
    T=D.d.max()-pd.Timedelta(days=H-1);X=["l28","l35","l42","l364","m","w","o","mo","ik","q"]
    tr=D[(D.d<T)&D.l28.notna()];te=D[D.d>=T].copy()
    te["p"]=lgb.LGBMRegressor(n_estimators=400,learning_rate=.05,num_leaves=31,verbose=-1).fit(tr[X],tr.y).predict(te[X])
    Y=D.pivot_table(index="d",columns=["i","k"],values="y")
    te["b"]=[Y.loc[t-pd.Timedelta(days=7*int(np.ceil(((t-T).days+1)/7))),(i,k)] for t,i,k in zip(te.d,te.i,te.k)]
    _B[id(c)]=te;return te
def run(c):
    t=bt(c);b,m=w(t.y,t.b),w(t.y,t.p);return {"wape_baseline":b,"wape_lgbm":m,"improvement_pct":(b-m)/b*100}
def show(c,i=None,k=None):
    t=bt(c)
    if i:t=t[t.i==i]
    if k:t=t[t.k==k]
    return t.groupby("d")[["y","p","b"]].sum().round(1).reset_index().rename(columns={"y":"actual","p":"lightgbm","b":"seasonal_naive"}),{"wape_baseline":w(t.y,t.b),"wape_lgbm":w(t.y,t.p)}
