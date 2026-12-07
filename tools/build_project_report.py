"""Build the Vietnamese Zero Trust project report from its editable source.

Run with the Python runtime returned by load_workspace_dependencies.
"""
from pathlib import Path
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
from project_report_comments import annotate_report

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs/BAO_CAO_ZERO_TRUST.md'
OUTPUT = ROOT / 'Bao_cao_do_an_Zero_Trust.docx'
ASSETS = ROOT / 'docs/assets'


def field(p, instruction):
    item=OxmlElement('w:fldSimple')
    item.set(qn('w:instr'),instruction)
    p._p.append(item)


def architecture():
    ASSETS.mkdir(exist_ok=True)
    im=Image.new('RGB',(1600,840),'white')
    draw=ImageDraw.Draw(im)
    font_path=Path('C:/Windows/Fonts/arial.ttf')
    regular=ImageFont.truetype(str(font_path),29)
    small=ImageFont.truetype(str(font_path),25)
    bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',31)

    def box(rect, lines, title=False):
        draw.rounded_rectangle(rect, radius=12, fill='#F3F5F7', outline='#424B57', width=3)
        x0,y0,x1,y1=rect
        line_h=42
        top=(y0+y1-len(lines)*line_h)/2
        for n,t in enumerate(lines):
            f=bold if title and n==0 else regular
            draw.text(((x0+x1)/2,top+n*line_h),t,font=f,fill='black',anchor='mt')

    def arrow(a,b,dashed=False):
        if dashed:
            x0,y0=a;x1,y1=b
            import math
            length=math.hypot(x1-x0,y1-y0)
            for j in range(0,int(length)-15,20):
                draw.line((x0+(x1-x0)*j/length,y0+(y1-y0)*j/length,x0+(x1-x0)*min(j+12,length)/length,y0+(y1-y0)*min(j+12,length)/length),fill='#333333',width=4)
        else: draw.line([a,b],fill='#333333',width=5)
        import math
        theta=math.atan2(b[1]-a[1],b[0]-a[0])
        draw.polygon([b,(b[0]-19*math.cos(theta-.5),b[1]-19*math.sin(theta-.5)),(b[0]-19*math.cos(theta+.5),b[1]-19*math.sin(theta+.5))],fill='#333333')

    draw.text((800,30),'QUYẾT ĐỊNH VÀ THỰC THI TRUY CẬP',font=bold,fill='black',anchor='mt')
    box((50,145,440,310),['Thông tin ngữ cảnh','Danh tính và thiết bị','Tài nguyên và rủi ro'],True)
    box((600,145,1080,310),['Policy Engine','Đánh giá chính sách'],True)
    arrow((440,225),(600,225))
    box((600,370,1080,505),['Policy Administrator','Điều phối thực thi'],True)
    arrow((840,310),(840,370))
    box((610,610,1070,755),['Policy Enforcement Point','Kiểm soát đường truy cập'],True)
    arrow((840,505),(840,610),True)
    box((50,620,425,745),['Chủ thể','Người dùng hoặc dịch vụ'],True)
    box((1230,620,1550,745),['Tài nguyên','Ứng dụng và dữ liệu'],True)
    arrow((425,680),(610,680))
    arrow((1070,680),(1230,680))
    draw.text((1160,430),'Đường điều khiển',font=small,fill='black')
    draw.text((450,780),'Đường dữ liệu đi qua điểm thực thi truy cập',font=small,fill='black')
    im.save(ASSETS/'zero_trust_architecture.png')


def add_table(doc, rows):
    n=len(rows[0])
    t=doc.add_table(rows=1,cols=n)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    widths = [4.0,6.0,6.3] if n==3 else [16.3/n]*n
    if n==3 and rows[0][0] in ('Mã','Giai đoạn','Nhóm'):
        widths=[2.4,7.4,6.5]
    if n==3 and rows[0][0] == 'Tiêu chí': widths=[3.1,6.6,6.6]
    if n==2: widths=[4.1,12.2]
    for c,w in zip(t.columns,widths):c.width=Cm(w)
    props=t._tbl.tblPr
    borders=OxmlElement('w:tblBorders')
    for side in ('top','bottom','left','right','insideH','insideV'):
        el=OxmlElement('w:'+side)
        for key,value in [('val','single'),('sz','5'),('color','D9D9D9')]:el.set(qn('w:'+key),value)
        borders.append(el)
    props.append(borders)
    margins=OxmlElement('w:tblCellMar')
    for side in ('top','bottom','left','right'):
        el=OxmlElement('w:'+side);el.set(qn('w:w'),'90');el.set(qn('w:type'),'dxa');margins.append(el)
    props.append(margins)
    for ri,values in enumerate(rows):
        row=t.rows[0] if ri==0 else t.add_row()
        rp=row._tr.get_or_add_trPr()
        rp.append(OxmlElement('w:cantSplit'))
        if ri==0:rp.append(OxmlElement('w:tblHeader'))
        for ci,val in enumerate(values):
            cell=row.cells[ci];cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2);p.paragraph_format.line_spacing=1.05
            if ci==0 and rows[0][0] in ('Mã','Giai đoạn'):p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            r=p.add_run(val);r.font.size=Pt(10.5);r.bold=ri==0
            sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E4EBF2' if ri==0 else 'F7F8FA' if ri%2==0 else 'FFFFFF');cell._tc.get_or_add_tcPr().append(sh)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)


