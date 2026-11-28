from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET
import hashlib,json
root=Path(r'C:/Users/USER/Documents/ChatGPT/proj')
tmp=root/'tmp/final_uml_insertion/extracted'
tmp.mkdir(parents=True,exist_ok=True)
zp=Path(r'C:/Users/USER/Downloads/AgentOps.zip')
with ZipFile(zp) as z:z.extractall(tmp)
def parse(p):
 raw=p.read_bytes();tree=ET.fromstring(raw);pages=[]
 for d in tree.findall('diagram'):
  pages.append({'name':d.get('name'),'id':d.get('id'),'compressed':d.find('mxGraphModel') is None,'chars':len(d.text or '') if d.find('mxGraphModel') is None else len(ET.tostring(d))})
 return {'file':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'pages':pages}
data=[parse(p) for p in sorted(tmp.glob('*.drawio'))]
print(json.dumps(data,indent=2))
print('POSSIBLE MATCHES')
latest=root/'output/AgentPay_Nexus_Final_UML_Corrected'
for p in sorted(latest.rglob('00_All_Five_Diagrams.drawio')) if latest.exists() else []:print(json.dumps(parse(p)))
