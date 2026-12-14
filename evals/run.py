import json,os
from retailiq import sql,fc
from retailiq.data import C_
from . import bench,rcae
def main():
    from retailiq.llm import ask,name
    if name():ask('hi','hi',5)
    c=C_();Q=bench.qs();h=[]
    for l,q,g in Q:
        p=sql.run(c,q)[1]
        try:ok=p is not None and sql.eq(c.sql(g).df(),p)
        except Exception:ok=False
        h.append((l,ok))
    L=sorted({l for l,_ in h});X=100*sum(a for _,a in h)/len(h)
    Y,yb,n=rcae.run();f=fc.run(c)
    r={"sql_mode":"llm" if name() else "rule_fallback_no_llm","llm_model":name(),"X_sql_exec_accuracy_pct":X,"n_questions":len(Q),"X_by_level":{l:100*sum(a for k,a in h if k==l)/sum(1 for k,_ in h if k==l) for l in L},
       "Y_rca_top3_recovery_pct":Y,"n_anomalies":n,"Y_by_type":yb,"wape_seasonal_naive":f["wape_baseline"],"wape_lightgbm":f["wape_lgbm"],"Z_wape_improvement_pct":f["improvement_pct"]}
    json.dump(r,open("results.json","w"),indent=1);print(json.dumps(r,indent=1))
if __name__=="__main__":main()
