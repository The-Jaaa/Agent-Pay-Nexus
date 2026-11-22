import json,subprocess
import correct_individual_contributions_final as f
f.CHANGES.update(json.loads((f.QA/'change_log.json').read_text()))
revised=[]
p=f.OUT/f.FOLDERS[1]/'03_Activity.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
f.activity_decision_before(d,'fix_approved_checkout','fix_terms_valid','Terms unchanged and valid?','Renewed approval required; no approved mandate',1)
d.set('fix_terms_valid_bad','[invalid]','Fit guard between decision and rejection action.')
f.activity_decision_before(d,'n31','fix_returned_cm_valid','Approved mandate valid?','Reject returned evidence; no payment mandate',2)
d.set('fix_returned_cm_valid_bad','[invalid]','Fit guard between decision and rejection action.')
d.set('n31','Wallet signs PaymentMandate; Bank verifies and decides','Creation occurs only on the valid returned-CheckoutMandate branch.')
d.set('n13','Price and stock valid?','Keep decision text inside the UML diamond.')
d.set('n40','Already completed?','Keep transaction/key details in the adjacent idempotent-result action.')
d.save();revised.append(p)

p=f.OUT/f.FOLDERS[2]/'03_Activity.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
d.set('n33','Merchant: revalidate; sign only unchanged approved terms','Make the Merchant signing precondition explicit; invalid returned evidence follows the existing rejection exit.')
d.save();revised.append(p)

p=f.OUT/'overall_review/Overall_ER_Approval_Reference_Candidate.drawio';d=f.Edit(p);d.changes=f.CHANGES[str(p.relative_to(f.OUT))]
g=d.geom('fix_approval_fk_note');g.set('x','800');g.set('y','4600');g.set('width','1600');g.set('height','150')
d.changes.append({'cell':'fix_approval_fk_note','reason':'Place new explanatory note below the legacy ER graph, clear of existing connectors.'})
d.save();revised.append(p)

f.synchronize()
for p in revised:
 f.export_one(p,p.with_suffix('.pdf'))
 subprocess.run([str(f.POPPLER),'-singlefile','-scale-to','2200','-png',str(p.with_suffix('.pdf')),str(f.QA/(p.parent.name+'_'+p.stem))],check=True,capture_output=True)
 print('Verified guarded activity / footer:',p.name,flush=True)
for folder in [f.FOLDERS[1],f.FOLDERS[2]]:f.export_one(f.OUT/folder/'00_All_Five_Diagrams.drawio',f.QA/(folder+'_combined.pdf'),True)
