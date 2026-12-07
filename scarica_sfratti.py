"""Scarica dal sito dell'Ufficio Centrale di Statistica del Ministero dell'Interno (ucs.interno.gov.it) le
pubblicazioni annuali sugli sfratti (indagine INT 00004) degli anni che mancano in dati/sfratti/originali/
e le mette in importa/sfratti/, da dove importa_sfratti.py le elabora.

Il sito rifiuta i collegamenti dai server di GitHub (HTTP 403): in quel caso si passa da un proxy pubblico
italiano (elenchi proxifly e proxyscrape). Il traffico resta HTTPS con verifica del certificato: il proxy fa
solo da tunnel cifrato e non può leggere né alterare i file.
"""
from __future__ import annotations

import html
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

import requests

SITO = "https://ucs.interno.gov.it/"
IN = Path("importa/sfratti")
ORIG = Path("dati/sfratti/originali")
PROXY_IT_PROXIFLY = "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/countries/IT/data.txt"
PROXY_IT_LIVE = ("https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport"
                 "&format=text&country=it&timeout=10000")
PROXY_IT = "https://raw.githubusercontent.com/proxyscrape/free-proxy-list/main/proxies/countries/it/data.json"
MAX_PROXY_DA_PROVARE = 120
MAX_PAGINE = 60
TEMA = re.compile(r"sfratt|rilascio.{0,20}immobil|INT.?0*4\b|INT.?00004", re.I)
NAVIGA = re.compile(r"pubblicazion|statistic|territorio|indagin|rilevazion|sfratt|rilascio|annuario|allegat", re.I)

sessione = requests.Session()
sessione.headers["User-Agent"] = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                                  "Chrome/131.0 Safari/537.36")


def raggiungibile(timeout=(6, 25)) -> bool:
    try:
        return sessione.get(SITO, timeout=timeout).status_code == 200
    except requests.RequestException:
        return False


def elenco_proxy() -> list[str]:
    elenco = []
    for fonte in (PROXY_IT_PROXIFLY, PROXY_IT_LIVE):
        try:
            elenco += [r.strip() for r in requests.get(fonte, timeout=60).text.split() if "://" in r]
        except requests.RequestException as e:
            print(f"Elenco proxy non disponibile ({fonte}): {e}")
    try:
        statico = [p for p in requests.get(PROXY_IT, timeout=60).json() if p.get("country_code", "").upper() == "IT"]
        statico.sort(key=lambda p: (-(p.get("uptime_percent") or 0), p.get("latency_ms") or 9999))
        elenco += [f"{p['protocol']}://{p['ip']}:{p['port']}" for p in statico]
    except (requests.RequestException, ValueError) as e:
        print(f"Elenco proxy su GitHub non disponibile: {e}")
    visti = set()
    return [u.replace("socks5://", "socks5h://") for u in elenco if not (u in visti or visti.add(u))]


def collega() -> bool:
    if raggiungibile():
        print("Sito raggiungibile direttamente")
        return True
    elenco = elenco_proxy()
    print(f"{len(elenco)} proxy italiani nell'elenco, ne provo al massimo {MAX_PROXY_DA_PROVARE}")
    for url in elenco[:MAX_PROXY_DA_PROVARE]:
        sessione.proxies = {"http": url, "https": url}
        if raggiungibile():
            print(f"Uso il proxy {url}")
            return True
    sessione.proxies = {}
    return False


def anno_dati(nome: str) -> int | None:
    m = re.search(r"dati[ _]?(\d{4})", nome) or re.search(r"(20\d\d)", nome)
    return int(m.group(1)) if m else None


def nome_file(r: requests.Response, url: str) -> str:
    cd = r.headers.get("content-disposition", "")
    m = re.search(r"filename\*=(?:UTF-8'')?([^;]+)", cd, re.I) or re.search(r'filename="?([^";]+)', cd, re.I)
    nome = unquote(m.group(1)).strip() if m else unquote(Path(urlparse(url).path).name)
    return re.sub(r'[\\/:*?"<>|]+', "_", nome).replace("Download_", "")


