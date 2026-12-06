import requests, io, zipfile, re, openpyxl
H={"User-Agent":"Mozilla/5.0"}
r=requests.get("https://esploradati.istat.it/databrowser/DWL/Servizi/DCSC_Occupancy_in_collective_accommodation.zip",headers=H,timeout=300)
z=zipfile.ZipFile(io.BytesIO(r.content))
for n in z.namelist():
    wb=openpyxl.load_workbook(io.BytesIO(z.read(n)),read_only=True)
    for ws in wb.worksheets:
        print("##",n,ws.title,ws.max_row,ws.max_column)
        for i,row in enumerate(ws.iter_rows(values_only=True)):
            if i>9: break
            print("  ",row[:16])
r=requests.get("https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/fiscalitalocale/nuova_addcomirpef/download/tabella.htm?privacy=ok",headers=H,timeout=60)
t=r.text
for m in re.finditer(r'(href|src|action)\s*=\s*["\']([^"\']+)',t): print("L",m.group(2))
for m in re.finditer(r'<option[^>]*value=["\']?([^"\'> ]*)[^>]*>([^<]*)',t): print("O",m.group(1),m.group(2).strip())
print(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t))[:3000])
r=requests.get("https://www.finanze.gov.it/it/il-dipartimento/Analisi-economiche-e-fiscali-note-tematiche/archivio/capacita-fiscale-comuni-/",headers=H,timeout=60)
for m in re.finditer(r'href="([^"]+\.(xlsx?|zip|csv|pdf))"',r.text,re.I): print("CF",m.group(1))
