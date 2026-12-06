import re, requests
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"})
U = "https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/ricerca-delibere-e-regolamenti-per-singola-provincia/"
p = S.get(U, timeout=60).text
i = p.find('class="reg-prov'); print("FORM:", re.sub(r"\s+", " ", p[i:i+2500]))
print("CAPTCHA nella pagina:", "captcha" in p.lower(), re.findall(r'class="[^"]*captcha[^"]*"', p)[:3])
opts = re.findall(r'<option value="([^"]+)"[^>]*>([^<]+)</option>', p)
print("OPZIONI:", opts[:12])
cod = next((v for v, t in opts if "ANCONA" in t.upper()), None)
for params in [{"p": cod}, {"p": cod, "a": "2026"}, {"p": cod, "anno": "2026"}]:
    r = S.get(U, params=params, timeout=60)
    links = sorted(set(re.findall(r'href="([^"]+\.(?:pdf|PDF|p7m)[^"]*)"', r.text)))
    dl = sorted(set(re.findall(r'href="([^"]*(?:download|showdoc|doc)[^"]*)"', r.text)))[:10]
    print("--", r.status_code, r.url, "pdf:", links[:5], "dl:", dl)
    j = r.text.find("list-tributi-prov"); print("   RES:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text[j:j+1500])) if j > 0 else "nessun risultato")
