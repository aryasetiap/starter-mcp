"""Generate the illustrated Word guide from the repository Markdown source.
Requires python-docx and Pillow. Run from any directory.
"""
from pathlib import Path
import re
import textwrap
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'docs/assets'
ASSETS.mkdir(parents=True, exist_ok=True)
FONT = '/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
NAVY, BLUE, TEAL, GRAY = '#14344D', '#24699B', '#087E83', '#526575'

def diagram(name, title, subtitle, boxes, arrows):
    im = Image.new('RGB', (1800, 1050), '#F4F7FA')
    d = ImageDraw.Draw(im)
    def font(n, bold=False):
        return ImageFont.truetype(BOLD if bold else FONT, n)
    d.text((65, 48), title, font=font(44, True), fill=NAVY)
    d.text((65, 112), subtitle, font=font(25), fill=GRAY)
    for start, end, label in arrows:
        d.line([start, end], fill=BLUE, width=5)
        import math
        ang = math.atan2(end[1]-start[1], end[0]-start[0])
        pts=[end, (end[0]-22*math.cos(ang-.45),end[1]-22*math.sin(ang-.45)),(end[0]-22*math.cos(ang+.45),end[1]-22*math.sin(ang+.45))]
        d.polygon(pts,fill=BLUE)
        if label:
            x=(start[0]+end[0])/2; y=(start[1]+end[1])/2
            bb=d.textbbox((0,0),label,font=font(22)); w=bb[2]
            d.rectangle((x-w/2-9,y-20,x+w/2+9,y+14),fill='#F4F7FA')
            d.text((x-w/2,y-18),label,font=font(22),fill=BLUE)
    for x,y,w,h,heading,lines,color in boxes:
        d.rounded_rectangle((x,y,x+w,y+h),radius=20,fill='white',outline=color,width=4)
        d.rounded_rectangle((x,y,x+w,y+58),radius=16,fill=color)
        d.rectangle((x,y+35,x+w,y+58),fill=color)
        d.text((x+20,y+12),heading,font=font(27,True),fill='white')
        for i,line in enumerate(lines): d.text((x+20,y+80+i*37),line,font=font(24),fill=NAVY)
    d.text((65,1000),'SATU APBN  |  Panduan pengembangan MCP  |  29 Oktober 2026',font=font(20),fill=GRAY)
    path=ASSETS/name
    im.save(path)
    return path

arch=diagram('arsitektur-integrasi-mcp.png','Arsitektur integrasi MCP','IAM mengelola registrasi dan akses; MCP memiliki metadata dan aturan domain.',[
 (70,350,350,220,'Aplikasi pengguna',['Login dan pilih MCP','Kirim pertanyaan','Terima jawaban'],BLUE),
 (650,350,450,220,'assistant.api',['Discovery dan otorisasi','Routing dan klasifikasi','Orkestrasi LLM + tool'],NAVY),
 (1300,350,420,250,'MCP domain',['capability_manifest','classifier_prompt','domain_rules + tools/list'],TEAL),
 (650,170,450,140,'IAM Registry',['Aplikasi Mcp + permission'],TEAL),
 (650,730,450,150,'Provider LLM',['Klasifikasi dan jawaban'],BLUE),
 (1300,730,420,150,'Sumber data domain',['Database / API nyata'],GRAY)
 ],[((420,460),(650,460),'Chat'),((875,350),(875,310),''),((1100,460),(1300,460),'MCP'),((875,570),(875,730),'API LLM'),((1510,600),(1510,730),'Query / API')])
flow=diagram('alur-registrasi-discovery.png','Dari registrasi hingga jawaban','Developer bekerja pada MCP sendiri; administrator mengelola registrasi dan akses IAM.',[
 (70,220,480,230,'1  Developer MCP',['Bangun tool dan prompt','Samakan ServerKey','Uji health dan protokol'],TEAL),
 (660,220,480,230,'2  Administrator IAM',['Daftarkan aplikasi Mcp','Isi endpoint dan deskripsi','Aktifkan + beri permission'],BLUE),
 (1250,220,480,230,'3  Discovery runtime',['Baca registri IAM','Ambil capability_manifest','Segarkan profil routing'],NAVY),
 (1250,650,480,230,'4  Pertanyaan pengguna',['Pilih MCP / mode otomatis','Periksa akses pengguna','Tentukan tool + argumen'],BLUE),
 (660,650,480,230,'5  Eksekusi domain',['Panggil tool MCP','Baca sumber data nyata','Terapkan domain_rules'],TEAL),
 (70,650,480,230,'6  Jawaban asisten',['Susun hasil dari data','Kirim jawaban streaming','Data kosong tetap kosong'],NAVY)
 ],[((550,330),(660,330),''),((1140,330),(1250,330),''),((1490,450),(1490,650),'Cache berlaku'),((1250,760),(1140,760),''),((660,760),(550,760),'')])

D=Document(); sec=D.sections[0]
sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.65)
sec.left_margin=sec.right_margin=Inches(.7)
sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
styles=D.styles
styles['Normal'].font.name='Calibri'; styles['Normal'].font.size=Pt(10)
styles['Normal'].paragraph_format.space_after=Pt(6)
for name in ['Heading 1','Heading 2','Heading 3']:
 styles[name].font.color.rgb=RGBColor.from_string('14344D')
 styles[name].paragraph_format.keep_with_next=True
