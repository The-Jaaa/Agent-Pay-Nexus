from pathlib import Path
import hashlib, zipfile

root=Path(r"C:\Users\USER\Documents\ChatGPT\proj\output")
base=root/"AgentPay_Nexus_Interim_Report_Submission_Ready"/"AgentPay_Nexus_Interim_Report_Submission_Ready.docx"
final=root/"AgentPay_Nexus_AP2_Corrected_Final"/"report"/"AgentPay_Nexus_Interim_Report_AP2_Corrected.docx"
def media(path):
    with zipfile.ZipFile(path) as z:
        return {n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')}
a=media(base); b=media(final)
print('baseline',len(a),'final',len(b))
print('missing',sorted(set(a)-set(b)))
print('added',sorted(set(b)-set(a)))
changed=[n for n in sorted(set(a)&set(b)) if a[n]!=b[n]]
print('changed_count',len(changed))
for n in changed: print(n)
