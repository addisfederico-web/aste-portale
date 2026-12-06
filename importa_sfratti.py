"""Sfratti per provincia e regione dal 2004 (Ministero dell'Interno - Ufficio Centrale di Statistica,
indagine INT 00004 "Procedure di rilascio di immobili ad uso abitativo").

I file annuali (zip con Excel o PDF, come scaricati dal sito) si caricano in importa/sfratti/.
Lo script li legge tutti, ne estrae le righe delle tabelle provinciali e regionali e costruisce:

  dati/sfratti/sfratti_province.csv   anno, provincia, codice e sigla Istat, provvedimenti emessi per
                                      causa (capoluogo / resto della provincia), totale, richieste di
                                      esecuzione, sfratti eseguiti
  dati/sfratti/sfratti_regioni.csv    stesse colonne per regione e Italia
I file caricati vengono spostati in dati/sfratti/originali/.
"""
from __future__ import annotations

import csv
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd
import requests

IN = Path("importa/sfratti")
OUT = Path("dati/sfratti")
ORIG = OUT / "originali"
COMUNI = "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv"
CAMPI = ["necessita_locatore_capoluogo", "necessita_locatore_resto_provincia", "finita_locazione_capoluogo",
         "finita_locazione_resto_provincia", "morosita_altra_causa_capoluogo", "morosita_altra_causa_resto_provincia",
         "provvedimenti_totale", "richieste_esecuzione", "sfratti_eseguiti"]
REGIONI = {"piemonte", "valle d aosta", "lombardia", "trentino alto adige", "veneto", "friuli venezia giulia",
           "liguria", "emilia romagna", "toscana", "umbria", "marche", "lazio", "abruzzo", "molise", "campania",
           "puglia", "basilicata", "calabria", "sicilia", "sardegna", "italia", "totale", "nord", "centro", "sud",
           "isole", "nord ovest", "nord est", "mezzogiorno", "totale italia", "friuli v g", "trentino a a",
           "valle d aosta vallee d aoste", "emilia", "friuli", "trentino"}
REGIONI_PREFISSO = sorted((r for r in REGIONI if " " in r or len(r) > 6), key=len, reverse=True)
# denominazioni usate dal Ministero diverse da quelle Istat
ALIAS = {"bolzano": "bolzano bozen", "aosta": "valle d aosta vallee d aoste", "monza": "monza e della brianza",
         "monza brianza": "monza e della brianza", "monza e brianza": "monza e della brianza",
         "pesaro": "pesaro e urbino", "massa": "massa carrara", "forli": "forli cesena", "barletta": "barletta andria trani",
         "barletta andria": "barletta andria trani", "reggio calabria": "reggio di calabria",
         "reggio emilia": "reggio nell emilia", "vibo": "vibo valentia", "verbania": "verbano cusio ossola",
         "verbano c o": "verbano cusio ossola", "carbonia": "sud sardegna", "sud sardegna": "sud sardegna",
         "forli e cesena": "forli cesena"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = s.replace("valle d'aosta", "valle d aosta")
    return re.sub(r"[^a-z]+", " ", s).strip()


def numero(v) -> float | None:
    s = str(v).strip().replace(" ", "")
    if s in ("", "nan", "-", "--"):
        return 0.0 if s in ("-", "--") else None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s) or re.fullmatch(r"-?\d+,\d+", s):
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def da_valori(nome: str, valori: list) -> list | None:
    """Riga con 12 valori: 6 per causa, totale, var%, richieste, var%, eseguiti, var%."""
    v = [numero(x) for x in valori]
    if len(v) < 12 or any(v[i] is None for i in (0, 1, 2, 3, 4, 5, 6)):
        return None
    if abs(sum(v[0:6]) - v[6]) > 1:  # il totale deve tornare: altrimenti non è una riga della tabella
        return None
    return [int(v[0]), int(v[1]), int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]),
            "" if v[8] is None else int(v[8]), "" if v[10] is None else int(v[10]),
            [v[7], v[9], v[11]]]  # variazioni % sull'anno precedente (totale, richieste, eseguiti)


def righe_excel(p: Path):
    try:
        fogli = pd.read_excel(p, sheet_name=None, header=None, dtype=str)
    except ValueError:
        motore = "xlrd" if p.read_bytes()[:4] == b"\xd0\xcf\x11\xe0" else "openpyxl"
        try:
            fogli = pd.read_excel(p, sheet_name=None, header=None, dtype=str, engine=motore)
        except Exception as e:
            print(f"  {p.name}: non leggibile ({e})")
            return
    for _, df in fogli.items():
        if df.shape[1] < 13:
            continue
        for r in df.fillna("").values.tolist():
            nome = str(r[0]).strip()
            if not nome or re.match(r"^\d{4}$", nome):
                continue
            x = da_valori(nome, r[1:13])
            if x:
                yield nome, x


def righe_pdf(p: Path):
    t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
    for riga in t.splitlines():
        parti = [x for x in re.split(r"\s{2,}", riga.strip()) if x]
        if len(parti) < 13:
            continue
        valori, testo = parti[-12:], parti[:-12]
        if not testo:
            continue
        x = da_valori(testo[-1], valori)
        if x:
            yield testo[-1].strip(), x


