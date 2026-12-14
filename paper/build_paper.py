from docx import Document
from docx.shared import Pt,Inches,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT, CONTENT_TYPE as CT
from docx.enum.style import WD_STYLE_TYPE
from lxml import etree as ET
import re
from pathlib import Path
o=Path(__file__).resolve().parent
w=o.parent/'figures'
file=o/'working-paper.docx'
from datetime import datetime, timezone
doc=Document()
doc.core_properties.created=doc.core_properties.modified=datetime(2026,12,14,tzinfo=timezone.utc)
doc.core_properties.comments=''
doc.core_properties.title='Global Shocks and Geopolitical News in Croatia'
doc.core_properties.author='geoPolitico_index';doc.core_properties.subject='Exploratory working paper, December 2026'
sec=doc.sections[0];sec.page_height=Inches(11);sec.page_width=Inches(8.5)
sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
sec.header_distance=sec.footer_distance=Inches(.5)
def E(tag,**attrs):
 n=OxmlElement('w:'+tag)
 for a,v in attrs.items():n.set(qn('w:'+a),str(v))
 return n
def fmt(st,size,bold=False,before=0,after=6,spacing=1.09,col='000000'):
 st.font.name='Times New Roman';st.font.size=Pt(size);st.font.bold=bold;st.font.color.rgb=RGBColor.from_string(col)
 pr=st.element.get_or_add_rPr()
 for name in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):
  pr.rFonts.attrib.pop(qn('w:'+name),None)
 pp=st.paragraph_format;pp.space_before=Pt(before);pp.space_after=Pt(after);pp.line_spacing=spacing
def style(name,sz,*args,**kw):
 st=doc.styles[name] if name in doc.styles else doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH);fmt(st,sz,*args,**kw);return st
style('Normal',12);style('Title',19,True,0,6,1.04);style('Heading 1',15,True,0,8,1.04);style('Heading 2',12,True,6,4,1.06);style('Legend',10,False,0,6,1.02,'354457');style('Label',11,True,4,4,1.04);style('Running',9.5,False,0,0,1.0,'465362');style('Tabular',10.8,False,0,0,1.02);footstyle=style('Footnote Text',9.4,False,0,2,1.0)
for k in ['Title','Heading 1','Heading 2']:
 for b in doc.styles[k].element.xpath('./w:pPr/w:pBdr/w:bottom'):b.set(qn('w:val'),'nil')
refstyle=doc.styles.add_style('Footnote Reference',WD_STYLE_TYPE.CHARACTER) if 'Footnote Reference' not in doc.styles else doc.styles['Footnote Reference']
refstyle.font.superscript=True;refstyle.font.name='Times New Roman'
def righttab(p):
 a=E('ptab',alignment='right',relativeTo='margin',leader='none');p.add_run()._r.append(a)
