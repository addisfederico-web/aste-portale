import re, requests, io
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36",
    "Referer": "https://www.finanze.gov.it/it/fiscalita/fiscalita-regionale-e-locale/Tributi-provinciali/regolamenti-e-tariffericerca/elenchi-generali-aggiornati-in-tempo-reale/"})
t = S.get("https://www.finanze.gov.it/export/system/modules/it.gov.sogei.tributi.formatters/resources/js/main.js", timeout=60).text
i = t.find("function download"); print("DOWNLOAD FN:", t[i:i+900].replace("\n", " "))
i = t.find("function exportData"); print("EXPORT FN:", t[i:i+900].replace("\n", " "))
p = S.get(S.headers["Referer"], timeout=60).text
for m in re.findall(r'<li[^>]*data-anno[^>]*>.*?</li>', p, re.S)[:4]: print("LI:", re.sub(r"\s+", " ", m)[:400])
for pre in ["https://www.finanze.gov.it", "https://www.finanze.gov.it/export"]:
    for q in ["downloadxls.jsp?a=2026", "downloadxls.jsp?a=2025"]:
        u = pre + "/system/modules/it.gov.sogei.tributi.formatters/formatters/" + q
        try:
            r = S.get(u, timeout=120); print("--", r.status_code, r.headers.get("content-type"), len(r.content), u); print("   ", r.content[:200])
            if r.status_code == 200 and len(r.content) > 1000:
                open("/tmp/x.bin", "wb").write(r.content)
                try:
                    import openpyxl
                    wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=True)
                    for ws in wb.worksheets:
                        print("   SHEET", ws.title, ws.max_row)
                        for j, row in enumerate(ws.iter_rows(values_only=True)):
                            if j > 8: break
                            print("     ", row)
                except Exception as e:
                    print("   non xlsx:", e)
        except Exception as e:
            print("ERR", u, e)
