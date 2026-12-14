"""Translate the typeset article to native Word text, tables and Office Math.

Use Pandoc's LaTeX reader for inline formatting and equations. Numbers and
citation labels come from the very same pdfLaTeX build as the print copy.
"""
from datetime import datetime, timezone
import re
import subprocess

from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align


def source(work, base):
    read = lambda suffix: (work/(base+suffix)).read_text(encoding='utf8')
    data = read('.tex').split(r'\begin{document}',1)[1]
    aux = read('.aux')
    refs = dict(re.findall(r'\\newlabel\{(.*?)\}\{\{(.*?)\}',aux))
    entries = re.findall(r'\\bibcite\{(.+?)\}\{\{\d+\}\{(\d+)\}\{\{(.+?)\}\}\{',aux)
    names = {key:(author,year) for key,year,author in entries}
    bib = re.split(r'\\bibitem\[.*?\]\{[^}]+\}',read('.bbl').split(r'\end{thebibliography}')[0])
    assert len(bib)-1 == len(names)
    bibliography = '\n\n'.join('BIBITEM '+r.strip().replace(r'\newblock',' ') for r in bib[1:])
    def cite(m):
        author, year = names[m[2]]
        return (author+' ('+year+')') if m[1]=='t' else '('+author+', '+year+')'

    def exhibit(m):
        kind, block = m[1], m[2]
        cap, label = re.search(r'\\caption\{(.*?)\}\\label\{(.*?)\}',block).groups()
        note = re.search(r'\\notes\{(.*)\}',block)[1]
        heading = 'CAPTION '+kind.title()+' '+refs[label]+'. '+cap
        if kind == 'figure':
            name = re.search(r'figures/([-\w]+)\.pdf',block)[1]
            content = 'PICTURE '+name+'\n\n'+heading
        else:
            name = re.search(r'\\input\{(.*?)\}',block)[1]
            table = (work/name).read_text(encoding='utf8').split(r'\toprule',1)[1].split(r'\bottomrule')[0]
            n = table.splitlines()[1].count('&')
            table = table.replace(r'\midrule','')
            table = re.sub(r'\$([+\-0-9.,\\\[\] ]+)\$',lambda a:a[1].replace('-', '−').replace(r'\,',' '),table)
            content = heading+'\n\n'+r'\begin{tabular}{l'+'r'*n+'}\n'+table+r'\end{tabular}'
        return '\n\n'+content+'\n\n'+r'NOTETEXT \textit{Notes.} '+note+'\n\n'

    def equation(m):
        label, code = m[1],m[2].strip()
        return '\n\n'+r'\['+code+r'\qquad ('+refs[label]+r')\]'+'\n\n'

    lead = data.split(r'\end{center}')[0]
    title, subtitle, byline = re.findall(r'(?:\\bfseries |\\large )(.+?)\\par\}',lead)
    date = re.search(r'Working paper.*',lead)[0]
    abstract = data.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0].strip()
    tags = data.split(r'\begin{quote}')[1].split(r'\end{quote}')[0].strip()
    front = [title,subtitle,byline,date,'Abstract',abstract] + tags.split(r'\\[2pt]')
    data = data.split(r'\end{quote}')[1].split(r'\end{document}')[0]
    start, end = data.index(r'\phantomsection'), data.index(r'\appendix')
    data = data[:start]+r'\section*{References}'+'\n\n'+bibliography+'\n\n'+data[end+len(r'\appendix'):]
    data = data.replace(r'\clearpage','')
    data = re.sub(r'\\begin\{(figure|table)\}.*?\](.*?)\\end\{\1\}',exhibit,data,flags=re.S)
    data = re.sub(r'\\begin\{equation\}\\label\{(.+?)\}(.*?)\\end\{equation\}',equation,data,flags=re.S)
    data = re.sub(r'\\cite([tp])\{([^}]+)\}',cite,data)
    data = re.sub(r'\\eqref\{([^}]+)\}',lambda m:'('+refs[m[1]]+')',data)
    data = re.sub(r'\\ref\{([^}]+)\}',lambda m:refs[m[1]],data)
    data = re.sub(r'\\section\{(.+?)\}\\label\{(.+?)\}',
                  lambda m:r'\section{'+refs[m[2]]+r'\quad '+m[1]+'}',data)
    # Subsections have no labels in the manuscript. Match the parent's prefix.
    parent, sub = '', 0
    def heading(m):
        nonlocal parent,sub
        if m[1]=='section':
            parent,sub = m[2].split('\\')[0],0
            return m[0].replace(r'\quad ','~~')
        sub += 1
        return r'\subsection{'+parent+'.'+str(sub)+'~~'+m[2]+'}'
    data = re.sub(r'\\(section|subsection)\{([^}]+)\}',heading,data)
    front = [x.replace(r'\qquad\qquad ','~~~~~~~~').replace(r'\qquad ','~~~~').replace(r'\quad ','~~')
             for x in front]
    return '\n\n'.join(front)+'\n\n'+data, title, byline.replace(r'\qquad\qquad ', ' and ')