head=sec.header.paragraphs[0];head.style='Running';head.add_run('WORKING PAPER     0.1');righttab(head);head.add_run('CROATIA     /     DECEMBER 2026')
foot=sec.footer.paragraphs[0];foot.style='Running';foot.add_run('Global shocks and geopolitical news in Croatia');righttab(foot);foot._p.append(E('fldSimple',instr='PAGE'))
fnroot=ET.Element(qn('w:footnotes'),nsmap={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'})
fnpart=Part(PackURI('/word/footnotes.xml'),CT.WML_FOOTNOTES,b'',doc.part.package)
doc.part.relate_to(fnpart,RT.FOOTNOTES)
for no,typ in [(-1,'separator'),(0,'continuationSeparator')]:
 n=E('footnote',id=no,type=typ);pp=E('p');rr=E('r');rr.append(E(typ));pp.append(rr);n.append(pp);fnroot.append(n)
def note(p,*pieces):
 num=len(fnroot)-1
 run=p.add_run(style='Footnote Reference');run._r.append(E('footnoteReference',id=num))
 n=E('footnote',id=num);pp=E('p');pr=E('pPr');pr.append(E('pStyle',val=footstyle.style_id));pp.append(pr)
 rr=E('r');rp=E('rPr');rp.append(E('rStyle',val=refstyle.style_id));rr.append(rp);rr.append(E('footnoteRef'));pp.append(rr)
 for j in (' ',)+pieces:
  txt,url=j if isinstance(j,tuple) else (j,None)
  rr=E('r');rp=E('rPr');rp.append(E('rFonts',ascii='Times New Roman',hAnsi='Times New Roman'));rp.append(E('sz',val=19));rr.append(rp)
  tx=E('t');tx.set('{http://www.w3.org/XML/1998/namespace}space','preserve');tx.text=txt;rr.append(tx)
  if url:
   rp.append(E('color',val='165B63'));rp.append(E('u',val='single'))
   a=E('hyperlink');a.set(qn('r:id'),fnpart.relate_to(url,RT.HYPERLINK,is_external=True));a.append(rr);pp.append(a)
  else:pp.append(rr)
 n.append(pp);fnroot.append(n)
def P(body,style='Normal'):
 p=doc.add_paragraph(style=style)
 for i,t in enumerate(body.split('*')):
  if t:p.add_run(t).italic=bool(i%2)
 return p
def page(title):
 h=doc.add_heading(title,level=1);h.paragraph_format.page_break_before=True
def sub(title):doc.add_heading(title,level=2)
def caption(t):
 p=P(t,'Label');p.paragraph_format.keep_with_next=True
def legend(t):P(t,'Legend')
def fig(img):
 p=doc.add_paragraph();p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1;p.paragraph_format.keep_with_next=True
 p.add_run().add_picture(str(w/img),width=Inches(6.46))
def table(data,widths,stub=1):
 t=doc.add_table(rows=0,cols=len(widths));t.autofit=False
 tp=t._tbl.tblPr
 b=E('tblBorders')
 for side in ['top','bottom','insideH']:b.append(E(side,val='single',sz=5,color='D9D9D9'))
 tp.append(b);mc=E('tblCellMar')
 for side,amt in [('top',57),('bottom',57),('left',69),('right',69)]:mc.append(E(side,w=amt,type='dxa'))
 tp.append(mc)
 for col,wi in zip(t.columns,widths):col.width=Inches(wi)
 for i,line in enumerate(data):
  row=t.add_row();pr=row._tr.get_or_add_trPr();pr.append(E('cantSplit'))
  if i==0:pr.append(E('tblHeader'))
  for j,(s,cell,wi) in enumerate(zip(line,row.cells,widths)):
   cell.width=Inches(wi);pr=cell._tc.get_or_add_tcPr();pr.append(E('vAlign',val='center'))
   if i==0:pr.append(E('shd',fill='E4EBEF'))
   p=cell.paragraphs[0];p.style='Tabular';p.alignment=Align.RIGHT if j>=stub else Align.LEFT
   if i==0:p.paragraph_format.keep_with_next=True
   p.add_run(s).bold=i==0
 p=doc.add_paragraph(style='Legend');p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=Pt(4)

# The text and tables below refer to the December 2026 snapshot.
# Regenerating this document changes the rendered figures, not the written estimates.
repo='https://github.com/lusiki/geoPolitico_index'
tag=repo+'/tree/v0.1.0/'
doc.add_paragraph('Global Shocks and Geopolitical News in Croatia','Title')
P('Conflict, economic policy and consumer expectations, 2021–2026','Label')
sub('Abstract')
P('Why does a domestic geopolitical news index sometimes move against its global benchmark? We classify 9.14 million Croatian web stories from January 2021 to October 2026 and separate security coverage from stories that qualify on economic grounds alone. Monthly correlations with global geopolitical risk reach 0.92 in the first collection period and 0.78 in the second. Croatian coverage was twice as high in March 2022 as in March 2026, although global coverage was similar. All 22 continuously observed outlets show the same ordering.')
P('In April 2025, trade coverage lifted the Croatian index as global coverage declined. Economic-only stories account for 88% of that month’s deviation from a fitted global benchmark. In a separate survey exercise, domestic coverage has an unstable relationship with the gap between expectations for the national economy and household finances. The evidence supports tracking the composition of news. Its value for forecasting remains uncertain.')
caption('Figure 1. Geopolitical coverage relative to each series’ January 2021–October 2026 mean')
fig('geopolitical_news.png')
legend('Working paper, 14 December 2026. Exploratory results. Independent human coding is pending.')
legend('JEL   C43, D84, F13, F51       Keywords   Geopolitical risk, news, trade policy, expectations, Croatia')

page('1. What does a local index add?')
p=P('In March 2022, almost one in four eligible Croatian web stories matched a geopolitical search. Four years later, during the war in Iran, the share stood closer to one in nine. In both months roughly one in ten articles in the international newspaper benchmark qualified. A global average gives little indication of how differently the two episodes figured in Croatian coverage.')
note(p,'Dates denote observation months. For economic context see Olivier Coibion et al., ',('“Geopolitical Risk and Scarring Effects on Consumer Expectations,”','https://www.ecb.europa.eu/press/blog/date/2026/html/ecb.blog20260529~fdd1d1e8a3.en.html'),' ECB Blog, May 29, 2026. Figure 1 also marks the ',('October 2023 attacks','https://www.un.org/unispal/document/october-2023-monthly-bulletin/'),' and the US tariff order discussed in section 5.')
p=P('Caldara and Iacoviello’s global geopolitical risk index (GPR) counts newspaper articles that discuss threats and adverse events. Their country measures ask how often those newspapers also mention a given country or city. Our Croatian index (HGR) includes reporting on events abroad whether or not a story mentions Croatia. It measures the supply of news in a selected domestic market.')
note(p,'Dario Caldara and Matteo Iacoviello, ',('“Measuring Geopolitical Risk,”','https://doi.org/10.1257/aer.20191823'),' American Economic Review 112, no. 4 (2022), 1194–1225, especially table 1 and p. 1207. See also their ',('country index definitions','https://www.matteoiacoviello.com/gpr_country.htm'),'.')
p=P('Two strands of research motivate the comparison. Croatian research on uncertainty shows how local text sources can support macroeconomic measurement. Recent euro area work separates sanctions and shortages in measuring geopolitical transmission. We connect these approaches by asking how much of a domestic departure from GPR can be assigned to different kinds of stories.')
note(p,'Petar Sorić and Ivana Lolić, ',('“Economic Uncertainty and Its Impact on the Croatian Economy,”','https://doi.org/10.3326/pse.41.4.3'),' Public Sector Economics 41, no. 4 (2017), 443–77. Yevheniia Bondarenko et al., ',('“Geopolitical Risk in the Euro Area: Measurement and Transmission,”','https://doi.org/10.71734/DP-2026-14'),' Deutsche Bundesbank Discussion Paper 14/2026.')
sub('Two explanations for a gap')
p=P('First, editors may give greater prominence to events that readers connect to European security, energy bills or employment. Theories of news selection and social amplification suggest that the visibility of an event can vary across audiences. Proximity is one explanation for the two March readings. Different economic exposures, language and source coverage are equally plausible.')
note(p,'Johan Galtung and Mari Holmboe Ruge, ',('“The Structure of Foreign News,”','https://doi.org/10.1177/002234336500200104'),' Journal of Peace Research 2, no. 1 (1965), 64–91. Roger E. Kasperson et al., ',('“The Social Amplification of Risk: A Conceptual Framework,”','https://doi.org/10.1111/j.1539-6924.1988.tb01168.x'),' Risk Analysis 8, no. 2 (1988), 177–87.')
P('Second, the two searches admit different topics. A tariff announcement can raise HGR even when the number of conflict stories falls. We can examine this explanation directly by keeping the same Croatian sources and denominator while removing one category from the numerator.')
P('We then ask whether domestic attention adds information about consumer expectations beyond the global series. This exercise has a different standard of evidence. A useful decomposition of news may have little forecasting value.')

page('2. Building the Croatian series')
p=P('The revised Determ archive yields 9,924,344 eligible web publications from 304 candidate outlets. We remove duplicate identifiers, retain a single copy per normalised URL and local day where a URL exists, and exclude sports and entertainment paths. Grouping by day and the first 80 normalised headline characters leaves 9,137,974 story groups. A missing title falls back to the item identifier. The rule can merge similar headlines and split rewritten versions.')
note(p,'Determ Media Space Archive, Croatian editorial web subset. Revised classification 5c9dc6e699ab-4d154a8e43d1, seed-v0.3. See the ',('dictionary and reconstruction code',tag+'extensions/validation'),' and ',('aggregate inputs',tag+'data/inputs'),'. Access to individual articles is restricted.')
sub('From a match to a monthly observation')
P('A qualifying copy must mention an actor or place on the list. We search the headline and, for texts of at least 300 characters, the first 1,000 normalised body characters. The rules mask selected figurative expressions. They flag threats in a military context, acts such as invasions or attacks, and economic measures such as sanctions and tariffs. A story inherits each flag from any eligible copy. The words can occur in different sentences and two flags can come from different copies.')
P('Let N be all eligible story groups in a month, S those with a threat or act, and E those with economic language but no security flag. Mixed stories enter S once. The broad share H in percent is 100 × (S + E) / N. We sum daily counts before division. We reserve “security” for S, “economic only” for E and “economic coverage” for all economic hits, including mixed stories.')
caption('Table 1. The Croatian numerator and its mutually exclusive parts')
table([['Collection period','Eligible','Security only','Mixed','Economic only','Broad HGR'],
['Jan 2021–Dec 2023','4,532,621','232,140','17,515','15,154','264,809'],
['Jan–Jun 2024','842,730','33,293','1,321','1,613','36,227'],
['Jul 2024–Oct 2026','3,762,623','197,563','14,615','23,831','236,009'],
['All months','9,137,974','462,996','33,451','40,598','537,045']],[1.55,1.01,1.07,.72,1.16,.97])
legend('Counts of story groups. Security only plus mixed equals S. Economic only equals E. Source for Croatian counts throughout is the revised archive, aggregated in data/monthly_counts.csv.')
sub('The change in collection')
P('A legacy export ends in December 2023. Daily raw files begin in January 2024. We show the six transition months but estimate models separately for January 2021–December 2023 and July 2024–October 2026. We call these the early and late periods. No difference crosses a boundary. A change in coefficients could reflect data collection, the mix of events or both.')
P('The original HGR divides H by a reference share and multiplies by 100. The references are mean daily shares for 2021–23 (5.8431%) and July 2024–December 2025 (6.1178%). The latter applies from January 2024. These retrospective scales should not be used as real-time vintages.')

page('3. How closely do the indices move together?')
p=P('The recent global GPR covers ten English-language newspapers. It distinguishes five categories of threats and three of realised events. We take its monthly article share directly from the authors’ data. The published GPR averages 100 over 1985–2019. Neither the source population nor the search syntax is identical to the Croatian series.')
note(p,'Caldara and Iacoviello, ',('Geopolitical Risk Index','https://www.matteoiacoviello.com/gpr.htm'),', monthly GPR, SHARE_GPR, GPRT and GPRA and daily GPRD, downloaded November 9, 2026. See the authors’ ',('methodology note','https://www.matteoiacoviello.com/gpr_files/gpr_methodology.htm'),'.')
P('For Figure 1 we divide each raw monthly share by its own mean across the same 70 months and multiply by 100. The means are 5.850% for Croatia and 4.093% for the global sample. A value of 200 means twice the series’ typical share. This rescaling leaves within-period correlations unchanged. It cannot remove a break in source coverage.')
caption('Table 2. Agreement with global GPR by frequency, sample and definition')
table([['Croatian measure or comparison','Early','Late'],
['Broad share, monthly levels','0.921','0.775'],
['Broad share, monthly changes','0.924','0.806'],
['Broad share, monthly ranks','0.868','0.471'],
['Broad share, excluding the March peak','0.843','0.574'],
['Broad share, daily levels','0.670','0.421'],
['Broad share, equal weight for 22 outlets','0.933','0.732'],
['Broad share, before headline grouping','0.919','0.768'],
['Security, including mixed stories','0.925','0.848'],
['Security after masking trade-war phrases','0.925','0.848'],
['Economic only','0.712','−0.130']],[4.63,.93,.92])
legend('Pearson correlations unless labelled ranks (Spearman). Monthly levels have 36 and 28 observations, changes and peak exclusions have 35 and 27, and daily levels have 1,095 and 853. The omitted months are March 2022 and March 2026 respectively. Daily comparisons use the separate daily GPR series.')
P('The timing of large movements is similar, but the ordering of ordinary months is less consistent. Removing March 2026 reduces the later correlation by 0.20. The daily estimates are also lower. Monthly aggregation can smooth differences in publication schedules and in the timing of coverage across countries.')
P('Removing economic-only stories raises the later correlation by 0.073. A paired circular block bootstrap resamples the two Croatian series and GPR together 5,000 times within each period. The late 95% percentile interval for the gain is [0.003, 0.182] with three-month blocks and [−0.002, 0.177] with six. With 28 months, the conclusion depends on the block length. A higher correlation alone cannot establish that a narrower index is better for economic analysis.')

page('4. What explains a departure from global coverage?')
P('Within each collection period, we fit three ordinary least squares regressions with an intercept and contemporaneous global GPR. The outcomes are the broad, security and economic-only shares, all in percentage points. Using identical months and regressors makes the fitted values and the residuals additive. The broad residual equals the security residual plus the economic-only residual.')
P('The global series explains 85% of monthly variation in broad coverage in the early period and 60% in the late period. A 100-point increase in published GPR corresponds to 7.87 and 2.53 percentage points of Croatian coverage respectively. We use these fits as descriptions of each sample. The residual contains any omitted influences, including other events and search error.')
caption('Figure 2. Contributions to the Croatian residual, percentage points of eligible stories')
fig('decomposition.png')
legend('Each line shows the observed component share less its fitted value given global GPR. The lines add to the broad residual. The grey interval is excluded. Coloured values label the largest positive residual of each component.')
sub('The two March peaks')
P('The broad Croatian share was 23.52% in March 2022 and 11.70% in March 2026. The global shares were 9.57% and 9.90%. Security coverage accounts for 11.07 of the 11.81 percentage points separating the two Croatian readings. In March 2022 the broad residual was +2.10 points, of which +2.02 came from security. It remained positive through August.')
P('We also compare each outlet with itself. We require 500 eligible records and 25 active days in every month and count a headline once per outlet and day. All 22 qualifying outlets reported higher shares in March 2022, with a median difference of 12.93 points. The changing outlet list alone is unlikely to explain this pattern. The outlets share stories and the panel uses the entire sample to select outlets, so these are dependent retrospective comparisons.')
P('The March 2026 Croatian line lies below the global line in Figure 1. Its fitted residual is nevertheless positive (+1.05). An index gap compares two series with their own means. A regression residual compares the Croatian share with its typical value at a given level of GPR.')

page('5. The economic content of the April 2025 gap')
p=P('In April 2025, the United States announced reciprocal tariffs. The global share fell by 1.04 percentage points, yet the Croatian share rose by 0.74. Security coverage fell by 0.75 points while economic-only coverage rose by 1.49.')
note(p,'Executive Order 14257, ',('“Regulating Imports With a Reciprocal Tariff,”','https://www.whitehouse.gov/wp-content/uploads/2025/04/eo-14257.pdf'),' April 2, 2025. The comparison covers whole calendar months. We do not attribute every matched story to this action.')
caption('Table 3. Coverage as a percentage of eligible stories or articles')
table([['Series','Mar 2025','Apr 2025','Change in points'],
['Global GPR article share','5.276','4.235','−1.041'],
['Croatian broad share','7.126','7.865','+0.739'],
['Security, including mixed','6.212','5.459','−0.753'],
['Economic only','0.915','2.406','+1.492'],
['Of which trade terms','0.752','2.276','+1.524']],[2.65,1.08,1.08,1.67])
legend('Changes use unrounded shares. Croatia had 139,384 eligible stories in March and 134,020 in April.')
P('Of 3,225 economic-only matches in April, 3,050 contained trade terms. Economic-only coverage contributed 1.75 points to the 1.99-point broad residual. The resulting 88% refers to the deviation from the fitted level, distinct from the monthly change in Table 3.')
sub('Sanctions and tariffs pose different questions for firms')
P('Tariffs can change export prices. Sanctions can restrict payments. We count stories mentioning either instrument once, including mixed stories. The total rate was nearly identical in March 2022 and April 2025, yet different policies dominated.')
caption('Figure 3. Croatian sanctions and trade coverage per 1,000 eligible stories')
fig('attention.png')
legend('Trade and sanctions overlap. Each story appears once in the stack. The band marks the collection transition. Sanctions appear in 97.7% of the March 2022 union. Trade appears in 93.3% of the April 2025 union.')

page('6. Do expectations move with Croatian coverage?')
p=P('News about a distant conflict may matter more for beliefs about the national economy than for a household’s own finances. People can also observe their wages and bills directly. Evidence on economic news and confidence motivates a comparison of these two outcomes, although the present study observes neither reader exposure nor the tone of a story.')
note(p,'Mark Boukes, Alyt Damstra and Rens Vliegenthart, ',('“Media Effects Across Time and Subject,”','https://doi.org/10.1177/0093650219870087'),' Communication Research 48, no. 3 (2021), 454–76.')
p=P('We subtract the Croatian survey balance for expected household finances (Q2) from the balance for the expected national economy (Q4). Both refer to the next twelve months. A decline in this gap means that national prospects deteriorate relative to personal prospects. The two balances enter in their original, seasonally unadjusted units.')
note(p,'European Commission, DG ECFIN, ',('Business and Consumer Surveys','https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/business-and-consumer-surveys/methodology-business-and-consumer-surveys/methodological-concepts_en'),', Croatian consumer balances CONS.HR.TOT.4.B.M and CONS.HR.TOT.2.B.M, October 2026 vintage. See ',('survey inputs',tag+'data/inputs/expectations.csv'),'.')
p=P('We regress the monthly change in each balance and in their gap on an intercept, the preceding month’s change in HGR share and the corresponding change in global GPR. We divide the domestic change by its sample standard deviation. Using a completed news month avoids including reports published after interviews in the survey month. It can miss immediate responses.')
note(p,'We use Newey–West standard errors with Bartlett weights, two lags and the sample size divided by the residual degrees of freedom as a variance correction. See Whitney K. Newey and Kenneth D. West, ',('“A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix,”','https://www.nber.org/papers/t0055'),' Econometrica 55, no. 3 (1987), 703–8.')
caption('Table 4. Change in expectations per standard deviation of domestic news')
table([['Outcome or specification','Early estimate','95% interval','Late estimate','95% interval'],
['National economy','4.31','[−0.93, 9.54]','−4.55','[−8.73, −0.37]'],
['Household finances','1.81','[−1.07, 4.69]','0.93','[−1.29, 3.14]'],
['National less household','2.50','[−0.75, 5.74]','−5.48','[−9.56, −1.40]'],
['Gap, omit peak pairs','3.08','[−4.53, 10.69]','−5.46','[−9.72, −1.20]'],
['Gap, security share','2.73','[−0.57, 6.02]','−6.72','[−9.05, −4.39]']],[1.84,1.08,1.21,1.03,1.32])
legend('Balance points. Normal intervals use 1.96 standard errors. The early and late samples contain 34 and 26 changes, respectively. The peak check removes March, April and May outcome rows in the peak year (31 and 23 remain). These are the rows where the March observation enters an outcome or predictor difference. The original scaling is retained.')
P('In the later period the negative gap estimate comes mainly from national expectations. The earlier point estimate has the opposite sign and its interval includes zero. A standard deviation of broad coverage is 3.52 percentage points early and 1.68 late. The coefficients therefore represent differently sized changes. Separate intervals do not establish that the coefficients differ.')
P('Removing the peak pairs leaves the late estimate similar. Controlling instead for euro area GPR in the companion analysis reduces its magnitude to 3.10 points. Shared regional news, seasonal patterns and omitted economic conditions can all contribute to the association.')

page('7. Threats, events and a forecasting check')
sub('Do threats have a stronger association than acts?')
P('A threat may leave households uncertain about what will happen. A realised event can convey more concrete information about costs. To compare the two, we include the preceding month’s changes in threat and act coverage together with global GPR changes. Both domestic regressors use their own standard deviations. A story may carry both flags. The estimates are partial associations conditional on the other flag.')
caption('Table 5. Joint model for the change in the national less household gap')
table([['Domestic term','Early','95% interval','Late','95% interval'],
['Threats','−0.38','[−3.49, 2.73]','0.51','[−1.48, 2.50]'],
['Acts','2.82','[−0.39, 6.03]','−6.91','[−10.48, −3.34]'],
['Threats less acts','−3.20','[−7.74, 1.34]','7.42','[2.15, 12.69]']],[1.85,.68,1.53,.71,1.71])
legend('The final row is a difference of coefficients using their joint covariance. A negative contrast would be consistent with greater relative pessimism following threat coverage. The estimation windows and uncertainty calculation follow Table 4.')
P('The data do not consistently support a larger adverse association for threats. In the late period, acts have the stronger negative association. Interpretation is especially sensitive to terminology. The Croatian word for war can occur in a story about a trade war. Masking such phrases drops 3,085 mixed stories from the security count. The later security estimate changes from −6.72 to −6.91 points. A lexical correction cannot settle what readers inferred.')
sub('Would adding HGR have improved a forecast?')
P('We compare a model using the previous change in the survey gap and the previous change in global GPR with one that adds the previous change in Croatian coverage. Both include an intercept. We start with 14 usable observations in each period, forecast one month ahead and refit after each new observation. This exercise uses revised data and a model chosen after inspecting the sample.')
caption('Table 6. One-month forecast errors for the change in the survey gap')
table([['Scoring period','Months','Base RMSE','With HGR','Gain','Wins'],
['May 2022–Dec 2023','20','2.77','3.50','−26.4%','7'],
['Nov 2025–Oct 2026','12','5.37','3.71','+30.9%','8']],[1.86,.75,1.1,1.06,.87,.84])
legend('Root mean squared errors (RMSE) are in balance points. Gain is 100 × (1 − extended RMSE / base RMSE). Wins count months with smaller absolute errors. Both forecasts use the same estimation and evaluation dates within each period.')
P('Adding HGR reduces errors in the last twelve observations but worsens them in the earlier exercise. The short evaluation periods include different crises. A reliable claim would require fresh releases, a fixed specification and actual information dates.')

page('8. Interpretation and limits')
sub('What the split changes')
P('A practitioner looking only at the two broad indices might describe April 2025 as an increase in Croatian concern about conflict. The security series points the other way. The extra attention came largely from stories containing trade language. A reader interested in export conditions would want to keep those stories. A reader comparing coverage of war across countries would reasonably separate them.')
p=P('Even the economic category needs disaggregation. On the dates of 17 EU sanctions packages and the following day, sanctions coverage rose by a median 2.65 stories per 1,000 relative to matching two-day windows one, two and three weeks earlier. For 20 US tariff dates, the corresponding trade median was 1.25. Its mean was 11.31, falling to 0.48 when the April 2025 dates are removed. A few concentrated announcements can dominate an average.')
note(p,'Council of the European Union, ',('sanctions timeline','https://www.consilium.europa.eu/en/policies/sanctions-against-russia/timeline-packages-sanctions-since-february-2022/'),', packages 5–21. Congressional Research Service, ',('Presidential 2025 Tariff Actions','https://www.congress.gov/crs_external_products/R/PDF/R48549/R48549.12.pdf'),', R48549, January 12, 2026, table 2, distinct key dates for the reciprocal tariff action, first day of each range. See the ',('companion study',tag+'paper/sanctions-trade.pdf'),'.')
P('The calendars mix announcement and implementation dates. Some windows overlap, policies are anticipated and the same events can move multiple topics. These comparisons describe the alignment of coverage with dated actions. They cannot isolate the effect of an announcement.')
sub('What would strengthen the evidence')
P('The classification still needs independent readers. Customs administration can trigger a tariff term, and disciplinary penalties can resemble international sanctions. A review should sample apparent negatives as well as positives, distinguish substantive coverage from incidental mentions and record whether a story describes a Croatian economic link. The companion protocol supplies a stratified design for the policy terms. Security flags need their own validation.')
P('A second priority is to run the same outlet and grouping rules on overlapping versions of the archive. The fixed panel helps with composition. It cannot correct missing body text or a change in capture. A direct test of proximity would compare coverage of the same events across several countries using matched vocabularies and predetermined measures of exposure.')
sub('Conclusion')
p=P('Global GPR is informative about when Croatian geopolitical coverage rises. The Croatian data add information about what receives attention. Conflicts explain much of the two March peaks, while trade language accounts for the April divergence. The evidence for a stable link to expectations is weaker. We therefore release the broad measure together with its components, counts and collection flags.')
note(p,'Data and code for this version are in the ',('public replication package',repo+'/releases/tag/v0.1.0'),'. It starts from aggregate counts. No article text or individual consumer records are distributed.')
fnpart._blob=ET.tostring(fnroot,encoding='UTF-8',xml_declaration=True,standalone=True)
doc.save(file)
