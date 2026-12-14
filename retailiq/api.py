from fastapi import FastAPI
from pydantic import BaseModel
from .graph import app as G
A=FastAPI(title="RetailIQ")
class Q(BaseModel):q:str
@A.get("/health")
def h():return {"ok":True}
@A.post("/ask")
def ask(b:Q):return G.invoke({"q":b.q})