def element(name, **attrs):
    node = OxmlElement('w:'+name)
    for k,v in attrs.items():
        node.set(qn('w:'+k),str(v))
    return node


def style(doc, name, size, before=0, after=0, bold=False, align=None, leading=1.05):
    s = doc.styles[name] if name in doc.styles else doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    s.font.name = 'Times New Roman'
    s.font.size,s.font.bold,s.font.italic = Pt(size),bold,False
    s.font.color.rgb = RGBColor.from_string('111111')
    for key in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):
        s.element.rPr.rFonts.attrib.pop(qn('w:'+key),None)
    p = s.paragraph_format
    p.space_before,p.space_after,p.line_spacing = Pt(before),Pt(after),leading
    p.alignment = align
    p.first_line_indent = Pt(0)
    p.widow_control = True
    for b in s.element.xpath('./w:pPr/w:pBdr'):
        b.getparent().remove(b)
    return s


def format_table(t, fractions, width):
    assert len(fractions)==len(t.columns) and abs(sum(fractions)-1)<.001
    t.style = None
    t.autofit = False
    pr = t._tbl.tblPr
    lines = element('tblBorders')
    for edge in ['top','bottom']:
        lines.append(element(edge,val='single',sz='7',color='252525'))
    pr.append(lines)
    margins = element('tblCellMar')
    for side,w in [('top',33),('bottom',33),('left',38),('right',38)]:
        margins.append(element(side,w=w,type='dxa'))
    pr.append(margins)
    for col,w in zip(t.columns,fractions):
        col.width = round(width*w)
    for i,row in enumerate(t.rows):
        row._tr.get_or_add_trPr().append(element('cantSplit'))
        if not i:
            row._tr.get_or_add_trPr().append(element('tblHeader'))
        for j,c in enumerate(row.cells):
            c.width = round(width*fractions[j])
            if not i:
                border = element('tcBorders')
                border.append(element('bottom',val='single',sz='5',color='555555'))
                c._tc.get_or_add_tcPr().append(border)
            for p in c.paragraphs:
                p.style = 'Table text'
                p.paragraph_format.keep_with_next = True
                p.alignment = Align.RIGHT if j else Align.LEFT
                for run in p.runs:
                    run.bold = i==0


