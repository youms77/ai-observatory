# prendre.py LARGEUR DOSSIER "Titre|nom" ... : vignette + fiche de licence
import sys,json,urllib.request,urllib.parse,re,time,os
sys.stdout.reconfigure(encoding="utf-8")
W,D=sys.argv[1:3];os.makedirs(D,exist_ok=True)
H={"User-Agent":"static-site-image-search/1.0"}
def get(u):
    for k in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code!=429:raise
            time.sleep(12*(k+1))
    raise SystemExit("429")
for a in sys.argv[3:]:
    t,n=a.rsplit("|",1)
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",titles="File:"+t,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=W))
    p=list(json.loads(get(u))["query"]["pages"].values())[0]
    if "imageinfo" not in p:print("ABSENT",t);continue
    i=p["imageinfo"][0];m=i["extmetadata"];g=lambda k:re.sub(r"\s+"," ",re.sub("<[^>]+>","",m.get(k,{}).get("value",""))).strip()
    open(f"{D}/{n}.jpg","wb").write(get(i["thumburl"]))
    f=dict(titre=t,page=i["descriptionurl"],auteur=g("Artist"),licence=g("LicenseShortName"),licence_url=g("LicenseUrl"),date=g("DateTimeOriginal"),description=g("ImageDescription")[:300],restrictions=g("Restrictions"))
    json.dump(f,open(f"{D}/{n}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1);print(n,f["licence"],f["auteur"],f["restrictions"],f["date"]);time.sleep(2)
