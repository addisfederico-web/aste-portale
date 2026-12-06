import re, requests, io, csv
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36", "Accept-Language": "it-IT"})
for u in ["https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/elenchi-generali-aggiornati-in-tempo-reale/",
          "https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/ricerca-delibere-e-regolamenti-per-singola-provincia/"]:
    r = S.get(u, timeout=60); print("--", r.status_code, u)
    for l in sorted(set(re.findall(r'(?:href|src|action|data-[a-z]+)="([^"#]+)"', r.text))):
        if not re.search(r"\.(css|png|jpg|svg|ico|woff2?)$", l) and not l.startswith("/it/") : print("   ", l)
    for m in re.findall(r'(https?://[^"\'\s<>]+(?:php|csv|xls|json)[^"\'\s<>]*)', r.text)[:20]: print("   U", m)
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", r.text, flags=re.S)
    print("   TESTO:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[3000:6500])
