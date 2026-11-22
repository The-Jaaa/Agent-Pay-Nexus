import json,subprocess
import correct_individual_contributions_final as f
f.CHANGES.update(json.loads((f.QA/'change_log.json').read_text()))
p=f.OUT/f.FOLDERS[0]/'05_Class.drawio';d=f.Edit(p)
d.set('n30','&lt;&lt;interface&gt;&gt;<br>MerchantCatalogue','Use the UML interface stereotype rather than a bracketed informal name.')
d.set('n31','<i>External Merchant catalogue/checkout contract</i>','Keep responsibility text separate from the interface stereotype.')
d.save();f.synchronize();f.export_one(p,p.with_suffix('.pdf'))
subprocess.run([str(f.POPPLER),'-singlefile','-scale-to','2200','-png',str(p.with_suffix('.pdf')),str(f.QA/(p.parent.name+'_'+p.stem))],check=True,capture_output=True)
f.export_one(f.OUT/f.FOLDERS[0]/'00_All_Five_Diagrams.drawio',f.QA/(f.FOLDERS[0]+'_combined.pdf'),True)
