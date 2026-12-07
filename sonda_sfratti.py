"""Sonda temporanea: trova la pagina degli sfratti sul sito dell'Ufficio Centrale di Statistica (via proxy IT)."""
import re
import requests

PROXIFLY = "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/countries/IT/data.txt"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) dati-comuni/1.0"
PAGINE = ["https://ucs.interno.gov.it/", "https://www.interno.gov.it/it/sala-stampa/dati-e-statistiche",
          "https://ucs.interno.gov.it/ucs/contenuti/index.htm"]


def prova(u, t=(6, 25)):
    try:
        r = S.get(u, timeout=t)
        return r
    except requests.RequestException as e:
        return e


from collections import Counter
esiti = Counter()
r = prova(PAGINE[0])
print("diretto:", getattr(r, "status_code", r))
trovato = getattr(r, "status_code", 0) == 200
if not trovato:
    righe = requests.get(PROXIFLY, timeout=60).text.split()
    print(len(righe), "proxy")
    for riga in righe[:500]:
        u = riga.replace("socks5://", "socks5h://")
        S.proxies = {"http": u, "https": u}
        r = prova(PAGINE[0])
        esiti[getattr(r, "status_code", type(r).__name__)] += 1
        if getattr(r, "status_code", 0) == 200:
            print("proxy", u, dict(esiti))
            trovato = True
            break
    print(dict(esiti))
if not trovato:
    raise SystemExit("nessun proxy")
visti = set()
coda = list(PAGINE)
while coda and len(visti) < 40:
    u = coda.pop(0)
    if u in visti:
        continue
    visti.add(u)
    r = prova(u, (10, 60))
    print("\n==", u, getattr(r, "status_code", r))
    if not hasattr(r, "text"):
        continue
    for href, testo in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', r.text, re.S):
        testo = re.sub(r"<[^>]+>|\s+", " ", testo).strip()
        if re.search(r"sfratt|rilascio|INT.?00004|statistic|pubblicazion|excel|\.zip", href + testo, re.I):
            full = requests.compat.urljoin(u, href)
            print("  ", testo[:90], "->", full)
            if re.search(r"sfratt|rilascio|INT.?00004|pubblicazion", href + testo, re.I) and full.startswith("http") \
                    and "interno" in full and not re.search(r"\.(zip|pdf|xlsx?)$", full, re.I):
                coda.append(full)
