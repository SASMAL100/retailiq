import glob
from sklearn.feature_extraction.text import TfidfVectorizer
_I=None
def idx(p="docs/*.md"):
    global _I
    if _I is None:
        h=[x.strip() for f in sorted(glob.glob(p)) for x in open(f).read().split("\n\n") if x.strip() and not x.startswith("#")]
        v=TfidfVectorizer(stop_words="english").fit(h);_I=(h,v,v.transform(h))
    return _I
def ret(q,k=2):
    h,v,M=idx();s=(M@v.transform([q]).T).toarray().ravel()
    return [h[i] for i in s.argsort()[::-1][:k] if s[i]>0]