def build():
    architecture()
    d=Document()
    sec=d.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.top_margin=Cm(2.2);sec.bottom_margin=Cm(2.0);sec.left_margin=Cm(2.5);sec.right_margin=Cm(2.2)
    sec.header_distance=Cm(.8);sec.footer_distance=Cm(.9)
    sec.different_first_page_header_footer=True
    for name,size in [('Normal',12),('Title',23),('Heading 1',16),('Heading 2',13),('Heading 3',12)]:
        style=d.styles[name];style.font.name='Times New Roman';style.font.size=Pt(size);style.font.color.rgb=RGBColor(0,0,0)
        style._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
        for attr in ('asciiTheme','eastAsiaTheme','hAnsiTheme','cstheme'):
            style._element.get_or_add_rPr().rFonts.attrib.pop(qn('w:'+attr),None)
        for border in style.element.xpath('./w:pPr/w:pBdr'):
            border.getparent().remove(border)
        style.paragraph_format.line_spacing=1.1
        if name.startswith('Heading'):
            style.font.bold=True;style.paragraph_format.keep_with_next=True
            style.paragraph_format.space_before=Pt(10);style.paragraph_format.space_after=Pt(5)
    normal=d.styles['Normal'];normal.paragraph_format.space_after=Pt(5)
    normal.paragraph_format.widow_control=True
    for name in ('List Bullet','List Number','Subtitle'):
        d.styles[name].font.name='Times New Roman';d.styles[name].font.size=Pt(12)
        d.styles[name].font.italic=False;d.styles[name].font.color.rgb=RGBColor(0,0,0)
        for border in d.styles[name].element.xpath('./w:pPr/w:pBdr'):
            border.getparent().remove(border)
    h=sec.header.paragraphs[0];h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    r=h.add_run('ĐỒ ÁN AN TOÀN MẠNG     ZERO TRUST');r.font.size=Pt(8);r.font.color.rgb=RGBColor(0,0,0)
    f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field(f,'PAGE')
    lines=SOURCE.read_text(encoding='utf-8').splitlines()
    first=next(i for i,l in enumerate(lines) if l.startswith('## '))
    for _ in range(4):d.add_paragraph()
    p=d.add_paragraph('BÁO CÁO ĐỒ ÁN',style='Subtitle');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs:r.font.color.rgb=RGBColor(0,0,0);r.font.size=Pt(16);r.bold=True
    p=d.add_paragraph(lines[0][2:],style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(28)
    for line in lines[1:first]:
        if not line or line=='BÁO CÁO ĐỒ ÁN MÔN AN TOÀN MẠNG':continue
        p=d.add_paragraph(line);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(14)
    d.add_page_break()
    p=d.add_paragraph('Mục lục');p.runs[0].bold=True;p.runs[0].font.size=Pt(16)
    field(d.add_paragraph(),'TOC \\o "1-1" \\h \\z \\u')
    d.add_page_break()
    i=first
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c.replace(' ','')) for c in cells):rows.append(cells)
                i+=1
            add_table(d,rows);continue
        if line.startswith('```'):
            content=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):content.append(lines[i]);i+=1
            # This report has one compact topology illustration, not operational command blocks.
            p=d.add_paragraph('\n'.join(content));p.paragraph_format.line_spacing=1.05
            p.paragraph_format.keep_together=True
            for r in p.runs:r.font.name='Consolas';r.font.size=Pt(10)
        elif line.startswith('!['):
            path=line.split('](',1)[1].rstrip(')')
            p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
            run=p.add_run();run.add_picture(str(SOURCE.parent/path),width=Cm(14.5))
            for el in run._r.xpath('.//wp:docPr'):el.set('descr','Chủ thể truy cập tài nguyên qua PEP; PE và PA điều khiển quyết định dựa trên tín hiệu ngữ cảnh')
        elif line.startswith('# '):
            p=d.add_heading(line[2:],level=1);p.paragraph_format.page_break_before=True
        elif line.startswith('## '):
            d.add_heading(line[3:],level=2)
        elif line.startswith('### '):
            d.add_heading(line[4:],level=3)
        elif line.startswith('- '):
            d.add_paragraph(line[2:],style='List Bullet')
        else:
            p=d.add_paragraph(line)
            p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
            if line.startswith('Hình '):
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                for r in p.runs:r.italic=True;r.font.size=Pt(10.5)
            if re.match(r'^\[\d+\]',line):
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:r.font.size=Pt(10)
                p.paragraph_format.line_spacing=1.0
                p.paragraph_format.space_after=Pt(3)
        i+=1
    d.core_properties.title='Nghiên cứu kiến trúc Zero Trust trong bảo mật hệ thống thông tin'
    d.core_properties.subject='Đồ án môn An toàn mạng NT140.R11.ANTT'
    d.core_properties.author='Nhóm đồ án'
    d.core_properties.keywords='Zero Trust, ZTA, ZTNA, OpenZiti'
    # Word updates the table of contents and page fields during final rendering.
    settings=d.settings._element
    update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)
    update_styles=OxmlElement('w:updateStylesOnOpen');update_styles.set(qn('w:val'),'false');settings.append(update_styles)
    source_manifest = ROOT / 'docs/REPORT_SOURCE_COMMENTS.json'
    if source_manifest.exists():
        print('Source comments attached:', annotate_report(d,source_manifest))
    d.save(OUTPUT)
    print(f'Created {OUTPUT.name}; source words={len(SOURCE.read_text(encoding="utf-8").split())}')


if __name__=='__main__':build()