def ricava_anni_mancanti(tab: dict) -> None:
    """Se un anno manca (file della fonte danneggiati, come per il 2020) ma c'è l'anno successivo, ricava
    totale, richieste di esecuzione e sfratti eseguiti dalle variazioni % pubblicate nell'anno successivo.
    Le cause (capoluogo / resto provincia) restano vuote."""
    anni = {a for a, _ in tab}
    for (anno, k), (nome, v) in list(tab.items()):
        prec = anno - 1
        if prec in anni or (prec, k) in tab or prec < min(anni):
            continue
        var = v[9]
        nuovo = [""] * 6
        for valore, pct in ((v[6], var[0]), (v[7], var[1]), (v[8], var[2])):
            ok = isinstance(valore, int) and pct is not None and pct > -100
            nuovo.append(round(valore / (1 + pct / 100)) if ok else "")
        tab[(prec, k)] = (nome, nuovo + [[None, None, None], "ricavato dalle variazioni % dell'anno successivo"])


def province_istat() -> dict[str, tuple[str, str]]:
    r = requests.get(COMUNI, timeout=120)
    t = r.content.decode("cp1252", errors="replace")
    rd = csv.reader(io.StringIO(t), delimiter=";")
    h = next(rd)
    i_cod = next(i for i, c in enumerate(h) if "Codice dell'Unità territoriale sovracomunale" in c or "Codice Provincia" in c)
    i_nome = next(i for i, c in enumerate(h) if "Denominazione dell'Unità territoriale sovracomunale" in c)
    i_sigla = next(i for i, c in enumerate(h) if "Sigla automobilistica" in c)
    out = {}
    for x in rd:
        if len(x) > max(i_cod, i_nome, i_sigla):
            for n in x[i_nome].split("/"):
                out[norm(n)] = (x[i_cod].zfill(3), x[i_sigla], x[i_nome])
            out[norm(x[i_nome])] = (x[i_cod].zfill(3), x[i_sigla], x[i_nome])
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ORIG.mkdir(parents=True, exist_ok=True)
    nuovi = [p for p in IN.glob("*") if p.is_file() and p.name != "LEGGIMI.txt"]
    for p in nuovi:  # i file caricati diventano parte dell'archivio degli originali
        shutil.move(str(p), ORIG / p.name)
    province, regioni = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for p in sorted(ORIG.glob("*")):
            m = re.search(r"dati[ _]?(\d{4})", p.name) or re.search(r"(20\d\d)", p.name)
            if not m:
                print(f"{p.name}: anno non riconosciuto")
                continue
            anno = int(m.group(1))
            file = []
            if p.suffix.lower() == ".zip":
                d = Path(tmp) / p.stem
                zipfile.ZipFile(p).extractall(d)
                file = [f for f in d.rglob("*") if f.is_file()]
            else:
                file = [p]
            n = 0
            for f in file:
                suf = f.suffix.lower()
                if suf in (".xls", ".xlsx"):
                    gen = righe_excel(f)
                elif suf == ".pdf":
                    gen = righe_pdf(f)
                else:
                    continue
                for nome, valori in gen:
                    k = norm(nome)
                    for r in REGIONI_PREFISSO:  # "Emilia Romagna Bologna": riga del PDF con regione e provincia unite
                        if k.startswith(r + " ") and k != r:
                            k = k[len(r) + 1:]
                            break
                    if k in ("a", "a a", "adige", "alto adige", "v g", "provincia", "") or len(k) < 3:
                        continue  # pezzi di intestazione di regione spezzati dal PDF
                    dest = regioni if k in REGIONI else province
                    if (anno, k) not in dest:
                        dest[(anno, k)] = (nome, valori)
                        n += 1
            print(f"{anno}: {n} righe da {p.name[:70]}")
    ricava_anni_mancanti(province)
    ricava_anni_mancanti(regioni)
    mappa = province_istat()
    with (OUT / "sfratti_province.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anno", "provincia", "codice_provincia", "sigla"] + CAMPI + ["fonte"])
        senza = set()
        for (anno, k), (nome, v) in sorted(province.items()):
            cod, sigla, ufficiale = mappa.get(ALIAS.get(k, k), mappa.get(k, ("", "", "")))
            pulito = re.sub(r"\s*\(.*$", "", nome).strip()
            if not cod:
                senza.add(pulito)
            w.writerow([anno, ufficiale or pulito, cod, sigla] + v[:9] + [v[10] if len(v) > 10 else "pubblicazione"])
    with (OUT / "sfratti_regioni.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anno", "regione"] + CAMPI + ["fonte"])
        for (anno, k), (nome, v) in sorted(regioni.items()):
            w.writerow([anno, re.sub(r"\s*\(.*$", "", nome).strip()] + v[:9] + [v[10] if len(v) > 10 else "pubblicazione"])
    anni = sorted({a for a, _ in province})
    print(f"province: {len(province)} righe, anni {anni}")
    print(f"senza codice Istat (province soppresse o nomi diversi): {sorted(senza)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
