"""Reformat a COPY of the existing component model for a printed overview.

Node and dependency sets are invariant. Long source labels are retained as XML
metadata and in the unchanged original, while the report view uses short labels.
"""
from pathlib import Path
import xml.etree.ElementTree as E
import hashlib,json,re,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/AgentPay_Nexus_Interim_Report_Academic_Revision'
QA=ROOT/'tmp/interim_academic_revision'
ASSET=OUT/'Architecture';ASSET.mkdir(exist_ok=True)
src=ROOT/'output/diagrams/AgentOps_Overall_UML_Component_Diagram.drawio'
assert src.exists()
hashfile=QA/'source_hashes.json';hashes=json.loads(hashfile.read_text())
hashes[str(src.resolve())]=hashlib.sha256(src.read_bytes()).hexdigest()
hashfile.write_text(json.dumps(hashes,indent=2),encoding='utf-8')
shutil.copy2(src,ASSET/'Existing_Component_Model_Unchanged.drawio')
tree=E.parse(src);root=tree.getroot();graph=root.find('.//mxGraphModel')
graph.set('pageWidth','1120');graph.set('pageHeight','650')
cells={c.get('id'):c for c in graph.findall('.//mxCell')}
positions={
 'title':(0,0,1120,28),'boundary':(105,37,790,600),
 'user':(0,70,75,55),'webClient':(130,65,160,85),
 'identity':(365,65,180,85),'llm':(915,65,180,85),
 'shoppingAgent':(130,240,170,85),'merchant':(365,240,180,85),
 'wallet':(130,410,170,85),'bank':(365,410,180,85),
 'audit':(705,300,175,100),'transactionStore':(195,550,350,80),
 'auditStore':(705,550,175,80),
 'protocolNote':(0,170,100,90),'legend':(565,553,125,66)}
names={
 'user':'User','webClient':'Web Client','identity':'Identity &amp; Access Control',
 'llm':'LLM Provider','shoppingAgent':'Conversational Shopping Agent',
 'merchant':'Merchant &amp; Cart Service','wallet':'Secure Wallet &amp; AP2 Mandates',
 'bank':'Mock Bank &amp; Payment Service','audit':'Audit &amp; Monitoring Service',
 'transactionStore':'PostgreSQL Transaction Store','auditStore':'Append-only Audit Event Store'}
for key,box in positions.items():
 c=cells[key];g=c.find('mxGeometry')
 for k,v in zip(['x','y','width','height'],box):g.set(k,str(v))
 c.set('sourceLabel',c.get('value',''))
 if key in names:
  c.set('value',names[key])
  shape='shape=component;' if key not in ['user','transactionStore','auditStore','llm'] else 'shape=cylinder3;' if key in ['transactionStore','auditStore'] else 'rounded=0;'
  c.set('style',shape+'html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;strokeWidth=1.4;fontFamily=Times New Roman;fontSize=15;align=center;verticalAlign=middle;spacing=9;'+('spacingLeft=28;' if shape.startswith('shape=component') else ''))
  if key in ['transactionStore','auditStore']:
   c.set('style',c.get('style')+'verticalAlign=bottom;spacingBottom=8;fontSize=14;')
 elif key=='title':
  c.set('value','Proposed component architecture')
  c.set('style','text;html=1;fontFamily=Times New Roman;fontSize=19;fontStyle=1;align=center;strokeColor=none;fillColor=none;fontColor=#000000;')
 elif key=='boundary':
  c.set('value','AgentPay Nexus')
  c.set('style','swimlane;startSize=20;fillColor=#FFFFFF;swimlaneFillColor=#FFFFFF;strokeColor=#000000;strokeWidth=1;fontFamily=Times New Roman;fontSize=14;fontColor=#000000;align=left;spacingLeft=8;')
 elif key=='protocolNote':
  c.set('value','Dashed arrow: source uses target capability')
  c.set('style','text;html=1;whiteSpace=wrap;align=left;fontFamily=Times New Roman;fontSize=12;fontColor=#000000;strokeColor=none;fillColor=#FFFFFF;')
 elif key=='legend':
  c.set('value','Stores represent proposed logical responsibilities.')
  c.set('style','text;html=1;whiteSpace=wrap;align=left;fontFamily=Times New Roman;fontSize=12;fontColor=#000000;strokeColor=none;fillColor=#FFFFFF;')

