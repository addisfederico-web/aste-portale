import re, requests, io, csv
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36",
    "Referer": "https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/elenchi-generali-aggiornati-in-tempo-reale/"})
p = S.get(S.headers["Referer"], timeout=60).text
print("RESTYPE:", re.findall(r'resType\s*=\s*["\']([^"\']+)', p)[:5])
for t in set(re.findall(r'resType\s*=\s*["\']([^"\']+)', p)) | {"AltriTributi", "Tributi"}:
    r = S.get(f"https://www.finanze.gov.it/system/modules/it.gov.sogei.tributi.formatters/formatters/downloadxls.jsp?a=2026&t={t}", timeout=120)
    txt = r.content.decode("cp1252", errors="replace")
    righe = list(csv.reader(io.StringIO(txt), delimiter=";"))
    print("== t=", t, r.status_code, len(righe))
    for x in righe[:6]: print("   ", x)
    from collections import Counter
    print("   tributi:", Counter(x[3] for x in righe[1:] if len(x) > 3).most_common(8))
    tefa = [x for x in righe[1:] if len(x) > 3 and re.search(r"ambient|tefa", x[3], re.I)]
    for x in tefa[:4]: print("   TEFA", x)
