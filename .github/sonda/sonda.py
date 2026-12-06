import re, requests, time, io, zipfile
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
S = requests.Session(); S.headers.update({"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9", "Accept": "text/html,application/xhtml+xml,*/*"})
def get(u, **k):
    try:
        r = S.get(u, timeout=k.pop("timeout", 300), **k); print(f"-- {r.status_code} {len(r.content)} {u[:170]}"); return r
    except Exception as e:
        print(f"-- ERR {str(e)[:120]} {u[:150]}"); return None
print("######## ADDIZIONALE")
r = get("https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/fiscalitalocale/nuova_addcomirpef/download/tabella.htm?privacy=ok")
t = re.sub(r"<script.*?</script>|<style.*?</style>", "", r.text, flags=re.S)
i = t.find("Elenchi generali"); print("   TESTO:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:200])
for m in re.findall(r'(?:href|action|value|src)="([^"]+)"', r.text):
    if re.search(r"csv|zip|php|download|anno", m, re.I): print("   L", m)
for m in re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)', r.text)[:15]: print("   O", m)
print("######## CAPACITA")
r = get("https://www.finanze.gov.it/it/statistiche-fiscali/capacita-fiscale-dei-comuni/")
for m in sorted(set(re.findall(r'href="([^"]+)"', r.text))):
    if re.search(r"\.(xlsx|xls|csv|zip)|capacit", m, re.I): print("   ", m)
print("######## TURISMO ZIP")
r = get("https://esploradati.istat.it/databrowser/DWL/Servizi/DCSC_Occupancy_in_collective_accommodation.zip", timeout=900)
if r is not None and r.content[:2] == b"PK":
    z = zipfile.ZipFile(io.BytesIO(r.content))
    for n in z.namelist()[:10]:
        print("   ", n, z.getinfo(n).file_size); print("     ", z.read(n)[:600])
print("######## PNRR")
for u in ["https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data.html", "https://www.opencup.gov.it/portale/web/opencup/open-data"]:
    r = get(u)
    if r is not None and r.status_code == 200:
        for m in sorted(set(re.findall(r'(?:href|data-[a-z-]+)="([^"]+\.(?:csv|zip|json))"', r.text)))[:30]: print("   ", m)
print("######## BES")
for u in ["https://www.istat.it/notizia/bes-dei-territori-edizione-2025/", "https://www.istat.it/notizia/bes-dei-territori-edizione-2024/"]:
    r = get(u)
    if r is not None and r.status_code == 200:
        for m in sorted(set(re.findall(r'href="([^"]+\.(?:xlsx|zip|csv))"', r.text))): print("   ", m)
