import requests, re
H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) Firefox/140"}
def links(url, pat=r'href="([^"]+)"', filtro=None, n=80):
    try:
        r=requests.get(url,headers=H,timeout=60)
    except Exception as e:
        print("XX",url,e); return
    print("--",r.status_code,len(r.content),url, r.headers.get("content-type"))
    k=0
    for m in re.finditer(pat,r.text):
        u=m.group(1)
        if filtro and not re.search(filtro,u,re.I): continue
        print("   ",u); k+=1
        if k>n: break
links("https://www.siope.it/Siope/")
links("https://www.siope.it/Siope/index.html")
links("https://www.siope.it/Siope2Web/")
links("https://opencoesione.gov.it/it/opendata/", filtro=r"pnrr|zip|csv")
links("https://opencoesione.gov.it/it/pnrr/", filtro=r"pnrr|zip|csv")
r=requests.get("https://www.dati.gov.it/opendata/api/3/action/package_search?q=PNRR%20progetti&rows=15",headers=H,timeout=60)
print("CKAN",r.status_code)
try:
    for p in r.json()["result"]["results"]:
        print(" P",p["name"],"|",p.get("organization",{}).get("title"))
        for res in p.get("resources",[])[:4]: print("     ",res.get("format"),res.get("url"))
except Exception as e: print(e, r.text[:300])
links("https://www.italiadomani.gov.it/it/catalogo-open-data.html")
links("https://www.italiadomani.gov.it/content/dam/sogei-ng/open-data/", filtro=r"csv")
