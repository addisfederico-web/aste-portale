import re, requests, time, io, zipfile
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36", "Accept-Language": "it-IT"})
def get(u, **k):
    t = time.time()
    try:
        r = S.get(u, timeout=k.pop("timeout", 120), **k); print(f"-- {r.status_code} {len(r.content)} {time.time()-t:.0f}s {u[:170]}"); return r
    except Exception as e:
        print(f"-- ERR {str(e)[:120]} {u[:150]}"); return None
def links(r, rx=r'href="([^"]+)"', filt=None, n=40):
    if r is None or r.status_code != 200: return
    for l in sorted(set(re.findall(rx, r.text))):
        if not filt or re.search(filt, l, re.I): print("   ", l)
print("######## ADDIZIONALE IRPEF")
for u in ["https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/fiscalitalocale/nuova_addcomirpef/download/tabella.htm?privacy=ok",
          "https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/fiscalitalocale/addirpef_newDF/download/tabella.htm?privacy=ok"]:
    links(get(u), filt=r"csv|zip|download|\.php")
print("######## PNRR")
for u in ["https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/Progetti_del_PNRR.html",
          "https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/localizzazione-dei-progetti-del-pnrr.html"]:
    links(get(u), rx=r'(?:href|data-href|data-url)="([^"]+)"', filt=r"\.(csv|zip|xlsx|json)")
print("######## BES")
links(get("https://www.istat.it/it/benessere-e-sostenibilita/misure-del-benessere"), filt=r"\.(xlsx|zip|csv)|bes-dei-territori")
print("######## CAPACITA FISCALE")
r = get("https://www.finanze.gov.it/it/")
links(r, filt=r"capacit|dati-e-statistiche")
print("######## RIFIUTI ISPRA")
r = get("https://www.catasto-rifiuti.isprambiente.it/get/getDettaglioComunale.csv.php?aa=2024")
if r is not None: print("   ", r.content[:400])
print("######## ANNCSU")
r = S.get("https://anncsu.open.agenziaentrate.gov.it/age-inspire/opendata/anncsu/getds.php?STRAD_SARD", timeout=120,
          headers={"Referer": "https://www.anncsu.gov.it/"}); print("   STRAD_SARD", r.status_code, len(r.content), r.content[:4])
if r.content[:2] == b"PK":
    z = zipfile.ZipFile(io.BytesIO(r.content)); n = z.namelist()[0]; print("   ", n, z.read(n)[:400])
print("######## ISTAT DWL / TURISMO")
r = get("https://esploradati.istat.it/SDMXWS/rest/dataflow/IT1/DF_BULK_DCSC_OCCUPCOLLE/latest?detail=full")
if r is not None: print("   ", re.findall(r"<common:AnnotationText[^>]*>([^<]+)", r.text)[:10], re.findall(r"https?://[^\s<\"]+", r.text)[:10])
links(get("https://esploradati.istat.it/databrowser/DWL/"), filt=r".")
print("######## PREVISIONI / NIDI / MUR")
links(get("https://demo.istat.it/app/?i=PRE"), filt=r"\.(zip|csv)")
links(get("https://dati-ustat.mur.gov.it/dataset/"), filt=r"iscritt|dataset/")
