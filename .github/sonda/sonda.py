import re, requests
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36", "Accept-Language": "it-IT"})
visti = set()
def giro(u, prof=0):
    if u in visti or prof > 2: return
    visti.add(u)
    try: r = S.get(u, timeout=60)
    except Exception as e: print("ERR", u, e); return
    print(f"-- {r.status_code} {u}")
    if r.status_code != 200: return
    for l in sorted(set(re.findall(r'href="([^"#]+)"', r.text))):
        full = l if l.startswith("http") else ("https://www.finanze.gov.it" + l if l.startswith("/") else None)
        if not full: continue
        if re.search(r"tefa|provinc|metropolit|ipt|rc-?auto|tributi-provinciali", full, re.I):
            print("   ", full)
            if "finanze" in full and not full.endswith((".pdf", ".xlsx", ".csv", ".zip")): giro(full, prof + 1)
giro("https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/")
