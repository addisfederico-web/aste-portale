import re, requests, time, io, zipfile
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"})
def get(u, **k):
    t = time.time()
    try:
        r = S.get(u, timeout=k.pop("timeout", 300), **k); print(f"-- {r.status_code} {len(r.content)} {time.time()-t:.0f}s {u[:170]}"); return r
    except Exception as e:
        print(f"-- ERR {str(e)[:120]} {u[:150]}"); return None
A = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
print("######## ISTAT TURISMO COMUNI")
r = get("https://esploradati.istat.it/SDMXWS/rest/dataflow/IT1/DF_BULK_DCSC_OCCUPCOLLE/latest?references=datastructure")
if r is not None and r.status_code == 200:
    print("   DIMS", re.findall(r'<structure:Dimension id="([^"]+)"', r.text))
time.sleep(15)
r = get("https://esploradati.istat.it/SDMXWS/rest/data/DF_BULK_DCSC_OCCUPCOLLE/?lastNObservations=1&c[REF_AREA]=090047", headers=A)
time.sleep(15)
r = get("https://esploradati.istat.it/SDMXWS/rest/data/DF_BULK_DCSC_OCCUPCOLLE", headers=A, timeout=900)
if r is not None and r.status_code == 200:
    l = r.text.splitlines(); print("   righe", len(l)); [print("   |", x[:300]) for x in l[:5]]
    print("   esempio Olbia:", [x[:250] for x in l if ",090047," in x][:5])
print("######## MEF CAPACITA FISCALE")
for u in ["https://www.finanze.gov.it/it/dati-e-statistiche/capacita-fiscale-dei-comuni/", "https://www.finanze.gov.it/it/Dati-e-statistiche/capacita-fiscale-dei-comuni/"]:
    r = get(u)
    if r is not None and r.status_code == 200:
        for l in sorted(set(re.findall(r'href="([^"]+\.(?:xlsx|xls|csv|zip|pdf))"', r.text))): print("   ", l)
        for l in sorted(set(re.findall(r'href="(/it/[^"]*capacit[^"]*)"', r.text, re.I))): print("   P", l)
print("######## SIOPE")
r = get("https://www.siope.it/documenti/siope2/open/last/SIOPE_ANAGRAFICHE.zip")
if r is not None and r.status_code == 200:
    z = zipfile.ZipFile(io.BytesIO(r.content)); print("   ", z.namelist())
    for n in z.namelist(): print("   ", n, z.read(n)[:300])
r = S.head("https://www.siope.it/documenti/siope2/open/last/SIOPE_ENTRATE.2025.zip", timeout=60); print("   head entrate 2025", r.status_code, r.headers.get("content-length"))
