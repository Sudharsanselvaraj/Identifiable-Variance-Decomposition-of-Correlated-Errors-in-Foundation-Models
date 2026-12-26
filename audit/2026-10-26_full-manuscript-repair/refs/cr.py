import json,sys,urllib.parse,urllib.request,time
Q=[("dietterich2000","Ensemble methods in machine learning Dietterich"),
("kuncheva2003","Measures of diversity in classifier ensembles and their relationship with the ensemble accuracy"),
("patterson1971","Recovery of inter-block information when block sizes are unequal"),
("harville1977","Maximum likelihood approaches to variance component estimation and to related problems"),
("fafchamps2007","The formation of risk sharing networks Fafchamps Gubert"),
("cameron2011","Robust inference with multiway clustering"),
("aronow2015","Cluster-robust variance estimation for dyadic data"),
("breiman2001","Random forests Breiman Machine Learning"),
("kleinberg2021","Algorithmic monoculture and social welfare"),
("gema2025","Are We Done with MMLU?"),
("goel2025","Great Models Think Alike and this Undermines AI Oversight"),
("li2026roots","Tracing the Roots: A Multi-Agent Framework for Uncovering Data Lineage in Post-training LLMs"),
("brennan2001","Generalizability Theory Brennan Springer"),
("searle1992","Variance Components Searle Casella McCulloch"),
("efron1982","The Jackknife, the Bootstrap and Other Resampling Plans")]
out={}
for k,q in Q:
    u="https://api.crossref.org/works?rows=2&select=DOI,title,author,container-title,volume,issue,page,issued,publisher,type&query.bibliographic="+urllib.parse.quote(q)
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"ref-audit/1.0 (mailto:aquasdrsih@gmail.com)"}),timeout=30))
        out[k]=r["message"]["items"]
        for it in r["message"]["items"][:1]:
            print(k,"|",it.get("title",[""])[0][:80],"|",(it.get("container-title") or [""])[0][:50],"|",it.get("volume"),it.get("issue"),it.get("page"),"|",it.get("issued",{}).get("date-parts",[[None]])[0][0],"|",it["DOI"],"|",[a.get("family") for a in it.get("author",[])][:4])
    except Exception as e: print(k,"ERR",e)
    time.sleep(0.5)
json.dump(out,open("crossref_results.json","w"),indent=1)
