"""Unisce gli export CSV della Banca Dati Aste Giudiziarie (Ministero della Giustizia, pvp.giustizia.it)
nello storico dati/aste.csv.

Gli export si scaricano a mano dalla ricerca della Banca Dati (pulsante "Esporta file", file
ricerca_annunci.csv) e si caricano nella cartella importa/ (anche dal sito di GitHub). Il servizio di ricerca
del portale è protetto da reCAPTCHA, quindi non viene interrogato in automatico.

Per ogni annuncio si tengono tutte le colonne dell'export (nomi in minuscolo) più:
  prima_vista, ultima_vista   date (export) in cui l'annuncio è comparso la prima e l'ultima volta
La chiave di un annuncio è la prima colonna che identifica l'inserzione (id/numero inserzione/annuncio),
altrimenti l'impronta della riga. I file importati vengono spostati in importa/elaborati/ e poi eliminati.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
import sys
from datetime import date
from pathlib import Path

DATI = Path("dati")
STORICO = DATI / "aste.csv"
IMPORTA = Path("importa")


def decodifica(b: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("latin-1")


def norm(h: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", h.strip().lower()).strip("_")


def main() -> int:
    nuovi = sorted(p for p in IMPORTA.glob("*.csv"))
    if not nuovi:
        print("nessun export da importare")
        return 0
    storico: dict[str, dict] = {}
    colonne: list[str] = []
    if STORICO.exists():
        with STORICO.open(encoding="utf-8") as f:
            rd = csv.DictReader(f)
            colonne = list(rd.fieldnames or [])
            for r in rd:
                storico[r["chiave"]] = r
    oggi = str(date.today())
    for p in nuovi:
        testo = decodifica(p.read_bytes())
        sep = ";" if testo[:3000].count(";") > testo[:3000].count(",") else ","
        rd = csv.reader(io.StringIO(testo), delimiter=sep)
        righe = [r for r in rd if any(c.strip() for c in r)]
        i_head = next(i for i, r in enumerate(righe) if sum(1 for c in r if c.strip()) >= 3)
        head = [norm(h) or f"col{j}" for j, h in enumerate(righe[i_head])]
        id_col = next((h for h in head if re.search(r"(^id|inserzion|annunc|codice)", h)), None)
        for h in head:
            if h not in colonne:
                colonne.append(h)
        n = 0
        for r in righe[i_head + 1:]:
            x = dict(zip(head, (c.strip() for c in r)))
            chiave = x.get(id_col) if id_col and x.get(id_col) else hashlib.sha1("|".join(r).encode()).hexdigest()[:16]
            vecchio = storico.get(chiave, {})
            x.update({"chiave": chiave, "prima_vista": vecchio.get("prima_vista", oggi), "ultima_vista": oggi})
            storico[chiave] = {**vecchio, **x}
            n += 1
        print(f"{p.name}: {n} annunci")
        p.unlink()
    campi = ["chiave"] + [c for c in colonne if c not in ("chiave", "prima_vista", "ultima_vista")] + ["prima_vista", "ultima_vista"]
    DATI.mkdir(exist_ok=True)
    with STORICO.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campi, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(storico.values(), key=lambda r: (r.get("ultima_vista", ""), r["chiave"]), reverse=True))
    print(f"annunci nello storico: {len(storico)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
