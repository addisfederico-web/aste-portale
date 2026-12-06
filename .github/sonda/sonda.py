import re, requests
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"})
U = "https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/ricerca-delibere-e-regolamenti-per-singola-provincia/"
for r_, p_, a_ in [("MARCHE", "ANCONA", "2026"), ("PUGLIA", "BARI", "2026"), ("SARDEGNA", "SASSARI", "2026")]:
    r = S.get(U, params={"r": r_, "p": p_, "a": a_}, timeout=60)
    j = r.text.find("list-tributi-prov")
    blocco = r.text[j:j+8000] if j > 0 else ""
    print("==", p_, r.status_code, len(r.text))
    print("   LINK:", sorted(set(re.findall(r'href="([^"]+)"', blocco)))[:12])
    print("   TESTO:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", blocco))[:1500])
