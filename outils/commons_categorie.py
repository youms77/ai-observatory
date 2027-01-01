# commons_categorie.py <dossier> "nom|Category name" ... : photos libres d une catégorie Commons (moins limité que la recherche par mots)
import sys,json,urllib.request,urllib.parse,time
H={"User-Agent":"static-site-image-search/1.0"}
for a in sys.argv[2:]:
    n,q=a.split("|",1)
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="categorymembers",gcmtitle="Category:"+q,gcmtype="file",gcmlimit=50,prop="imageinfo",iiprop="url|size|extmetadata",iiextmetadatafilter="LicenseShortName",iiurlwidth=330))
    try: P=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=15).read()).get("query",{}).get("pages",{}).values()
    except Exception as e: print("ERR",n,e); time.sleep(5); continue
    o=[]
    for p in P:
        i=p.get("imageinfo",[{}])[0]
        if i.get("width",0)>=1600 and i["width"]>i["height"]*1.1 and p["title"].lower().endswith(("jpg","jpeg")): o.append([p["title"][5:],i["thumburl"],i["extmetadata"].get("LicenseShortName",{}).get("value","")])
    print("##",n,len(P),len(o)); [print(k,x[0][:85],"|",x[2]) for k,x in enumerate(o[:22])]
    json.dump(o,open(f"{sys.argv[1]}/{n}.json","w")); time.sleep(1.5)
