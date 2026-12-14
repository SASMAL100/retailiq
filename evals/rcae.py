import numpy as np
from retailiq.data import gen,load,R
from retailiq.rca import rca
def run(n=30,seed=1):
    S,P,F0=gen();r=np.random.default_rng(seed);W=("2024-09-01","2024-09-28");B=("2024-08-04","2024-08-31")
    sr=S.set_index("store_id").region;pc=P.set_index("product_id").category;pb=P.set_index("product_id").brand
    CA=sorted(P.category.unique());BR=sorted(P.brand.unique());h=[];ty=[]
    for _ in range(n):
        F=F0.copy();k=int(r.integers(4));m=(F.date>=W[0])&(F.date<=W[1])
        if k==0:s=int(r.choice(S.store_id));mm=m&(F.store_id==s);f=r.uniform(.3,.6);t=("store",s);ty.append("store_outage")
        elif k==1:c=str(r.choice(CA));mm=m&(F.product_id.map(pc)==c);F.loc[mm,"price"]*=1.15;f=r.uniform(.6,.85);t=("category",c);ty.append("price_hike")
        elif k==2:g=str(r.choice(list(R)));mm=m&(F.store_id.map(sr)==g)&(F.promo==1);f=r.uniform(.3,.6);t=("region",g);ty.append("regional_promo_failure")
        else:b=str(r.choice(BR));mm=m&(F.product_id.map(pb)==b);f=r.uniform(.1,.4);t=("brand",b);ty.append("brand_stockout")
        F.loc[mm,"units"]=(F.loc[mm,"units"]*f).round().astype(int);F["revenue"]=(F.units*F.price).round(2)
        c=load(S,P,F);o,_=rca(c,*B,*W);c.close();h.append(any((d["dim"],d["member"])==t for d in o))
    by={x:float(np.mean([a for a,b in zip(h,ty) if b==x])*100) for x in set(ty)}
    return float(np.mean(h)*100),by,n