# Remove separate long label boxes only; their source text is retained on edges.
label_ids=[k for k in cells if k.startswith('l') and k not in ['llm','legend']]
for key in label_ids:
 c=cells[key];parent=next(p for p in root.iter() if c in list(p));parent.remove(c)

routes={
 'eUserWeb':([],1,.5,0,.5),'eWebIdentity':([],1,.5,0,.5),
 'eWebAgent':([], .5,1,.5,0),'eAgentMerchant':([],1,.45,0,.45),
 'eAgentWallet':([], .35,1,.35,0),
 'eWalletMerchant':([(330,445),(330,350),(440,350)],1,.4,.42,1),
 'eWalletBank':([],1,.72,0,.72),
 'eAgentLlm':([(285,210),(1005,210)],.9,0,.5,1),
 'eIdentityAudit':([(570,108),(570,320)],1,.5,0,.2),
 'eAgentAudit':([(215,220),(610,220),(610,340)],.5,0,0,.4),
 'eMerchantAudit':([(590,285),(590,350)],1,.53,0,.5),
 'eWalletAudit':([(315,470),(315,515),(630,515),(630,365)],1,.7,0,.65),
 'eBankAudit':([(665,445),(665,380)],1,.42,0,.8),
 'eAuditStore':([], .5,1,.5,0),
 'eAgentDb':([(115,290),(115,580)],0,.6,0,.46),
 'eMerchantDb':([(685,310),(685,530),(500,530)],1,.82,.87,0),
 'eWalletDb':([], .6,1,.1,0),'eBankDb':([],.5,1,.74,0)}
for key,(points,ex,ey,enx,eny) in routes.items():
 c=cells[key]
 c.set('style',f'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#000000;strokeWidth=1.2;dashed=1;endArrow=open;endFill=0;endSize=9;jumpStyle=arc;jumpSize=6;exitX={ex};exitY={ey};entryX={enx};entryY={eny};fontFamily=Times New Roman;fontSize=12;fontColor=#000000;labelBackgroundColor=#FFFFFF;')
 c.set('sourceLabel',cells.get('l'+key[1:],E.Element('x')).get('value',''))
 g=c.find('mxGeometry')
 for child in list(g):g.remove(child)
 if points:
  a=E.SubElement(g,'Array',{'as':'points'})
  for x,y in points:E.SubElement(a,'mxPoint',{'x':str(x),'y':str(y)})
 # A few short edge labels clarify the central path without obscuring routes.
 labels={'eUserWeb':'','eWebIdentity':'role access','eWebAgent':'shopping',
  'eAgentMerchant':'products','eAgentWallet':'review',
  'eWalletBank':'payment','eWalletMerchant':'bound result',
  'eAgentLlm':'interpret intent','eAuditStore':'append / search'}
 c.set('value',labels.get(key,''))
 if key in ['eWebIdentity','eWalletBank','eAgentMerchant']:
  c.set('style',c.get('style')+'fontSize=11;')
original=E.parse(src).getroot()
before={(c.get('id'),c.get('source'),c.get('target')) for c in original.findall('.//mxCell') if c.get('edge')=='1'}
after={(c.get('id'),c.get('source'),c.get('target')) for c in root.findall('.//mxCell') if c.get('edge')=='1'}
assert before==after and len(before)==18
for key in names:assert key in cells
root.find('diagram').set('name','Existing component model report overview')
target=ASSET/'Component_Architecture_Report_View.drawio'
tree.write(target,encoding='utf-8',xml_declaration=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==hashes[str(src.resolve())]
startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW
exe=r'C:/Users/USER/AppData/Local/Programs/draw.io/draw.io.exe'
result=subprocess.run([exe,'--export','--format','png','--crop','--scale','3','--output',str(ASSET/'Component_Architecture_Report_View.png'),str(target)],startupinfo=startup,capture_output=True,text=True,timeout=90)
print(result.stdout,result.stderr)
assert result.returncode==0,result.returncode
(QA/'architecture_view_changes.json').write_text(json.dumps({'original':str(src),'report_view':str(target),'node_count':len(names),'dependency_count':18,'model_changes':'No node or dependency additions/removals. Labels condensed and geometry, typography and routing changed for print. Complete source labels retained as sourceLabel metadata and in unchanged original.'},indent=2),encoding='utf-8')
