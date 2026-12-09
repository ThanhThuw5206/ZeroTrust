"""Build the Vietnamese Zero Trust paper from its editable source.

Run with the Python runtime returned by load_workspace_dependencies.
"""
from pathlib import Path
from math import atan2, cos, sin
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
from project_report_comments import add_source_link, annotate_report

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs/BAO_CAO_ZERO_TRUST.md'
OUTPUT = ROOT / 'Bao_cao_do_an_Zero_Trust.docx'
ASSETS = ROOT / 'docs/assets'


def field(p, instruction):
    item=OxmlElement('w:fldSimple')
    item.set(qn('w:instr'),instruction)
    p._p.append(item)


def deployment_figures():
    regular = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 32)
    bold = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 37)
    ink, control = '#152B44', '#257375'
    surface, private = '#EAF2FA', '#E8F4F1'

    enterprise = Image.new('RGB', (1600, 625), 'white')
    lab = Image.new('RGB', (1600, 756), 'white')

    def box(draw, bounds, title, *details, fill=surface):
        x0, y0, x1, y1 = bounds
        draw.rounded_rectangle(bounds, radius=18, fill=fill, outline=ink, width=3)
        center = (x0 + x1) / 2
        top = (y0 + y1 - (len(details) + 1) * 42) / 2
        draw.text((center, top), title, font=bold, fill=ink, anchor='mt')
        for index, detail in enumerate(details, 1):
            draw.text((center, top + index * 42), detail, font=regular, fill=ink, anchor='mt')

    def arrow(draw, start, end, color=ink):
        draw.line((start, end), width=5, fill=color)
        x, y = end
        angle = atan2(y - start[1], x - start[0])
        draw.polygon([end, *[(x - 21*cos(angle + delta), y - 21*sin(angle + delta))
                              for delta in (-.53, .53)]], fill=color)

    def label(draw, position, value, color=ink, is_bold=False):
        draw.text(position, value, font=bold if is_bold else regular, fill=color, anchor='mt')

    draw = ImageDraw.Draw(enterprise)
    box(draw, (30, 18, 430, 156), 'Tín hiệu ngữ cảnh', 'IdP, MFA, MDM/EDR', fill=private)
    box(draw, (555, 18, 1045, 156), 'Quyết định truy cập', 'PE/PA và chính sách tài nguyên', fill=private)
    box(draw, (1170, 18, 1570, 156), 'Log tập trung', 'Quyết định và sự kiện', fill=private)
    arrow(draw, (430, 85), (555, 85), control)
    arrow(draw, (1045, 85), (1170, 85), control)
    draw.rounded_rectangle((557, 308, 1580, 559), radius=24, fill='#F5F8FB', outline='#8094A7', width=3)
    label(draw, (920, 212), 'Điều phối truy cập', control)
    arrow(draw, (705, 156), (705, 382), control)
    label(draw, (1068, 333), 'Ranh giới triển khai', is_bold=True)
    box(draw, (30, 383, 441, 523), 'Thiết bị người dùng', 'Yêu cầu mở cổng nội bộ')
    box(draw, (583, 383, 851, 523), 'PEP', 'Gateway ZTNA')
    box(draw, (900, 383, 1180, 523), 'Connector', 'Chuyển tiếp TLS')
    box(draw, (1229, 383, 1552, 523), 'Cổng nội bộ', 'API và dữ liệu')
    for start, end in [(441, 583), (851, 900), (1180, 1229)]:
        arrow(draw, (start, 454), (end, 454))
    label(draw, (800, 590), 'Đường dữ liệu chỉ đi qua điểm kết nối được phê duyệt')
    enterprise.save(ASSETS / 'zero_trust_enterprise.png')

    draw = ImageDraw.Draw(lab)
    draw.rounded_rectangle((650, 18, 1572, 738), radius=24, fill='#F5F8FB', outline='#8094A7', width=3)
    label(draw, (1125, 40), 'Linux VM', is_bold=True)
    draw.rounded_rectangle((680, 273, 1540, 707), radius=20, fill='white', outline='#8094A7', width=3)
    label(draw, (832, 287), 'Docker bridge')
    box(draw, (29, 85, 404, 218), 'Windows', 'Trình duyệt và watcher')
    box(draw, (29, 345, 404, 608), 'Ziti Desktop Edge', 'Alice hoặc Bob', 'portal.ziti.internal', 'ops.ziti.internal')
    box(draw, (709, 85, 1510, 218), 'Dashboard JIT', '127.0.0.1:8787', fill=private)
    box(draw, (709, 335, 1510, 450), 'Controller và ZAC', 'Danh tính và policy', fill=private)
    box(draw, (709, 502, 1050, 671), 'Edge Router', 'Tunneler có Bind')
    box(draw, (1164, 492, 1510, 681), 'Nginx', 'zt-demo-web:80', 'zt-demo-ops:80', 'Không publish cổng')
    arrow(draw, (404, 151), (709, 151), control)
    label(draw, (526, 107), 'SSH tunnel', control)
    arrow(draw, (1110, 218), (1110, 335), control)
    label(draw, (1305, 237), 'OpenZiti CLI', control)
    arrow(draw, (404, 394), (709, 394), control)
    label(draw, (526, 351), 'TCP 1280', control)
    arrow(draw, (404, 587), (709, 587))
    label(draw, (526, 544), 'TCP 3022')
    arrow(draw, (880, 450), (880, 502), control)
    arrow(draw, (1050, 587), (1164, 587))
    lab.save(ASSETS / 'openziti_lab_deployment.png')


