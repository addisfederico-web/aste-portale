import re, requests
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"})
U = "https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/ricerca-delibere-e-regolamenti-per-singola-provincia/"
p = S.get(U, timeout=60).text
for m in re.finditer(r"<script(?![^>]*src)[^>]*>(.*?)</script>", p, re.S):
    s = m.group(1)
    if re.search(r"ANCONA|Marche|provinc", s, re.I): print("SCRIPT:", re.sub(r"\s+", " ", s)[:1500])
js = S.get("https://www.finanze.gov.it/export/system/modules/it.gov.sogei.tributi.formatters/resources/js/regprov.js", timeout=60).text
print("REGPROV:", re.sub(r"\s+", " ", js)[:3400])
