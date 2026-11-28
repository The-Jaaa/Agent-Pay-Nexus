from pathlib import Path
import hashlib, json, zipfile
from lxml import etree
from pypdf import PdfReader
from docx import Document

DOCX = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.docx")
PDF = Path(r"C:\Users\USER\Downloads\AgentPay_Nexus_Interim_Report_Diagrams_Cleaned.pdf")

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
    return h.hexdigest()

print('DOCX_SHA',sha(DOCX))
print('PDF_SHA',sha(PDF))

reader=PdfReader(str(PDF))
print('PDF_PAGES',len(reader.pages))
for i,p in enumerate(reader.pages,1):
    text=(p.extract_text() or '').splitlines()
    head=' | '.join(x.strip() for x in text[:3] if x.strip())
    tail=' | '.join(x.strip() for x in text[-4:] if x.strip())
    print(f'P{i:02d} HEAD={head[:180]} TAIL={tail[-180:]}')

doc=Document(DOCX)
print('DOCX_SECTIONS',len(doc.sections))
for i,s in enumerate(doc.sections,1):
    print('SECTION',i,
          'start',s.start_type,
          'w_h_twips',s.page_width.twips,s.page_height.twips,
          'margins',s.top_margin.twips,s.right_margin.twips,s.bottom_margin.twips,s.left_margin.twips,
          'footer_dist',s.footer_distance.twips,
          'footer_linked',s.footer.is_linked_to_previous,
          'first_footer_linked',s.first_page_footer.is_linked_to_previous,
          'even_footer_linked',s.even_page_footer.is_linked_to_previous,
          'different_first',s.different_first_page_header_footer)
    print(' footer=',repr(' | '.join(p.text for p in s.footer.paragraphs)))
    print(' first_footer=',repr(' | '.join(p.text for p in s.first_page_footer.paragraphs)))
    print(' even_footer=',repr(' | '.join(p.text for p in s.even_page_footer.paragraphs)))

with zipfile.ZipFile(DOCX) as z:
    root=etree.fromstring(z.read('word/document.xml'))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
    sects=root.xpath('//w:sectPr',namespaces=ns)
    for i,sp in enumerate(sects,1):
        pg=sp.find('{%s}pgNumType'%ns['w'])
        refs=[(x.get('{%s}type'%ns['w']),x.get('{%s}id'%ns['r'])) for x in sp.findall('{%s}footerReference'%ns['w'])]
        print('SECTPR',i,'pgNumType',dict(pg.attrib) if pg is not None else None,'footerRefs',refs)
    print('FOOTERS',[n for n in z.namelist() if n.startswith('word/footer') and n.endswith('.xml')])
    settings=etree.fromstring(z.read('word/settings.xml'))
    print('EVEN_ODD_HEADERS',settings.find('{%s}evenAndOddHeaders'%ns['w']) is not None)
