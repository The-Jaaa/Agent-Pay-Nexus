from pathlib import Path
import subprocess,time
from pypdf import PdfReader
from generate_individual_contributions import OUT,TMP,MEMBERS,DRAWIO

for folder,owner,title,refs in MEMBERS:
    source=OUT/folder/'00_All_Five_Diagrams.drawio'
    pdf=TMP/(folder+'_combined.pdf')
    for attempt in range(3):
        try:
            subprocess.run([str(DRAWIO),'--disable-gpu','--export','--all-pages','--format','pdf','--crop','--output',str(pdf),str(source)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=45)
        except subprocess.TimeoutExpired:print('Retrying combined export: '+folder,flush=True)
        for _ in range(40):
            if pdf.exists() and pdf.stat().st_size>1000:break
            time.sleep(.1)
        if pdf.exists() and len(PdfReader(pdf).pages)==5:break
    assert pdf.exists() and len(PdfReader(pdf).pages)==5,folder
    print('PASS five rendered pages: '+folder,flush=True)
