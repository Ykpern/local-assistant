"""TF-IDF retrieval with explainable term contributions and abstention."""

import math
from collections import Counter
from lexical_assistant import words

def analyze(data):
    documents={key:Counter(words(key)) for key in data["knowledge"]}
    n=len(documents)
    vocabulary=set().union(*(set(v) for v in documents.values()))
    idf={word:math.log((n+1)/(1+sum(word in d for d in documents.values())))+1 for word in vocabulary}
    rows=[]
    for question in data["questions"]:
        query=Counter(words(question))
        ranks=[]
        for key,terms in documents.items():
            matched={word:round(query[word]*terms[word]*idf[word]**2,4) for word in query.keys()&terms.keys()}
            score=sum(matched.values())
            ranks.append((score,key,matched))
        best=max(ranks,default=(0,None,{}),key=lambda r:(r[0],r[1] or ""))
        rows.append({"question":question,"matched":best[2],"answer":data["knowledge"][best[1]] if best[0]>0 else None})
    return {"responses":rows,"abstentions":sum(r["answer"] is None for r in rows)}
