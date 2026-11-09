import shutil,json,subprocess
from pathlib import Path
import xml.etree.ElementTree as E
import correct_individual_contributions_final as f
f.CHANGES.update(json.loads((f.QA/'change_log.json').read_text()))
source=Path(r'C:\Users\USER\Desktop\AgentOps_ER_diagram.drawio')
p=f.OUT/'overall_review/Overall_ER_Approval_Reference_Candidate.drawio'
shutil.copy2(source,p);d=f.Edit(p)
d.set('eer-ext-APPROVAL-row-2-name','checkout_id','Approval requests must reference checkout evidence before an approved CheckoutMandate exists.')
edge=d.cells['eer-relation-cell-19'];old=edge.get('source');edge.set('source','kagMV3HWVPUTDfC1UCpw-2025')
edge.set('style',edge.get('style')+'exitX=0;exitY=0.8;entryX=1;entryY=0.55;')
g=edge.find('mxGeometry');arr=g.find('Array');g.remove(arr);arr=E.SubElement(g,'Array',**{'as':'points'})
for x,y in [(500,1361),(500,2351)]:E.SubElement(arr,'mxPoint',x=str(x),y=str(y))
d.changes.append({'cell':'eer-relation-cell-19','before':'CheckoutMandate -> APPROVAL_REQUEST','after':'CHECKOUT -> APPROVAL_REQUEST','reason':'Align the FK and relationship source with pre-mandate explicit approval.'})
d.add_vertex('fix_approval_fk_note','Proposed approval-reference correction:<br>APPROVAL_REQUEST references CHECKOUT before consent.<br>Approved CheckoutMandate stays optional and requires an approved decision for that same checkout/hash.<br>Physical FK direction and storage design require team ratification.',2450,2450,570,170,'shape=note;fillColor=#f7f9fc;align=left;spacing=12;fontSize=14;')
d.save();f.synchronize()
f.export_one(p,p.with_suffix('.pdf'))
subprocess.run([str(f.POPPLER),'-singlefile','-scale-to','2400','-png',str(p.with_suffix('.pdf')),str(f.QA/'overall_review_Overall_ER_Approval_Reference_Candidate')],check=True,capture_output=True)
print('Exported targeted overall ER candidate; original untouched.')
