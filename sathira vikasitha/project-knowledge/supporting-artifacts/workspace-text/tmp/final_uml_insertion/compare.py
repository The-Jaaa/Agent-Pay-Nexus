from pathlib import Path
import xml.etree.ElementTree as ET,hashlib,json,re
root=Path(r'C:/Users/USER/Documents/ChatGPT/proj')
zdir=root/'tmp/final_uml_insertion/extracted';latest=root/'output/AgentPay_Nexus_Final_UML_Corrected'
pairs=[
(zdir/'01_Jayalath_Shopping_Agent.drawio',latest/'01_Conversational_Shopping_Agent/00_All_Five_Diagrams.drawio'),
(zdir/'02_Dahamsa_Merchant_Cart.drawio',latest/'02_Merchant_and_Cart/00_All_Five_Diagrams.drawio'),
(zdir/'03_Seneviratne_Wallet_AP2.drawio',latest/'03_Secure_Wallet_and_AP2_Mandates/00_All_Five_Diagrams.drawio'),
(zdir/'04_Udeshika_Audit.drawio',latest/'04_Audit_Transaction_and_Monitoring/00_All_Five_Diagrams.drawio'),
(zdir/'05_Kamburawala_Mock_Bank.drawio',latest/'05_Mock_Bank_and_Payment/00_All_Five_Diagrams.drawio')]
def cell_sig(diag):
 m=diag.find('mxGraphModel');out=[]
 for c in m.findall('.//mxCell'):
  g=c.find('mxGeometry')
  gd=tuple(sorted((k,v) for k,v in (g.attrib.items() if g is not None else []) if k not in ('as',)))
  out.append((c.get('id'),c.get('parent'),c.get('source'),c.get('target'),c.get('vertex'),c.get('edge'),c.get('value') or '',c.get('style') or '',gd))
 return out
for a,b in pairs:
 ta,tb=ET.parse(a).getroot(),ET.parse(b).getroot()
 print('\n',a.name)
 for i,(da,db) in enumerate(zip(ta.findall('diagram'),tb.findall('diagram'))):
  sa,sb=cell_sig(da),cell_sig(db)
  print(i,da.get('name'),'same',sa==sb,'cells',len(sa),len(sb),'onlyA',len(set(sa)-set(sb)),'onlyB',len(set(sb)-set(sa)))
  if sa!=sb:
   va=sorted(x[6] for x in sa if x[6]);vb=sorted(x[6] for x in sb if x[6])
   print(' valuesSame',va==vb,'A extra values',sorted(set(va)-set(vb))[:5],'B extra values',sorted(set(vb)-set(va))[:5])
