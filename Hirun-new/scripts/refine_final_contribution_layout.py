import json,subprocess
import correct_individual_contributions_final as f
f.CHANGES.update(json.loads((f.QA/'change_log.json').read_text()))
revised=[]

p=f.OUT/f.FOLDERS[1]/'04_Sequence.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
cut=float(d.geom('fix_cm_frame').get('y'));d.gap(cut,25)
d.changes.append({'cell':'fix_cm_frame','reason':'Add visible clearance between verification self-call return and nested fragment border.'});d.save();revised.append(p)

p=f.OUT/f.FOLDERS[2]/'04_Sequence.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
# Original third combined fragment rectangle, immediately before PaymentMandate creation.
frame=next(c for c in d.root if c.get('vertex')=='1' and c.get('value')=='' and abs(float(c.find('mxGeometry').get('x','0'))-70)<.1 and float(c.find('mxGeometry').get('width','0'))>1500)
cut=float(frame.find('mxGeometry').get('y'));d.gap(cut,30)
d.changes.append({'cell':frame.get('id'),'reason':'Separate verification return arrow from the approved-mandate fragment border.'});d.save();revised.append(p)

p=f.OUT/f.FOLDERS[2]/'03_Activity.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
d.set('n24','Approve unchanged terms?','Shorten text to fit the decision diamond without overflow.')
d.set('fix_verify_approved','Approved mandate valid?','Fit the decision diamond; its incoming action identifies CheckoutMandate.')
d.set('fix_verify_approved_bad','[invalid]','Keep the guard inside the free connector gap; changed terms are an invalid binding.')
d.save();revised.append(p)

p=f.OUT/f.FOLDERS[1]/'03_Activity.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
d.set('n33','Bound success result valid?','Fit the decision diamond while retaining binding and successful-result conditions.')
d.save();revised.append(p)

p=f.OUT/'overall_review/Overall_Class_Approval_Corrected.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
d.set('mandate_header','<i>Mandate</i>','Use UML italic abstract-class notation instead of the malformed <> label.')
d.save();revised.append(p)

f.synchronize()
for p in revised:
 f.export_one(p,p.with_suffix('.pdf'))
 prefix=f.QA/(p.parent.name+'_'+p.stem)
 subprocess.run([str(f.POPPLER),'-singlefile','-scale-to','2200','-png',str(p.with_suffix('.pdf')),str(prefix)],check=True,capture_output=True)
 print('Layout verified export:',str(p.relative_to(f.OUT)),flush=True)
for folder in [f.FOLDERS[1],f.FOLDERS[2]]:
 f.export_one(f.OUT/folder/'00_All_Five_Diagrams.drawio',f.QA/(folder+'_combined.pdf'),True)
