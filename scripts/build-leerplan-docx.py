"""Maakt het Word-sjabloon van het ontwikkelplan (NL en EN) uit content/leerplan.js.

Draai na een wijziging van `bureau` in die inhoud: python scripts/build-leerplan-docx.py
Nodig: python-docx en node.
"""
import datetime
import json
import pathlib
import subprocess

from docx import Document
from docx.shared import Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parent.parent
b = json.loads(subprocess.run(['node', '-e', "console.log(JSON.stringify(require('./content/leerplan.js').bureau))"], cwd=ROOT, capture_output=True, check=True, encoding='utf-8').stdout)
T = {
    'title': ['Opleidings- en ontwikkelplan', 'Training and development plan'],
    'meta': [['Bureau', 'Opgesteld door', 'Datum', 'Volgende herziening'], ['Firm', 'Prepared by', 'Date', 'Next revision']],
    'how': ['Beantwoord de vragen en haal ze daarna weg. Sjabloon van de OpenAEC Academy, vrij te gebruiken.', 'Answer the questions and then remove them. Template by the OpenAEC Academy, free to use.'],
    'gap': ['Bijlage A: wat is nodig en wat is er', 'Appendix A: what is needed and what is there'],
    'gapcols': [['Functie', 'Onderwerp', 'Niveau nodig', 'Niveau nu', 'Actie', 'Klaar op'], ['Role', 'Subject', 'Level needed', 'Level now', 'Action', 'Ready on']],
    'own': ['Bijlage B: module over ons bureau', 'Appendix B: module about our firm'],
    'eval': ['Bijlage C: evaluatievragen', 'Appendix C: evaluation questions'],
}


def table(doc, head, rows):
    t = doc.add_table(rows=1 + rows, cols=len(head))
    t.style = 'Table Grid'
    for c, h in zip(t.rows[0].cells, head):
        c.paragraphs[0].add_run(h).bold = True


def questions(doc, items, i):
    for q in items:
        p = doc.add_paragraph()
        r = p.add_run(q[i])
        r.italic = True
        r.font.color.rgb = RGBColor(0x57, 0x53, 0x4E)
        doc.add_paragraph()


for i, name in enumerate(['sjabloon-ontwikkelplan.docx', 'template-development-plan.docx']):
    doc = Document()
    doc.styles['Normal'].font.name = 'Calibri'
    doc.styles['Normal'].font.size = Pt(11)
    for s in ('Title', 'Heading 1', 'Heading 2'):
        doc.styles[s].font.color.rgb = RGBColor(0x36, 0x36, 0x3E)
    doc.core_properties.author = 'OpenAEC Foundation'
    doc.core_properties.title = T['title'][i]
    doc.core_properties.created = doc.core_properties.modified = datetime.datetime(2026, 12, 22)
    doc.add_heading(T['title'][i], 0)
    doc.add_paragraph(T['how'][i])
    t = doc.add_table(rows=4, cols=2)
    t.style = 'Table Grid'
    for row, label in zip(t.rows, T['meta'][i]):
        row.cells[0].text = label
    for n, (title, qs) in enumerate(b['hoofdstukken'], 1):
        doc.add_heading(f'{n}. {title[i]}', 1)
        questions(doc, qs, i)
    doc.add_page_break()
    doc.add_heading(T['gap'][i], 1)
    table(doc, T['gapcols'][i], 12)
    for key, part in (('own', 'eigen'), ('eval', 'evaluatie')):
        doc.add_heading(T[key][i], 1)
        for title, qs in b[part]:
            doc.add_heading(title[i], 2)
            questions(doc, qs, i)
    doc.save(ROOT / 'academy' / 'leerplan' / name)
    print(name)