def add_table(doc, rows):
    n=len(rows[0])
    t=doc.add_table(rows=1,cols=n)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    widths = [4.0,6.0,6.3] if n==3 else [16.3/n]*n
    if n==3 and rows[0][0] == 'Giai đoạn':
        widths=[3.2,7.1,6.0]
    if rows[0] == ['Phép thử', 'Kết quả quan sát', 'Ma trận']:
        widths=[3.9,9.9,2.5]
    keep_together = rows[0][0] == 'Lượt đo'
    if n==2: widths=[4.1,12.2]
    for c,w in zip(t.columns,widths):c.width=Cm(w)
    props=t._tbl.tblPr
    borders=OxmlElement('w:tblBorders')
    for side in ('top','bottom','left','right','insideH','insideV'):
        el=OxmlElement('w:'+side)
        for key,value in [('val','single'),('sz','4'),('color','D1D5DB')]:el.set(qn('w:'+key),value)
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
            cell=row.cells[ci];cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
            p=cell.paragraphs[0]
            p.style='Report Table Text'
            if ri == 0 or (keep_together and ri < len(rows) - 1):
                p.paragraph_format.keep_with_next = True
            r=p.add_run(val);r.bold=ri==0
            if ri==0:
                sh=OxmlElement('w:shd')
                sh.set(qn('w:fill'),'E8EBEF')
                cell._tc.get_or_add_tcPr().append(sh)


