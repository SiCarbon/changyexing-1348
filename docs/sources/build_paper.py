# -*- coding: utf-8 -*-
"""构建《历史视觉小说与高中历史多元化教学》DOCX。

排版依据：GB/T 7713.2—2022、GB/T 7714—2025 与 word skill 的学术论文规范。
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import paper_content as C

sys.stdout.reconfigure(encoding='utf-8')

SONG = '宋体'
HEI = '黑体'
KAI = '楷体'
FANG = '仿宋'
EN = 'Times New Roman'
BLACK = RGBColor(0, 0, 0)

MARK = re.compile(r'⟦([A-Za-z0-9_:]+)⟧')


def set_run(run, cn=SONG, size=10.5, bold=False, italic=False, color=BLACK):
    run.font.name = EN
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), EN)
    rFonts.set(qn('w:hAnsi'), EN)
    rFonts.set(qn('w:eastAsia'), cn)


def style_font(style, cn, size, bold=False, color=BLACK):
    style.font.name = EN
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = color
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), EN)
    rFonts.set(qn('w:hAnsi'), EN)
    rFonts.set(qn('w:eastAsia'), cn)


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    set_run(run, SONG, 9)
    f1 = OxmlElement('w:fldChar')
    f1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = ' PAGE '
    f2 = OxmlElement('w:fldChar')
    f2.set(qn('w:fldCharType'), 'end')
    run._r.append(f1)
    run._r.append(it)
    run._r.append(f2)


def set_cell_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn('w:tcBorders'))
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge, sz in (('top', top), ('bottom', bottom)):
        if sz is None:
            continue
        el = borders.find(qn('w:' + edge))
        if el is None:
            el = OxmlElement('w:' + edge)
            borders.append(el)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')


def three_line_table(doc, header, rows, widths):
    table = doc.add_table(rows=1, cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'bottom'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '8')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        borders.append(el)
    for edge in ('left', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'none')
        el.set(qn('w:sz'), '0')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), 'auto')
        borders.append(el)
    tblPr.append(borders)

    def fill(cells, values, bold=False, header_row=False):
        for i, v in enumerate(values):
            cell = cells[i]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.width = Cm(widths[i])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (header_row or i == 0) else WD_ALIGN_PARAGRAPH.LEFT
            pf = p.paragraph_format
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            pf.line_spacing = 1.0
            pf.first_line_indent = Pt(0)
            pf.left_indent = Pt(0)
            r = p.add_run(v)
            set_run(r, SONG, 9, bold=bold)

    hdr = table.rows[0]
    fill(hdr.cells, header, bold=True, header_row=True)
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))
    trPr.append(OxmlElement('w:cantSplit'))
    for cell in hdr.cells:
        set_cell_borders(cell, bottom=4)

    for row_values in rows:
        row = table.add_row()
        fill(row.cells, row_values)
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))

    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    return table


def caption(doc, text, space_before=6, space_after=3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run(r, HEI, 9)
    return p


def body_para(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(21)
    r = p.add_run(text)
    set_run(r, SONG, 10.5)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph(style='Heading %d' % level)
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent = Pt(0)
    if level == 1:
        pf.space_before = Pt(12)
        pf.space_after = Pt(6)
    else:
        pf.space_before = Pt(6)
        pf.space_after = Pt(3)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run(r, HEI, 12 if level == 1 else 10.5, bold=True)
    return p


def build():
    doc = Document()

    # 页面：A4，四边 2.5cm
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    add_page_number(sec)

    # Normal
    normal = doc.styles['Normal']
    style_font(normal, SONG, 10.5)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.first_line_indent = Pt(21)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 标题样式
    for name, size in (('Heading 1', 12), ('Heading 2', 10.5), ('Heading 3', 10.5)):
        st = doc.styles[name]
        style_font(st, HEI, size, bold=True)
        st.paragraph_format.line_spacing = 1.5

    # 题名
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(0)
    r = p.add_run(C.TITLE)
    set_run(r, HEI, 18, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(18)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(0)
    r = p.add_run(C.SUBTITLE)
    set_run(r, HEI, 12, bold=True)

    # 作者（待补）
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    pf.first_line_indent = Pt(0)
    r = p.add_run(C.AUTHOR_LINE)
    set_run(r, KAI, 12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(14)
    pf.line_spacing = 1.0
    pf.first_line_indent = Pt(0)
    r = p.add_run(C.AFFIL_LINE)
    set_run(r, SONG, 9)

    # 摘要
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run('摘　要：')
    set_run(r, HEI, 9)
    r = p.add_run(C.ABSTRACT)
    set_run(r, FANG, 9)

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run('关键词：')
    set_run(r, HEI, 9)
    r = p.add_run(C.KEYWORDS)
    set_run(r, FANG, 9)

    # 英文题名与摘要
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(0)
    r = p.add_run(C.EN_TITLE)
    set_run(r, HEI, 14, bold=True)

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run('Abstract: ')
    set_run(r, HEI, 9)
    r = p.add_run(C.EN_ABSTRACT)
    set_run(r, SONG, 9)

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(14)
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run('Keywords: ')
    set_run(r, HEI, 9)
    r = p.add_run(C.EN_KEYWORDS)
    set_run(r, SONG, 9)

    # 正文
    marks = []  # (paragraph_index, anchor, kind, key)
    para_texts = []

    # 预扫描：确定文献首次出现顺序
    pre = []
    for kind, text in C.BODY:
        if kind == 'p':
            _, items = strip_marks(text)
            for pos, key in items:
                pre.append(key)
    order = []
    for k in pre:
        if not k.startswith('FN:') and k not in order:
            order.append(k)
    missing = [k for k in C.REFS if k not in order]
    if missing:
        print('WARN 未被正文引用的文献:', missing)
    unused = [k for k in order if k not in C.REFS]
    if unused:
        print('ERROR 引用了未定义的文献:', unused)

    for kind, text in C.BODY:
        if kind == 'h1':
            heading(doc, text, 1)
            para_texts.append(None)
        elif kind == 'h2':
            heading(doc, text, 2)
            para_texts.append(None)
        elif kind == 'p':
            clean, items = strip_marks(text)
            idx = len(para_texts)
            body_para(doc, clean)
            para_texts.append(clean)
            for pos, key in items:
                anchor = make_anchor(clean, pos)
                marks.append((idx, anchor, 'cite' if not key.startswith('FN:') else 'note', key))
        elif kind == 'table1':
            caption(doc, C.TABLE1_CAPTION)
            three_line_table(doc, C.TABLE1_HEADER, C.TABLE1_ROWS, [3.0, 4.2, 2.4, 3.6, 2.8])
            spacer(doc)
            para_texts.append(None)
        elif kind == 'table2':
            caption(doc, C.TABLE2_CAPTION)
            three_line_table(doc, C.TABLE2_HEADER, C.TABLE2_ROWS, [6.6, 2.4, 7.0])
            spacer(doc)
            para_texts.append(None)
        elif kind == 'table3':
            caption(doc, C.TABLE3_CAPTION)
            three_line_table(doc, C.TABLE3_HEADER, C.TABLE3_ROWS, [2.8, 6.4, 6.8])
            spacer(doc)
            para_texts.append(None)
        elif kind == 'figure1':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.space_before = Pt(6)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.0
            pf.first_line_indent = Pt(0)
            pf.keep_with_next = True
            run = p.add_run()
            run.add_picture(C.FIGURE1_PATH, width=Cm(15.0))
            caption(doc, C.FIGURE1_CAPTION, space_before=2, space_after=8)
            para_texts.append(None)

    # 参考文献
    heading(doc, '参考文献', 1)
    for key in order:
        text = C.REFS[key]
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(3)
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(18)
        pf.first_line_indent = Pt(-18)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(text)
        set_run(r, SONG, 9)

    out = str(Path(__file__).with_name('《历史视觉小说与高中历史多元化教学》.docx'))
    doc.save(out)

    # 生成引用与脚注 spec
    ops = []

    entries = []
    for i, key in enumerate(order, start=1):
        entries.append({'text': C.REFS[key], 'bookmark': 'Ref_%d' % i})

    ref_index = {k: i + 1 for i, k in enumerate(order)}

    # occurrence 计算：按文档顺序累计同名锚点
    seen = {}
    for idx, anchor, mkind, key in marks:
        seen[anchor] = seen.get(anchor, 0) + 1
        occ = seen[anchor]

        if mkind == 'cite':
            num = ref_index[key]
            ops.append({
                'op': 'cite',
                'bookmark': 'Ref_%d' % num,
                'anchor': {'text': anchor, 'occurrence': occ},
                'superscript': True,
            })

    ops.insert(0, {'op': 'number', 'entries': entries})

    note_ops = []
    for idx, anchor, mkind, key in marks:
        if mkind == 'note':
            fkey = key[3:]
            note_ops.append({
                'op': 'add',
                'kind': 'footnote',
                'anchor': {'text': anchor, 'position': 'after'},
                'paragraphs': C.FOOTNOTES[fkey],
            })

    spec = {'version': 1, 'operations': note_ops + ops}
    spec_path = str(Path(__file__).with_name('spec.json'))
    with open(spec_path, 'w', encoding='utf-8') as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)

    print(out)
    print('cites:', len(order), 'notes:', len(note_ops), 'paras:', len([x for x in para_texts if x]))
    return out, spec_path


def strip_marks(text):
    items = []
    clean_parts = []
    last = 0
    offset = 0
    for m in MARK.finditer(text):
        seg = text[last:m.start()]
        clean_parts.append(seg)
        offset += len(seg)
        items.append((offset, m.group(1)))
        last = m.end()
    clean_parts.append(text[last:])
    return ''.join(clean_parts), items


def make_anchor(clean, pos, length=20):
    start = max(0, pos - length)
    anchor = clean[start:pos].strip()
    if not anchor:
        anchor = clean[:pos]
    return anchor


def spacer(doc):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    pf.first_line_indent = Pt(0)
    r = p.add_run('')
    set_run(r, SONG, 1)


if __name__ == '__main__':
    out, spec = build()
    print('OK')
