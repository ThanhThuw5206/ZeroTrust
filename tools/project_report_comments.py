"""Attach source notes as native, hyperlinked Word comments.

The checked-in manifest keeps the review reproducible when rebuilding the report.
"""
from pathlib import Path
import json
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Pt


def add_source_link(paragraph, label, url):
    if not url.startswith('https://'):
        raise ValueError(f'Expected HTTPS source: {url}')
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True))
    link.set(qn('w:history'), '1')
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color'); color.set(qn('w:val'), '0563C1'); props.append(color)
    underline = OxmlElement('w:u'); underline.set(qn('w:val'), 'single'); props.append(underline)
    size = OxmlElement('w:sz'); size.set(qn('w:val'), '20'); props.append(size)
    run.append(props)
    text = OxmlElement('w:t'); text.text = label; run.append(text)
    link.append(run)
    paragraph._p.append(link)


def annotate_report(document, manifest_path: Path):
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if len(document.comments):
        raise ValueError('Expected a newly built report; refusing to duplicate existing comments')
    blocks = list(document.iter_inner_content())
    for record in manifest['comments']:
        key = record.get('anchor', record['section'])
        matches = [i for i,b in enumerate(blocks) if isinstance(b,Paragraph) and b.text == key]
        if len(matches) != 1:
            raise ValueError(f'Expected one source anchor for {key!r}; found {len(matches)}')
        index = matches[0]
        if 'anchor' in record:
            target = blocks[index]
        else:
            target = None
            for block in blocks[index+1:]:
                if isinstance(block,Paragraph):
                    if block.style.name.startswith('Heading'):
                        break
                    if block.text.strip():
                        target = block
                        break
                elif isinstance(block,Table):
                    target = block.cell(0,0).paragraphs[0]
                    break
            if target is None:
                raise ValueError(f'No body content after section {key!r}')
        runs = [run for run in target.runs if run.text]
        if not runs:
            raise ValueError(f'No text runs at source anchor {key!r}')
        comment = document.add_comment(runs, text='', author=manifest['author'], initials='NG')
        first = comment.paragraphs[0]
        first.add_run('Nguồn đối chiếu cho ' + record['section']).bold = True
        comment.add_paragraph('Vị trí tham khảo: ' + record['locator'] + '.')
        for source_id in record['sources']:
            source = manifest['sources'][source_id]
            p = comment.add_paragraph()
            p.add_run('[' + source_id + '] ')
            add_source_link(p,source['title'],source['url'])
        if record['note']:
            comment.add_paragraph(record['note'])
        review_date = record.get('review_date', manifest['review_date'])
        comment.add_paragraph('Ngày đối chiếu nguồn ' + review_date + '.')
        for p in comment.paragraphs:
            p.paragraph_format.space_after = Pt(3)
            for run in p.runs:
                run.font.size = Pt(10)
    return len(manifest['comments'])
