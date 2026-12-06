import re, requests
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"})
for js in ["/export/system/modules/it.gov.sogei.tributi.formatters/resources/js/main.js", "/export/system/modules/it.gov.sogei.tributi.formatters/resources/js/regprov.js"]:
    t = S.get("https://www.finanze.gov.it" + js, timeout=60).text
    print("== JS", js, len(t))
    for m in sorted(set(re.findall(r'["\'`]((?:https?:)?/[^"\'`\s]{6,200})["\'`]', t))): print("   URL", m)
    for k in ["captcha", "ajax", "fetch(", "TEFA", "tefa", "anno", "elenc"]:
        for m in list(re.finditer(re.escape(k), t))[:3]:
            print(f"   [{k}]", t[max(0, m.start()-200):m.end()+200].replace("\n", " "))
r = S.get("https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/elenchi-generali-aggiornati-in-tempo-reale/", timeout=60)
i = r.text.find("Elenchi generali aggiornati in tempo r")
print("== HTML intorno", re.sub(r"\s+", " ", r.text[i:i+5000]))