def main() -> int:
    anni_presenti = {anno_dati(p.name) for p in ORIG.glob("*")}
    if not collega():
        print("Sito non raggiungibile oggi (né direttamente né tramite proxy): si riprova alla prossima esecuzione")
        return 0
    coda, viste, file, pubblicazioni = [SITO], set(), {}, {}
    while coda and len(viste) < MAX_PAGINE:
        u = coda.pop(0)
        if u in viste:
            continue
        viste.add(u)
        try:
            r = sessione.get(u, timeout=(10, 90))
        except requests.RequestException as e:
            print(f"  {u}: {e}")
            continue
        print(f"  pagina {u}: HTTP {r.status_code}, {len(r.text)} caratteri")
        if r.status_code != 200 or "html" not in r.headers.get("content-type", ""):
            continue
        # pagina di un'indagine: ogni pubblicazione ha i pulsanti downloadFilesZip([file...], "titolo", ...)
        # che il browser riunisce in uno zip "<titolo>.zip"
        for lista, titolo in re.findall(r"downloadFilesZip\(\s*(\[[^\]]*\])\s*,\s*[\"'`]([^\"'`]+)[\"'`]", html.unescape(r.text)):
            if TEMA.search(titolo):
                try:
                    urls = [urljoin(u, x) for x in json.loads(lista)]
                except ValueError:
                    continue
                pubblicazioni[html.unescape(titolo).strip()] = urls
        for href, testo in re.findall(r'href="([^"#]+)"[^>]*>(.*?)</a>', r.text, re.S | re.I):
            testo = re.sub(r"<[^>]+>|\s+", " ", testo).strip()
            pieno = urljoin(u, href.replace("&amp;", "&"))
            if urlparse(pieno).netloc != urlparse(SITO).netloc:
                continue
            chiave = unquote(pieno) + " " + testo
            if "Download:" in pieno or re.search(r"\.(zip|xlsx?|pdf)$", pieno, re.I):
                if TEMA.search(chiave):
                    file[pieno] = testo
            elif NAVIGA.search(chiave) and pieno not in viste:
                (coda.insert(0, pieno) if TEMA.search(chiave) else coda.append(pieno))
    print(f"{len(viste)} pagine visitate, {len(pubblicazioni)} pubblicazioni e {len(file)} file sugli sfratti trovati")
    IN.mkdir(parents=True, exist_ok=True)
    nuovi = 0
    for titolo, urls in sorted(pubblicazioni.items()):
        print(f"  {titolo}: {len(urls)} file")
        nome = re.sub(r'[\\/:*?"<>|]+', "_", titolo) + ".zip"
        anno = anno_dati(titolo)
        if anno is None or anno in anni_presenti or (ORIG / nome).exists():
            continue
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for url in urls:
                try:
                    r = sessione.get(url, timeout=(10, 300))
                except requests.RequestException as e:
                    print(f"  {url}: {e}")
                    break
                if r.status_code != 200:
                    print(f"  {url}: HTTP {r.status_code}")
                    break
                z.writestr(unquote(url.rsplit("/", 1)[-1]), r.content)
            else:
                urls = None
        if urls is not None:  # un file non scaricato: la pubblicazione si riprova la volta successiva
            continue
        (IN / nome).write_bytes(buf.getvalue())
        print(f"  nuovo: {nome} ({len(buf.getvalue()) / 1e6:.1f} MB)")
        nuovi += 1
    for url, testo in file.items():
        try:
            r = sessione.get(url, timeout=(10, 300))
        except requests.RequestException as e:
            print(f"  {url}: {e}")
            continue
        if r.status_code != 200 or len(r.content) < 1000 or "html" in r.headers.get("content-type", ""):
            continue
        nome = nome_file(r, url)
        anno = anno_dati(nome) or anno_dati(testo)
        if anno is None or anno in anni_presenti or (ORIG / nome).exists():
            continue
        (IN / nome).write_bytes(r.content)
        print(f"  nuovo: {nome} ({len(r.content) / 1e6:.1f} MB)")
        nuovi += 1
    print(f"{nuovi} file nuovi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
