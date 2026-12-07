"""Sonda temporanea: quali siti rispondono tramite i proxy italiani (esito per sito)."""
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import requests

FONTI = ["https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/countries/IT/data.txt",
         "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text&country=it&timeout=10000"]
SITI = {"ucs": "https://ucs.interno.gov.it/", "interno": "https://www.interno.gov.it/it",
        "italiadomani": "https://www.italiadomani.gov.it/it/home.html",
        "ustat": "https://dati-ustat.mur.gov.it/api/3/action/package_list"}
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

for k, u in SITI.items():
    try:
        r = requests.get(u, headers=H, timeout=20)
        print("diretto", k, r.status_code, r.headers.get("server"), r.text[:150].replace("\n", " "))
    except requests.RequestException as e:
        print("diretto", k, type(e).__name__)

proxy = []
for f in FONTI:
    try:
        proxy += [r.strip().replace("socks5://", "socks5h://") for r in requests.get(f, timeout=60).text.split() if "://" in r]
    except requests.RequestException as e:
        print(f, e)
proxy = list(dict.fromkeys(proxy))
print(len(proxy), "proxy")


def prova(p):
    esito = {}
    for k, u in SITI.items():
        try:
            r = requests.get(u, headers=H, proxies={"http": p, "https": p}, timeout=(6, 25))
            esito[k] = r.status_code
        except requests.RequestException as e:
            esito[k] = type(e).__name__
            if k == "ucs" and "Proxy" in type(e).__name__ or "ConnectTimeout" in type(e).__name__:
                break
    return p, esito


tot = defaultdict(Counter)
with ThreadPoolExecutor(32) as ex:
    for p, esito in ex.map(prova, proxy):
        for k, v in esito.items():
            tot[k][v] += 1
        if any(v == 200 for v in esito.values()):
            print(p, esito)
for k, c in tot.items():
    print(k, dict(c))
