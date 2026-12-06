"""Converte i file annuali sugli sfratti (Ministero dell'Interno - Ufficio Centrale di Statistica)
caricati in importa/sfratti/ in CSV: un CSV per ogni foglio Excel o tabella del PDF.
L'originale viene spostato in dati/sfratti/originali/ (resta nello storico del repo).
"""
from __future__ import annotations

import csv
import re
import shutil
import subprocess
import sys
from pathlib import Path

IN = Path("importa/sfratti")
OUT = Path("dati/sfratti")


def nome(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def scrivi(path: Path, righe: list[list[str]]) -> None:
    righe = [r for r in righe if any(c.strip() for c in r)]
    if righe:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(righe)
        print(f"  {path} ({len(righe)} righe)")


def excel(p: Path) -> None:
    import pandas as pd
    fogli = pd.read_excel(p, sheet_name=None, header=None, dtype=str)
    for titolo, df in fogli.items():
        righe = df.fillna("").astype(str).values.tolist()
        suff = f"_{nome(titolo)}" if len(fogli) > 1 else ""
        scrivi(OUT / f"{nome(p.stem)}{suff}.csv", [[c.strip() for c in r] for r in righe])


def pdf(p: Path) -> None:
    t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
    righe = [re.split(r"\s{2,}", r.strip()) for r in t.splitlines() if r.strip()]
    scrivi(OUT / f"{nome(p.stem)}.csv", righe)


def main() -> int:
    file = [p for p in IN.glob("*") if p.is_file() and p.name != "LEGGIMI.txt"]
    for p in file:
        print(p.name)
        suf = p.suffix.lower()
        if suf in (".xls", ".xlsx", ".ods"):
            excel(p)
        elif suf == ".pdf":
            pdf(p)
        elif suf == ".csv":
            shutil.copy(p, OUT / f"{nome(p.stem)}.csv")
        else:
            print("  formato non gestito, lasciato com'è")
            continue
        (OUT / "originali").mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), OUT / "originali" / p.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