styles['Heading 1'].font.size=Pt(19)
styles['Heading 2'].font.size=Pt(14)
styles['Heading 3'].font.size=Pt(11)
header=sec.header.paragraphs[0]; header.text='SATU APBN   /   PANDUAN TEKNIS MCP'; header.style='Caption'
footer=sec.footer.paragraphs[0]; footer.alignment=2
footer.add_run('Panduan MCP  •  ')
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)
D.add_paragraph('SATU APBN', 'Subtitle')
D.add_heading('Panduan Pembuatan\nMCP Server',0)
D.add_paragraph('Dari inisialisasi project hingga registrasi melalui IAM', 'Subtitle')
D.add_paragraph('Panduan teknis untuk developer MCP dan administrator integrasi.\nDiperbarui 29 Oktober 2026 berdasarkan implementasi repository.')
D.add_picture(str(arch),width=Inches(6.8))
D.add_paragraph('Gambar 1. Pembagian tanggung jawab dalam ekosistem Satu APBN.', 'Caption')
D.add_paragraph('Registrasi MCP melalui IAM. Developer tidak perlu membuka atau mengubah repository assistant.api. Integrasi mengikuti kontrak transport, metadata, dan autentikasi platform yang tersedia.')
D.add_page_break()

def clean(t):
 t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1 (\2)',t)
 t=re.sub(r'[*`]', '', t)
 # Remove pictographic markers unsupported by standard document fonts.
 return ''.join(c for c in t if ord(c)<0x1F000 and c not in '📑🚀📁🛠🧩🍳🔗🔒️')

def inline(p,t):
 for i,part in enumerate(re.split(r'(`[^`]+`|\*\*[^*]+\*\*)',t)):
  if part.startswith('`') and part.endswith('`'):
   r=p.add_run(part[1:-1]); r.font.name='Consolas'; r.font.size=Pt(9)
  elif part.startswith('**'):
   p.add_run(part[2:-2]).bold=True
  else: p.add_run(clean(part))

lines=(ROOT/'PANDUAN_PEMBUATAN_MCP.md').read_text().splitlines(); i=0
while i<len(lines):
 line=lines[i]; i+=1
 if line.startswith('# '): continue
 if line.startswith('```'):
  lang=line[3:]; code=[]
  while i<len(lines) and not lines[i].startswith('```'): code.append(lines[i]); i+=1
  i+=1
  if lang=='mermaid':
   D.add_picture(str(arch),width=Inches(6.8)); D.add_paragraph('Arsitektur komunikasi MCP.', 'Caption'); continue
  wrapped=[]
  for raw_line in code:
   wrapped.extend(textwrap.wrap(raw_line, width=105, subsequent_indent="    ", replace_whitespace=False, drop_whitespace=False) or [" "])
  for l in wrapped:
   p=D.add_paragraph(); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
   r=p.add_run(l or ' '); r.font.name='Consolas'; r.font.size=Pt(7.5)
   shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'F0F4F7'); p._p.get_or_add_pPr().append(shade)
  D.add_paragraph(); continue
 if not line.strip() or line.strip()=='---': continue
 if line.startswith('|'):
  rows=[line]
  while i<len(lines) and lines[i].startswith('|'): rows.append(lines[i]); i+=1
  rows=[r for r in rows if not re.match(r'^\|[\s:|\-]+$',r)]
  cells=[[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
  table=D.add_table(rows=0,cols=max(map(len,cells))); table.style='Light Shading Accent 1'
  for ri,row in enumerate(cells):
   dest=table.add_row().cells
   for j,c in enumerate(row): inline(dest[j].paragraphs[0],c)
   if ri==0:
    for c in dest:
     for run in c.paragraphs[0].runs: run.bold=True
  continue
 m=re.match(r'^(#{2,4})\s+(.*)',line)
 if m:
  level=len(m[1])-1; title=clean(m[2]).strip()
  if level==1 and title.startswith('Langkah '): D.add_page_break()
  D.add_heading(title,level)
  if title.startswith('Langkah 7:'):
   D.add_picture(str(flow),width=Inches(6.8)); D.add_paragraph('Gambar 2. Alur registrasi, discovery, dan penggunaan MCP.', 'Caption')
  continue
 if line.startswith('>'):
  t=line.lstrip('> ').strip()
  if t.startswith('[!'): continue
  inline(D.add_paragraph(style='Quote'),t); continue
 m=re.match(r'^\s*[-*]\s+(.*)',line)
 if m: inline(D.add_paragraph(style='List Bullet'),m[1]); continue
 m=re.match(r'^\d+\.\s+(.*)',line)
 if m: inline(D.add_paragraph(style='List Number'),m[1]); continue
 inline(D.add_paragraph(),line)
D.core_properties.title='Panduan Pembuatan MCP Server — Satu APBN'
D.core_properties.subject='Pengembangan MCP dan registrasi IAM'
D.core_properties.author='Satu APBN'
D.save(ROOT/'PANDUAN_PEMBUATAN_MCP.docx')
print('Generated Word document and two PNG diagrams.')
