import json,time,urllib.request,sys
from concurrent.futures import ThreadPoolExecutor
Q="query($q:String!,$l:Int,$o:Int,$s:SearchChoicesEnum){searchPrints2(query:$q,limit:$l,offset:$o,ordering:$s){totalCount items{id name slug downloadCount likesCount makesCount datePublished user{publicUsername} category{name} license{name}}}}"
def g(q,o,s):
    for k in range(3):
        try:
            r=urllib.request.Request("https://api.printables.com/graphql/",json.dumps({"query":Q,"variables":{"q":q,"l":100,"o":o,"s":s}}).encode(),{"content-type":"application/json","user-agent":"research-script"})
            d=json.load(urllib.request.urlopen(r,timeout=40))
            if d.get("errors"): return q,d["errors"][0]["message"],[]
            d=d["data"]["searchPrints2"]; return q,d["totalCount"],d["items"]
        except Exception as e: time.sleep(2*(k+1)); er=str(e)
    return q,er,[]
qs=sys.argv[1:]
jobs=[(q,o,"popular") for q in qs for o in (range(0,1000,100) if q in("coffee","espresso") else range(0,300,100))]
D={};T={}
with ThreadPoolExecutor(3) as ex:
    for q,t,it in ex.map(lambda j:g(*j),jobs):
        if isinstance(t,int): T[q]=t
        else: print(q,t)
        for i in it: D[i["id"]]={**i,"q":D.get(i["id"],{}).get("q",[])+[q]}
json.dump({"T":T,"D":D},open("pr.json","w"))
print(len(D)); print(T)