def export(work, base):
    text,title,author = source(work,base)
    path = work/(base+'.docx')
    subprocess.run(['pandoc','-f','latex','-t','docx','-o',path.name],
                   input=text.encode('utf8'),cwd=work,check=True)
    doc = Document(path)
    meta=doc.core_properties
    meta.title,meta.author,meta.comments=title,author,''
    meta.created=meta.modified=datetime(2026,12,14,tzinfo=timezone.utc)
    sec=doc.sections[0]
    sec.page_width,sec.page_height=Mm(210),Mm(297)
    sec.left_margin=sec.right_margin=Mm(27)
    sec.top_margin=sec.bottom_margin=Mm(24)
    sec.header_distance=sec.footer_distance=Mm(12)
    sec.different_first_page_header_footer=True
    width=sec.page_width-sec.left_margin-sec.right_margin
    style(doc,'Normal',11.5,after=4,align=Align.JUSTIFY,leading=1.11)
    style(doc,'Title',19,6,6,True,Align.CENTER)
    style(doc,'Subtitle',13,0,12,False,Align.CENTER)
    style(doc,'Byline',13,0,6,False,Align.CENTER)
    style(doc,'Date',11.5,0,12,False,Align.CENTER)
    style(doc,'Abstract label',11.5,0,4,True,Align.CENTER)
    summary=style(doc,'Summary text',10.7,0,8,False,Align.JUSTIFY,1.08)
    summary.paragraph_format.left_indent=summary.paragraph_format.right_indent=Mm(7)
    style(doc,'Keywords',10.5,0,2)
    style(doc,'Heading 1',15,11,6,True,Align.LEFT)
    style(doc,'Heading 2',12.5,8,5,True,Align.LEFT)
    style(doc,'Table text',10,0,0,False,None,1)
    style(doc,'Caption',10.5,6,4,True,Align.CENTER)
    style(doc,'Notes',9.6,4,7,False,Align.JUSTIFY)
    style(doc,'Running',10,0,0,False,Align.CENTER)
    style(doc,'Chart',10,4,0,False,Align.CENTER,1)
    style(doc,'Formula',11.5,4,6,False,Align.CENTER)
    bib=style(doc,'References',10.2,0,5,False,Align.LEFT)
    bib.paragraph_format.left_indent=Mm(5)
    bib.paragraph_format.first_line_indent=Mm(-5)
    header=sec.header.paragraphs[0]
    header.style='Running'
    header.alignment=Align.LEFT
    header.add_run('Geopolitical News in Croatia').italic=True
    header.add_run()._r.append(element('ptab',alignment='right',relativeTo='margin',leader='none'))
    header.add_run('Šikić and Kunić')
    for footer in (sec.footer,sec.first_page_footer):
        p=footer.paragraphs[0]
        p.style='Running'
        p._p.append(element('fldSimple',instr='PAGE'))
    head=['Title','Subtitle','Byline','Date','Abstract label','Summary text','Keywords','Keywords']
    paras=doc.paragraphs
    for i,p in enumerate(paras):
        pf=p.paragraph_format
        if i<len(head):
            p.style=head[i]
            pf.keep_with_next=i<7
            continue
        if p.style.name.startswith('Heading'):
            pf.keep_with_next=True
            if p.text.startswith(('Data and code availability','A\xa0','B\xa0')):
                pf.page_break_before=True
            continue
        if p.text.startswith('PICTURE '):
            name=p.text.split()[1]
            p.clear()
            p.style='Chart'
            p.add_run().add_picture(str(work/(name+'.png')),width=width)
            pf.keep_with_next=True
            continue
        for marker,typ in [('BIBITEM','References'),('CAPTION','Caption'),('NOTETEXT','Notes')]:
            if p.text.startswith(marker+' '):
                p.runs[0].text=p.runs[0].text[len(marker)+1:]
                for run in p.runs:
                    if run.text:
                        run.text = run.text.lstrip()
                        break
                p.style=typ
                pf.keep_together=True
                pf.keep_with_next=typ=='Caption'
                break
        else:
            p.style='Formula' if p._p.xpath('.//m:oMathPara') else 'Normal'
            if p.style.name == 'Formula':
                paras[i-1].paragraph_format.keep_with_next = True
            elif paras[i-1].style.name == 'Formula':
                pf.keep_together=True
    wide=[.30,.105,.23,.105,.26]
    widths=[[.249,.14,.164,.108,.166,.173],[.456,.134,.14,.134,.136],
            [.15,.15,.16,.185,.20,.155],[.374,.066,.112,.112,.112,.112,.112],
            wide,[.269,.189,.06,.10,.146,.14,.096],
            [.33,.11,.095,.125,.11,.115,.115],[.307,.072,.15,.139,.223,.109],wide]
    assert len(doc.tables)==len(widths) and len(doc.inline_shapes)==4
    for t,frac in zip(doc.tables,widths):
        format_table(t,frac,width)
    doc.save(path)
