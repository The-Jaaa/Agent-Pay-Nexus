"""Use packaged render_docx PNG workflow with a native-Word-exported PDF.

Windows has no bundled LibreOffice; the packaged CLI reports soffice missing.
Word updates fields and exports the PDF separately. No managed skill is edited.
"""
from pathlib import Path
import importlib.util,os,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
SKILL=Path(r'C:\Users\USER\.codex\plugins\cache\openai-primary-runtime\documents\26.1015.12040\skills\documents\render_docx.py')
POPPLER=Path(r'C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin')
os.environ['PATH']=str(POPPLER)+os.pathsep+os.environ['PATH']
spec=importlib.util.spec_from_file_location('packaged_docx_renderer',SKILL)
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
PDF=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'output/AgentPay_Nexus_Interim_Report/AgentPay_Nexus_Interim_Report.pdf'
RENDER=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/'tmp/interim_report/render'
def use_native_pdf(doc_path,user_profile,convert_tmp_dir,stem,verbose=False):
    dest=Path(convert_tmp_dir)/(stem+'.pdf');shutil.copy2(PDF,dest)
    return str(dest),{'backend':'Microsoft Word native PDF export; LibreOffice absent on Windows'}
r.convert_to_pdf=use_native_pdf
sys.argv=[str(SKILL),str(PDF.with_suffix('.docx')),'--output_dir',str(RENDER),'--dpi','110']
r.main()