def configure_styles(d):
    presets = [
        ('Normal', 12), ('Title', 19), ('Heading 1', 16), ('Heading 2', 13),
        ('List Bullet', 12), ('TOC Heading', 15), ('TOC 1', 11), ('Report Front Heading', 15),
        ('Caption', 11), ('Report Table Caption', 11), ('Report Table Text', 10.5),
        ('Report Reference', 11), ('Report Code', 10), ('Report Front Text', 12),
        ('Footer', 11),
    ]
    for name, size in presets:
        style=d.styles[name] if name in d.styles else d.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.font.name='Consolas' if name=='Report Code' else 'Times New Roman'
        style.font.size=Pt(size);style.font.color.rgb=RGBColor(0,0,0)
        style._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
        for attr in ('asciiTheme','eastAsiaTheme','hAnsiTheme','cstheme'):
            style._element.get_or_add_rPr().rFonts.attrib.pop(qn('w:'+attr),None)
        for border in style.element.xpath('./w:pPr/w:pBdr'):
            border.getparent().remove(border)
        fmt=style.paragraph_format
        fmt.line_spacing=1.1
        fmt.first_line_indent=Cm(0)
        fmt.widow_control=True
        fmt.space_before=Pt(0)
        fmt.space_after=Pt(5)

    normal=d.styles['Normal'].paragraph_format
    normal.first_line_indent=Cm(.5)
    normal.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for name in ('Title', 'Heading 1', 'Heading 2', 'TOC Heading', 'Report Front Heading'):
        style=d.styles[name]
        style.font.bold=True
        style.font.italic=False
        style.paragraph_format.keep_with_next=True
        style.paragraph_format.keep_together=True
        style.paragraph_format.space_before=Pt(8)
    d.styles['Title'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
    d.styles['Title'].paragraph_format.space_after=Pt(12)
    toc=d.styles['TOC 1'].paragraph_format
    toc.line_spacing=1.0
    toc.space_after=Pt(3)
    for name in ('Caption', 'Report Table Caption'):
        style=d.styles[name]
        style.font.italic=True
        style.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        style.paragraph_format.keep_together=True
        style.paragraph_format.space_before=Pt(4)
        style.paragraph_format.space_after=Pt(4)
    d.styles['Report Table Caption'].paragraph_format.keep_with_next=True
    table_text=d.styles['Report Table Text'].paragraph_format
    table_text.alignment=WD_ALIGN_PARAGRAPH.LEFT
    table_text.line_spacing=1.0
    table_text.space_before=Pt(1)
    table_text.space_after=Pt(1)
    reference=d.styles['Report Reference'].paragraph_format
    reference.left_indent=Cm(.8)
    reference.first_line_indent=Cm(-.8)
    reference.space_after=Pt(3)
    reference.line_spacing=1.0
    reference.keep_together=True
    code=d.styles['Report Code'].paragraph_format
    code.left_indent=Cm(.5)
    code.keep_together=True
    code.line_spacing=1.0
    d.styles['Report Front Text'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY


def build():
    deployment_figures()
    d=Document()
    sec=d.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.top_margin=Cm(2.2);sec.bottom_margin=Cm(2.0);sec.left_margin=Cm(2.5);sec.right_margin=Cm(2.2)
    sec.header_distance=Cm(.8);sec.footer_distance=Cm(.9)
    configure_styles(d)
    f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field(f,'PAGE')
    lines=SOURCE.read_text(encoding='utf-8-sig').splitlines()
    title=lines[0][2:]
    d.add_paragraph(title,style='Title')
    i=1
    in_toc=False
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line == '<!-- chapter-toc -->':
            d.add_paragraph('Mục lục', style='TOC Heading')
            field(d.add_paragraph(),'TOC \\o "1-1" \\h \\z')
            in_toc=True
            i+=1
            continue
        if line == '<!-- /chapter-toc -->':
            in_toc=False
            i+=1
            continue
        if in_toc or line == '## Mục lục':
            i+=1
            continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c.replace(' ','')) for c in cells):rows.append(cells)
                i+=1
            add_table(d,rows);continue
        if line.startswith('```'):
            i+=1
            content=[]
            while i<len(lines) and not lines[i].startswith('```'):
                content.append(lines[i])
                i+=1
            d.add_paragraph('\n'.join(content), style='Report Code')
        elif line.startswith('!['):
            description, path = line[2:-1].split('](', 1)
            p=d.add_paragraph()
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent=Cm(0)
            p.paragraph_format.keep_with_next=True
            run=p.add_run();run.add_picture(str(SOURCE.parent/path),width=Cm(16.0))
            for el in run._r.xpath('.//wp:docPr'):el.set('descr',description)
        elif line in ('## Tóm tắt', '## Cấu trúc báo cáo'):
            d.add_paragraph(line[3:], style='Report Front Heading')
        elif line.startswith('## '):
            heading=d.add_heading(line[3:],level=1)
            if line.startswith('## Chương 1. '):
                heading.paragraph_format.page_break_before=True
        elif line.startswith('### '):
            d.add_heading(line[4:],level=2)
        elif line.startswith('- '):
            d.add_paragraph(line[2:].replace('**', ''),style='List Bullet')
        else:
            reference = re.fullmatch(r'(\[\d+\] .+?) (https://\S+)', line)
            if reference:
                p=d.add_paragraph(reference[1] + ' ', style='Report Reference')
                add_source_link(p, 'Nguồn trực tuyến', reference[2])
            elif re.match(r'^Bảng (?:[A-Z]\.)?\d+\.', line):
                d.add_paragraph(line, style='Report Table Caption')
            elif re.match(r'^Hình (?:[A-Z]\.)?\d+\.', line):
                d.add_paragraph(line, style='Caption')
            elif line.startswith('**Từ khóa.**'):
                p=d.add_paragraph(style='Report Front Text')
                p.add_run('Từ khóa.').bold=True
                p.add_run(line.removeprefix('**Từ khóa.**'))
            else:
                d.add_paragraph(line.replace('**', ''))
        i+=1
    d.core_properties.title=title
    d.core_properties.subject='Kiến trúc Zero Trust và nghiên cứu tình huống OpenZiti'
    d.core_properties.author='Nhóm nghiên cứu'
    d.core_properties.keywords='Zero Trust, ZTA, ZTNA, OpenZiti'
    # Word updates the page numbers during rendering.
    settings=d.settings._element
    update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)
    update_styles=OxmlElement('w:updateStylesOnOpen');update_styles.set(qn('w:val'),'false');settings.append(update_styles)
    source_manifest = ROOT / 'docs/REPORT_SOURCE_COMMENTS.json'
    if source_manifest.exists():
        print('Source comments attached:', annotate_report(d,source_manifest))
    d.save(OUTPUT)
    print(f'Created {OUTPUT.name}; source words={len(SOURCE.read_text(encoding="utf-8").split())}')


if __name__=='__main__':build()
