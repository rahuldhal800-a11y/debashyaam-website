from fpdf import FPDF
from pathlib import Path
from PIL import Image
import shutil

BASE = Path(__file__).resolve().parent
IMG = BASE/'assets/images'
OPT = Path('/tmp/debashyaam_pdf_cache')
OPT.mkdir(parents=True, exist_ok=True)
OUT = BASE/'Debashyaam_Constructions_Keshari_Solutions_Company_Profile_FINAL.pdf'
DOCS = BASE/'assets/docs'
DOCS.mkdir(parents=True, exist_ok=True)

NAVY=(16,38,76); STEEL=(39,76,119); GOLD=(184,134,11); GOLD2=(242,199,110)
DARK=(34,40,48); MUTED=(88,96,108); WHITE=(255,255,255); LIGHT=(246,248,251); LINE=(214,221,230); PALE=(251,249,244)

def I(name):
    src = IMG/name
    if not src.exists():
        return None
    cached = OPT/(name.rsplit('.', 1)[0] + '.jpg')
    if not cached.exists() or cached.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src).convert('RGB')
        max_w = 640
        if im.width > max_w:
            im = im.resize((max_w, int(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
        im.save(cached, 'JPEG', quality=72, optimize=True)
    return str(cached)

def safe(txt):
    repl = {'\u2014':' - ','\u2013':' - ','\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2022':'-','\u00a0':' ','\u20b9':'Rs. ','\u2713':'v','\u2714':'v','&':'&'}
    for k,v in repl.items(): txt = str(txt).replace(k,v)
    try:
        return txt.encode('latin-1','replace').decode('latin-1')
    except Exception:
        return txt

class PDF(FPDF):
    def header(self):
        if self.page_no()==1: return
        self.set_fill_color(*NAVY); self.rect(0,0,210,13,'F')
        self.set_fill_color(*GOLD); self.rect(0,13,210,0.8,'F')
        self.set_xy(10,2.8)
        self.set_font('Helvetica','B',7.5); self.set_text_color(255,255,255)
        self.cell(120,6,safe('DEBASHYAAM CONSTRUCTIONS PVT. LTD.  |  KESHARI SOLUTIONS'))
        self.set_text_color(242,199,110)
        self.cell(0,6,safe(f'Company Profile  |  Page {self.page_no()}'),align='R',new_x='LMARGIN',new_y='NEXT')
        self.ln(7)
    def footer(self):
        self.set_y(-12)
        self.set_draw_color(*GOLD); self.line(10,self.get_y(),200,self.get_y())
        self.set_font('Helvetica','',6.6); self.set_text_color(105,105,105)
        self.cell(0,7,safe('Call/WhatsApp: +91 79784 94929 (Biplab Keshari Parida)  |  debashyamconstruction@gmail.com  |  Bhubaneswar, Odisha'),align='C')

    def section(self,num,title,subtitle=''):
        if self.get_y()>244: self.add_page()
        self.set_fill_color(*NAVY); self.rect(10,self.get_y(),190,9.5,'F')
        self.set_fill_color(*GOLD); self.rect(10,self.get_y(),2.8,9.5,'F')
        self.set_xy(14.5,self.get_y()+1.8)
        self.set_font('Helvetica','B',10.5); self.set_text_color(*WHITE)
        self.cell(0,6,safe(f'{num}  {title}'))
        self.ln(11.5)
        if subtitle:
            self.set_font('Helvetica','I',8.2); self.set_text_color(*MUTED)
            self.multi_cell(0,4.1,safe(subtitle)); self.ln(1)
        self.set_text_color(*DARK)

    def subhead(self,text):
        if self.get_y()>262: self.add_page()
        self.set_font('Helvetica','B',9.3); self.set_text_color(*NAVY)
        self.cell(0,6,safe(text),new_x='LMARGIN',new_y='NEXT')
        self.set_draw_color(225,228,233); self.line(10,self.get_y(),118,self.get_y())
        self.ln(1.4)

    def body(self,text,size=8.8,lh=4.7,align='J'):
        self.set_font('Helvetica','',size); self.set_text_color(*DARK)
        self.multi_cell(0,lh,safe(text),align=align); self.ln(1)

    def bullets(self,items,size=8.3,lh=4.5):
        self.set_font('Helvetica','',size); self.set_text_color(*DARK)
        for it in items:
            if self.get_y()>272: self.add_page()
            x=self.l_margin; self.set_x(x)
            self.set_fill_color(*GOLD); self.rect(x, self.get_y()+1.5, 1.8, 1.8, 'F')
            self.set_x(x+4.5)
            self.multi_cell(self.w-self.r_margin-(x+4.5),lh,safe(it))
        self.ln(1)

    def kv(self,rows,k_w=48):
        for k,v in rows:
            if self.get_y()>272: self.add_page()
            x=10; y=self.get_y()
            self.set_font('Helvetica','B',8.2); self.set_text_color(*NAVY)
            self.set_xy(x,y); self.multi_cell(k_w,4.5,safe(str(k)))
            h1=self.get_y()-y
            self.set_font('Helvetica','',8.2); self.set_text_color(*DARK)
            self.set_xy(x+k_w,y); self.multi_cell(190-k_w,4.5,safe(str(v)))
            h2=self.get_y()-y
            if h2<h1: self.set_y(y+h1)
        self.ln(1)

    def image_fit(self,name,x,y,w,h,caption=None,caption_size=6.2):
        p=I(name)
        if p and Path(p).exists():
            try: self.image(p,x=x,y=y,w=w,h=h)
            except Exception:
                self.set_fill_color(230,234,238); self.rect(x,y,w,h,'F')
        else:
            self.set_fill_color(230,234,238); self.rect(x,y,w,h,'F')
        self.set_draw_color(210,216,224); self.rect(x,y,w,h)
        if caption:
            self.set_xy(x,y+h+0.7)
            self.set_font('Helvetica','I',caption_size); self.set_text_color(100,100,100)
            self.cell(w,3.0,safe(caption),align='C')

    def box(self,title,lines,fill=(248,250,252),border=GOLD,dark=False,title_color=None,body_color=None):
        self.set_font('Helvetica','',8.2)
        h=10
        for ln in lines:
            n=max(1,int(self.get_string_width(safe(ln))/(180))+1)
            h+=n*4.4
        h=max(h, 18)
        if self.get_y()+h>275: self.add_page()
        y=self.get_y()
        self.set_fill_color(*fill); self.set_draw_color(*border); self.rect(10,y,190,h,'DF')
        self.set_fill_color(*border); self.rect(10,y,2.2,h,'F')
        self.set_xy(14,y+2.2)
        self.set_font('Helvetica','B',9.1)
        self.set_text_color(*(title_color or ((255,255,255) if dark else NAVY)))
        self.cell(0,5,safe(title),new_x='LMARGIN',new_y='NEXT')
        self.set_font('Helvetica','',8.2)
        self.set_text_color(*(body_color or ((235,238,242) if dark else DARK)))
        for ln in lines:
            self.set_x(14); self.multi_cell(182,4.4,safe(ln))
        self.set_y(y+h+3)

    def two_col_boxes(self,left_title,left_items,right_title,right_items):
        if self.get_y()>205: self.add_page()
        y=self.get_y(); est=max(len(left_items),len(right_items)); box_h=max(36,10+est*4.8)
        if y+box_h>275: self.add_page(); y=self.get_y()
        for bx,title,items in [(10,left_title,left_items),(105,right_title,right_items)]:
            self.set_fill_color(*LIGHT); self.set_draw_color(*LINE); self.rect(bx,y,95,box_h,'DF')
            self.set_fill_color(*NAVY); self.rect(bx,y,95,7,'F')
            self.set_xy(bx+3,y+1.1); self.set_font('Helvetica','B',8.4); self.set_text_color(*WHITE); self.cell(89,4.5,safe(title))
            yy=y+9; self.set_font('Helvetica','',7.8); self.set_text_color(*DARK)
            for it in items:
                if yy>y+box_h-3: break
                self.set_xy(bx+3,yy); self.set_fill_color(*GOLD); self.rect(bx+3,yy+1.3,1.5,1.5,'F')
                self.set_text_color(*DARK); self.set_xy(bx+6,yy); self.multi_cell(86,4.0,safe(it))
                yy=self.get_y()
        self.set_y(y+box_h+3)

    def checklist(self,items):
        if self.get_y()>245: self.add_page()
        y=self.get_y(); colw=92; left=items[::2]; right=items[1::2]; maxlen=max(len(left),len(right)); rowh=7.2
        for i in range(maxlen):
            for col,arr in [(0,left),(1,right)]:
                if i>=len(arr): continue
                x=10+col*(colw+6); yy=y+i*rowh
                if yy>272: break
                self.set_fill_color(245,248,252); self.set_draw_color(*LINE); self.rect(x,yy,colw,6.2,'DF')
                self.set_fill_color(*GOLD); self.rect(x,yy,2,6.2,'F')
                self.set_xy(x+4,yy+1.1); self.set_font('Helvetica','',7.9); self.set_text_color(*DARK)
                self.cell(colw-6,4,safe(arr[i]))
        self.set_y(y+maxlen*rowh+2)

    def equipment_table(self):
        rows=[
            ('Mait 180 Piling Rig','1','Deep rotary hydraulic piling / bored piles for heavy foundations.'),
            ('SR 40 SOILEMAC Rig','1','Soil/rotary piling support for geotechnical and foundation works.'),
            ('Mait HR 130 Rig','1','Rotary hydraulic piling rig used in foundation execution.'),
            ('Sheet Piles','500 MT','Earth retention, cofferdam, trench and excavation support.'),
            ('Excavators (Hitachi & JCB)','6','Excavation, trenching, loading and site development.'),
            ('Farana F15 MT Crane','1','Pick-and-carry lifting and material handling operations.'),
            ('DG Set (125 KVA)','1','High-capacity backup power for sites/plants/offices.'),
            ('DG Set (45 KVA)','1','Compact backup power for smaller loads and support areas.'),
            ('Rod / Needle Vibrators','24','Concrete compaction for RCC footings, slabs, beams and columns.'),
            ('Dewatering Pumps','2','Excavation dewatering, drainage and water control.'),
            ('Welding Setups (2/3 Phase)','2','Fabrication, reinforcement and structural welding support.'),
            ('HMV Trucks & Trailers','5','Transport of machinery, sheet piles, materials and logistics.'),
            ('Bolero Campers & Support','3','Crew movement, supervision and site support mobility.'),
        ]
        self.set_font('Helvetica','B',8.3); self.set_fill_color(*NAVY); self.set_text_color(*WHITE)
        self.cell(58,7,'Equipment',border=1,fill=True)
        self.cell(18,7,'Qty',border=1,fill=True,align='C')
        self.cell(114,7,'Primary Use / Capability',border=1,fill=True,new_x='LMARGIN',new_y='NEXT')
        self.set_font('Helvetica','',7.9); self.set_text_color(*DARK); fill=False
        for a,b,c in rows:
            if self.get_y()>268:
                self.add_page()
                self.set_font('Helvetica','B',8.3); self.set_fill_color(*NAVY); self.set_text_color(*WHITE)
                self.cell(58,7,'Equipment',border=1,fill=True); self.cell(18,7,'Qty',border=1,fill=True,align='C')
                self.cell(114,7,'Primary Use / Capability',border=1,fill=True,new_x='LMARGIN',new_y='NEXT')
                self.set_font('Helvetica','',7.9); self.set_text_color(*DARK)
            y=self.get_y()
            def ch(w,t):
                words=str(t).split(); lines=1; cur=''
                for wd in words:
                    test=(cur+' '+wd).strip()
                    if self.get_string_width(test)>w-2 and cur: lines+=1; cur=wd
                    else: cur=test
                return max(6, lines*4.0+1.4)
            h=max(ch(58,a),ch(18,b),ch(114,c),7)
            self.set_fill_color(248,250,252) if fill else self.set_fill_color(255,255,255)
            self.rect(10,y,58,h,'DF'); self.rect(68,y,18,h,'DF'); self.rect(86,y,114,h,'DF')
            self.set_xy(10,y+1.0); self.multi_cell(58,4.0,safe(a))
            self.set_xy(68,y+1.0); self.multi_cell(18,4.0,safe(b),align='C')
            self.set_xy(86,y+1.0); self.multi_cell(114,4.0,safe(c))
            self.set_y(y+h); fill=not fill
        self.ln(2)

pdf=PDF('P','mm','A4')
pdf.set_auto_page_break(auto=True, margin=14)
pdf.set_margins(10,15,10)
pdf.set_title('Debashyaam Constructions & Keshari Solutions - Company Profile')
pdf.set_author('Debashyaam Constructions Private Limited')

# COVER
pdf.add_page()
pdf.set_fill_color(*NAVY); pdf.rect(0,0,210,92,'F')
pdf.set_fill_color(24,52,96); pdf.rect(136,0,74,92,'F')
pdf.set_fill_color(*GOLD); pdf.rect(0,92,210,3,'F')
logo=I('logo.jpg')
if logo:
    try: pdf.image(logo,x=12,y=11,w=34)
    except Exception: pass
pdf.set_xy(52,12); pdf.set_font('Helvetica','B',22); pdf.set_text_color(*WHITE)
pdf.multi_cell(145,9,safe('DEBASHYAAM CONSTRUCTIONS\nPRIVATE LIMITED'))
pdf.set_xy(52,38); pdf.set_font('Helvetica','',10.2); pdf.set_text_color(228,233,240)
pdf.cell(0,6,safe('In association with  |  KESHARI SOLUTIONS  |  U.S. ENTERPRISES (Legacy)'),new_x='LMARGIN',new_y='NEXT')
pdf.set_xy(52,48); pdf.set_font('Helvetica','B',9.2); pdf.set_text_color(255,218,120)
pdf.cell(0,6,safe('ENGINEERED FOUNDATIONS. LIMITLESS HORIZONS.'),new_x='LMARGIN',new_y='NEXT')
pdf.set_xy(52,57); pdf.set_font('Helvetica','',7.8); pdf.set_text_color(220,225,232)
pdf.cell(0,5,safe('Civil  |  Piling  |  Roads  |  Buildings  |  DG Sets  |  Electrical  |  Fire  |  CCTV'),new_x='LMARGIN',new_y='NEXT')
pdf.set_fill_color(255,255,255)
pdf.set_xy(52,66); pdf.set_font('Helvetica','B',8.8); pdf.set_text_color(*NAVY)
pdf.cell(76,7,safe('  Call/WhatsApp: +91 79784 94929  '),fill=True,new_x='LMARGIN',new_y='NEXT')
pdf.set_xy(52,75); pdf.set_font('Helvetica','',7.8); pdf.set_text_color(225,230,236)
pdf.cell(0,5,safe('Biplab Keshari Parida  |  debashyamconstruction@gmail.com'),new_x='LMARGIN',new_y='NEXT')

pdf.set_y(100); pdf.set_font('Helvetica','B',15); pdf.set_text_color(*NAVY)
pdf.cell(0,8,safe('CORPORATE CAPABILITY PROFILE'),align='C',new_x='LMARGIN',new_y='NEXT')
pdf.set_font('Helvetica','',9.0); pdf.set_text_color(*MUTED)
pdf.cell(0,5,safe('Construction, Foundation, Industrial Civil, Power Backup & MEP Services across Odisha'),align='C',new_x='LMARGIN',new_y='NEXT')

pdf.image_fit('hero-piling-site.jpg',10,113,124,66,'Indian site: rotary piling rig and reinforcement cage fabrication.')
pdf.image_fit('dg-kirloskar-3000kva.jpg',137,113,63,31,'Kirloskar 15-3000 kVA / substation')
pdf.image_fit('solar-street-light.jpg',137,148,63,31,'LED Solar Street Light / PV')

facts=[('CIN','U43299OD2025PTC051815'),('GSTIN / PAN','21AAMCD2723J1ZU / AAMCD2723J'),('Incorporated','19 Dec 2025 (MCA Odisha)'),('GST Effective','24 Dec 2025 (Regular)')]
x=10
for k,v in facts:
    pdf.set_fill_color(248,250,252); pdf.set_draw_color(*LINE); pdf.rect(x,183,46.25,14,'DF')
    pdf.set_xy(x+2,184.5); pdf.set_font('Helvetica','B',6.8); pdf.set_text_color(*GOLD); pdf.cell(42,3,safe(k))
    pdf.set_xy(x+2,188.5); pdf.set_font('Helvetica','',6.8); pdf.set_text_color(*DARK); pdf.multi_cell(42,3.2,safe(v))
    x+=47.75

pdf.set_y(201)
pdf.box('Who We Are',[
    'Debashyaam Constructions Private Limited is an Odisha-based construction and infrastructure company delivering piling, foundation, industrial civil, roads/drainage, boundary walls and building works.',
    'With Keshari Solutions (est. Aug 2015, Bhubaneswar) we execute 11 kV electrical, Kirloskar DG sets (15-3000 kVA), solar PV & street lights, fire safety and CCTV scopes - giving clients one coordinated team.',
    'Legacy civil strength: U.S. Enterprises (est. 12 Nov 2020, Paradip, Odisha; Prop. Somanath Nayak) is the group founding civil firm executed across IOCL, L&T, Adani Wilmar, IFFCO and Coromandel works.',
    'Primary contact: Biplab Keshari Parida | +91 79784 94929 | debashyamconstruction@gmail.com'
], fill=PALE, border=GOLD)

pdf.subhead('Core Capability Snapshot')
y=pdf.get_y(); cards=[
    ('Foundation & Piling','Rotary hydraulic piling, DMC, sheet piling, reinforcement and excavation support for demanding soil/site conditions.'),
    ('Civil Construction','RCC buildings, industrial sheds, roads, drains, paver work, boundary walls and site development.'),
    ('Power & Solar (Keshari)','Kirloskar DG sets only (15-3000 kVA CPCB IV+/Optiprime), LED solar street lights, rooftop/ground solar PV, 11 kV & fire.'),
]
for i,(t,tx) in enumerate(cards):
    bx=10+i*64
    pdf.set_fill_color(*LIGHT); pdf.set_draw_color(*LINE); pdf.rect(bx,y,61,27,'DF')
    pdf.set_fill_color(*NAVY); pdf.rect(bx,y,61,6.5,'F')
    pdf.set_xy(bx+2,y+1.2); pdf.set_font('Helvetica','B',8.2); pdf.set_text_color(*WHITE); pdf.cell(57,4,safe(t))
    pdf.set_xy(bx+2,y+8.5); pdf.set_font('Helvetica','',7.1); pdf.set_text_color(*DARK); pdf.multi_cell(57,3.6,safe(tx))
pdf.set_y(y+30)

# PAGE 2 (clean)
pdf.add_page()
pdf.section('01','COMPANY OVERVIEW','Built for real site execution - with equipment, supervision, and one accountable team.')
pdf.body('Debashyaam Constructions Private Limited handles foundation works, piling, industrial civil construction, roads, drainage, structural fabrication and project support with owned/arranged equipment and experienced supervision. Through Keshari Solutions (est. 2015), we also deliver electrical substations, Kirloskar CPCB IV+ & Optiprime DG sets (15-3000 kVA), solar PV/street lighting, fire safety, CCTV and building services.')
pdf.body('Through founding firm U.S. Enterprises (est. 2020) and group networks, our executed track record spans IOCL Paradip, L&T Construction (Jajpur), IFFCO Paradip, Adani Wilmar, Coromandel (PPL), KMV Projects Ltd, AM/NS India R&R Colony, ESSAR Projects, Simplex Infrastructures and Punj Lloyd.')

y0=pdf.get_y()
for i,(k,v) in enumerate([('7+','Years Group Legacy'),('22+','Major Projects'),('15+','Machinery Categories'),('50+','Skilled Team')]):
    x=10+i*48.5
    pdf.set_fill_color(*NAVY); pdf.rect(x,y0,45.5,14,'F')
    pdf.set_xy(x,y0+1.5); pdf.set_font('Helvetica','B',13); pdf.set_text_color(255,220,120); pdf.cell(45.5,5,k,align='C')
    pdf.set_xy(x,y0+7.2); pdf.set_font('Helvetica','',7.0); pdf.set_text_color(235,238,242); pdf.cell(45.5,4,safe(v),align='C')
pdf.set_y(y0+17)

pdf.subhead('Why Clients Choose Us')
pdf.checklist([
    'Single-point civil + foundation + MEP coordination',
    'Own/arranged machinery for faster mobilisation',
    'Experienced operators and practical site supervision',
    'Industrial/EPC site readiness and safety focus',
    'Clear communication and accountable delivery',
    'Kirloskar old-DG sell / buy-new upgrade support',
    'GST/CIN/office details ready for vendor onboarding',
    'Odisha-focused response across key districts',
])

pdf.two_col_boxes('Construction & Foundation',[
    'Rotary hydraulic piling & deep foundations',
    'Sheet piling (500 MT) & shoring support',
    'RCC buildings, industrial sheds & core-houses',
    'Roads, drains, culverts & site development',
    'Boundary wall, excavation & earthwork',
    'Equipment, transport & skilled manpower'
],'MEP, Solar & Kirloskar Power (Keshari)',[
    'Kirloskar DG sets only (15 to 3000 kVA)',
    'Old DG sell / buyback to higher Kirloskar kVA',
    'LED solar street lights, rooftop & ground solar PV',
    '11 kV / HT-LT electrical, transformers & SCADA',
    'Fire hydrant systems & Water/ABC/Foam/CO2 units',
    'CCTV, industrial/marine heaters & welding'
])

pdf.subhead('Board of Directors (Leadership)')
if pdf.get_y() > 235: pdf.add_page()
y_dir = pdf.get_y()
dirs = [
    ('director-biplab.jpg', 'Biplab Keshari Parida', 'Director  |  +91 79784 94929', 'Leads Debashyaam Constructions Pvt. Ltd. civil operations, tendering, and Keshari Solutions power/solar delivery.'),
    ('director-ullas.jpg', 'Ullas Chandra Barik', 'Director  |  +91 73258 42627', 'Directs site planning, execution mobilization and industrial contractor coordination across Odisha.'),
]
for i, (img_name, dname, drole, ddesc) in enumerate(dirs):
    bx = 10 + i * 97
    pdf.set_fill_color(*LIGHT); pdf.set_draw_color(*LINE); pdf.rect(bx, y_dir, 93, 30, 'DF')
    pdf.image_fit(img_name, bx + 2.5, y_dir + 2.5, 20, 25)
    pdf.set_xy(bx + 25, y_dir + 3.0); pdf.set_font('Helvetica', 'B', 9.0); pdf.set_text_color(*NAVY); pdf.cell(65, 4.5, safe(dname))
    pdf.set_xy(bx + 25, y_dir + 8.0); pdf.set_font('Helvetica', 'B', 7.3); pdf.set_text_color(*GOLD); pdf.cell(65, 3.8, safe(drole))
    pdf.set_xy(bx + 25, y_dir + 12.8); pdf.set_font('Helvetica', '', 7.0); pdf.set_text_color(*DARK); pdf.multi_cell(65, 3.5, safe(ddesc))
pdf.set_y(y_dir + 33)

pdf.subhead('Key Contact & Registration')
pdf.kv([
    ('Primary Contact','Biplab Keshari Parida  |  +91 79784 94929  |  debashyamconstruction@gmail.com'),
    ('Board of Directors','Biplab Keshari Parida (Director), Ullas Chandra Barik (Director)'),
    ('Registered Entity','Debashyaam Constructions Private Limited (CIN: U43299OD2025PTC051815 | PAN: AAMCD2723J | TAN: BBND04959D)'),
    ('GSTIN','21AAMCD2723J1ZU (Regular, effective 24 Dec 2025) | Keshari Solutions GSTIN: 21CEAPPO661J1ZS'),
    ('Turnover','Project-based; audited/legacy turnover figures available on formal vendor/commercial review'),
    ('Office','Ground Floor, Plot No. 91/1079, Lane-9, Samantarapur, Near Young Phoenix Public School, Mahavir Nagar, Bhubaneswar, Khordha, Odisha - 751002'),
    ('Operational Hubs','Kujanga, Balarampur (754141) | Udayabat, Sriram Nagar, Paradeep (754142) | Naharkanta & Sahid Nagar, Bhubaneswar'),
])

# Legal & Statutory Compliance section
pdf.add_page()
pdf.section('02A','LEGAL & STATUTORY COMPLIANCE','Incorporation, GST, work order evidence and statutory disclosures for vendor onboarding.')
pdf.kv([
    ('Company Name','Debashyaam Constructions Private Limited (Incorporated 19 Dec 2025)'),
    ('CIN / PAN / TAN','U43299OD2025PTC051815  |  PAN: AAMCD2723J  |  TAN: BBND04959D'),
    ('GSTIN (Debashyaam)','21AAMCD2723J1ZU (Regular taxpayer, effective 24 December 2025)'),
    ('Registered Office','Ground Floor, Plot No. 91/1079, Lane-9, Samantarapur, Near Young Phoenix Public School, Mahavir Nagar, Bhubaneswar, Khordha, Odisha - 751002'),
    ('Group GSTINs','U.S. Enterprises: 21BTBPN3333C1ZF (PAN: BTBPN3333C)  |  Keshari Solutions: 21CEAPPO661J1ZS'),
    ('Work Order Evidence','KMV Projects Ltd. (PO2500006061/6052/6320, WO2500001859); Pradeep Mining / AM/NS R&R Colony; BMC / IOCL TS WO-14'),
    ('Primary Contact','Biplab Keshari Parida  |  +91 79784 94929  |  debashyamconstruction@gmail.com'),
    ('Directors','Biplab Keshari Parida  |  Ullas Chandra Barik'),
    ('Group Network','Debashyaam Constructions Pvt. Ltd. | U.S. Enterprises (Legacy Civil, est. 2020) | Keshari Solutions (MEP, est. 2015)'),
])
pdf.body('All statutory documents (MCA Certificate of Incorporation, DIN Approval, GST REG-06 certificates, work orders, and financial statements) are available for verification during formal vendor onboarding or commercial discussion.', size=8.2)

# PAGE 3 - U.S. ENTERPRISES LEGACY
pdf.add_page()
pdf.section('02','U.S. ENTERPRISES LEGACY (OLD CONSTRUCTION FIRM)','Founding civil firm (est. 12 Nov 2020, Paradip) whose executed project track record and fleet strengthen Debashyaam Group.')
pdf.body('U.S. Enterprises (Proprietor: Somanath Nayak; RCM & Planning Head: Ullas Chandra Barik) is a Paradip, Odisha based civil execution firm registered on 12 November 2020 under the Government Registration Act. The firm executed major RCC/bitumen/paver road, building, refinery maintenance and residential colony projects across Paradip and Jajpur.')
pdf.two_col_boxes('U.S. Enterprises - Core Services',[
    'Bitumen road & maintenance works',
    'RCC road & paver road works / repairing',
    'Building works & maintenance',
    'Boundary wall & drainage works',
    'Manpower supply',
    'Rental of construction equipment (DG, Crane, Farana, Excavator)',
    'Project management services'
],'U.S. Enterprises - Profile Details',[
    'Firm: U.S. ENTERPRISES (PAN: BTBPN3333C)',
    'GSTIN: 21BTBPN3333C1ZF | Est: 12 Nov 2020',
    'Proprietor: Somanath Nayak',
    'Planning Head: Ullas Chandra Barik',
    'Address: 249, Patalipanka, Mahakalapada, Kendrapara - 754141',
    'Regd. Office: Udayabat, Sriram Nagar, Paradip - 754142',
    'Contact: 9938471028, 7325842627 | somanathnayak333@gmail.com'
])

pdf.subhead('Executed Work Track Record & Verified Orders (U.S. Enterprises)')
pdf.bullets([
    'IOCL Paradip: RCC Road Work (Rs. 82 Lakhs, Completed); Bitumen Road Work (Rs. 30 Lakhs, Completed); IOCL Refinery Maintenance Work (Rs. 72 Lakhs, Completed); Refinery Township Bitumen Road 227m via BMC (WO-14, Oct 2024).',
    'L&T Construction (Medical Project Jajpur): Building Work (Rs. 47 Lakhs, Completed); Adani Wilmar Paradip: Paver Road Work (Rs. 18 Lakhs, Completed); Coromandel PPL Paradip: Building Work (Rs. 32 Lakhs, Completed).',
    'IFFCO Paradip: RCC Road (Rs. 35 Lakhs, In Progress); KMV Projects Ltd: PO2500006061 (GSB), PO2500006052 (Stone Dust), PO2500006320 (Filling Sand) & WO2500001859 (IFFCO Paradip NMR); AM/NS India R&R Colony via Pradeep Mining (30 Dwelling Units & Cattle Sheds).',
], size=8.0)

pdf.subhead('Indian Project & Civil Site Visuals (Roads / G+4 Buildings / Piling)')
imgs=[
    ('odisha-highway-jajpur.jpg','Odisha State Highway corridor (Jajpur)'),
    ('g4-building-work.jpg','G+4 multi-storey RCC building work (India)'),
    ('kolkata-rcc-tower.jpg','Large RCC commercial building & gate (India)'),
    ('piling-rebar-yard.jpg','Foundation rebar cage yard (India)'),
    ('rcc-building-site.jpg','RCC building & transit mixer site (India)'),
    ('road-paver-works.jpg','Road laying & compaction execution (India)'),
]
y=pdf.get_y(); w=60; h=36; gap=5
for idx,(img,cap) in enumerate(imgs):
    row=idx//3; col=idx%3
    x=10+col*(w+gap); yy=y+row*(h+8)
    if yy > 230:
        pdf.add_page(); pdf.section('02B','PROJECT VISUALS (CONT.)','')
        y=pdf.get_y(); row=0; yy=y
    pdf.image_fit(img,x,yy,w,h,cap)
pdf.set_y(y+2*(h+8)+2)
pdf.set_font('Helvetica','I',7.0); pdf.set_text_color(95,95,95)
pdf.multi_cell(0,3.8,safe('Visual note: Verified Indian construction photographs and bespoke Indian site visuals illustrate our project categories; client-specific site inspection photos are shared during formal tender discussions.'))

# PAGE 4 - MACHINERY
pdf.add_page()
pdf.section('03','MACHINERY & EQUIPMENT','Declared fleet/resources available for construction, piling, transport and site support.')
pdf.equipment_table()
pdf.subhead('Visual Equipment Reference (Indian Fleet & Site Assets)')
items=[
    ('equip-piling-rig.jpg','Piling rig (HR 130 class)'),('equip-excavator.jpg','Hitachi excavator (India)'),('equip-crane.jpg','Crane / lifting (India)'),
    ('equip-tipper.jpg','Ashok Leyland Hyva tipper'),('equip-sheet-piles.jpg','Sheet piles & shoring'),('equip-vibrator.jpg','Concrete needle vibrator'),
    ('equip-water-pump.jpg','Dewatering pump (India)'),('equip-welding2.jpg','Arc welding setup (India)'),('equip-dg-real.jpg','Kirloskar Green DG set (India)'),
]
y=pdf.get_y(); cell_w=60; cell_h=34; gap=5
for idx,(img,cap) in enumerate(items):
    row=idx//3; col=idx%3
    x=10+col*(cell_w+gap); yy=y+row*(cell_h+8)
    pdf.image_fit(img,x,yy,cell_w,cell_h,cap)
pdf.set_y(y+3*(cell_h+8)+2)

# PAGE 5 - EQUIPMENT CATALOG
pdf.add_page()
pdf.section('04','COMPLETE EQUIPMENT PHOTO CATALOG','Every listed fleet category illustrated with verified Indian photos and Indian site visuals.')
catalog=[
    ('equip-soilmec-rig.jpg','Soilmec / SR 40 Rotary Rig','Deep geotechnical piling (India site visual)'),
    ('equip-jcb-india.jpg','JCB Backhoe Loader','Excavation & utility work (India photo)'),
    ('equip-bolero.jpg','Mahindra Bolero Pik-Up / Camper','Qty: 3 | Crew & site logistics (India photo)'),
    ('equip-roller.jpg','L&T 752 Road Roller','Compaction & subgrade (India photo)'),
    ('equip-concrete-pump.jpg','Schwing Stetter Boom Placer','Concrete placement (India photo)'),
    ('equip-tractor-trailer.jpg','Ashok Leyland Tractor-Trailer','Qty: 5 | Heavy fleet transport (India photo)'),
    ('dg-kirloskar-250kva.jpg','Kirloskar CPCB IV+ DG (82.5-250 kVA)','Kirloskar Green backup (Odisha site visual)'),
    ('dg-kirloskar-625kva.jpg','Kirloskar Heavy DG (320-750 kVA)','Continuous plant backup (India site visual)'),
    ('dg-kirloskar-optiprime-catalog.jpg','Kirloskar Optiprime (1010-3000 kVA)','High-kVA synchronized plant (India site visual)'),
    ('solar-street-light-catalog.jpg','LED Solar Street Lighting','Highways & campus roads (India site visual)'),
    ('solar-rooftop-india.jpg','Rooftop Solar PV Systems','Commercial & residential (India photo)'),
    ('solar-plant-india.jpg','Ground-Mounted Solar Plant','Utility & industrial solar EPC (India photo)'),
    ('substation-india-real.jpg','11 kV / 33 kV Substation Yard','HT/LT electrical setup (India photo)'),
    ('fire-hydrant-india.jpg','Fire Hydrant & Pump Setup','Fixed fire protection (India photo)'),
    ('piling-dmc-india.jpg','DMC Tripod Piling Setup','Difficult ground foundation (India photo)'),
]
cur_y=pdf.get_y(); col=0; cw=60; ch=30; gapx=5; row_h=43
for idx,(img,title,sub) in enumerate(catalog):
    if col==0 and cur_y+row_h>272:
        pdf.add_page()
        pdf.section('04','COMPLETE EQUIPMENT PHOTO CATALOG (CONT.)','')
        cur_y=pdf.get_y()
    x=10+col*(cw+gapx)
    pdf.image_fit(img,x,cur_y,cw,ch)
    pdf.set_xy(x,cur_y+ch+1)
    pdf.set_font('Helvetica','B',6.8); pdf.set_text_color(*NAVY)
    pdf.multi_cell(cw,3.2,safe(title),align='C')
    pdf.set_x(x)
    pdf.set_font('Helvetica','',5.9); pdf.set_text_color(100,100,100)
    pdf.multi_cell(cw,2.8,safe(sub),align='C')
    col+=1
    if col>=3:
        col=0; cur_y += row_h
if col!=0: cur_y += row_h
pdf.set_y(cur_y+1)

# PAGE 5B - GST & WORK ORDERS
pdf.add_page()
pdf.section('05','GST REGISTRATION & WORK ORDER EVIDENCE','Statutory registration documents and representative work order references.')
pdf.subhead('Official Statutory Registration Certificates')
docs=[
    ('doc-gst-reg06.jpg','Form GST REG-06 (GSTIN: 21AAMCD2723J1ZU)'),
    ('doc-mca-incorp.jpg','MCA Certificate of Incorporation (CIN: U43299OD2025PTC051815)'),
]
y=pdf.get_y(); w=68; h=92; gap=14
for idx,(img,cap) in enumerate(docs):
    x=28+idx*(w+gap)
    pdf.set_draw_color(*LINE); pdf.rect(x-1,y-1,w+2,h+2,'D')
    pdf.image_fit(img,x,y,w,h,cap)
pdf.set_y(y+h+10)

pdf.subhead('U.S. Enterprises - Work Order / PO Evidence')
pdf.bullets([
    'KMV Projects Ltd. Purchase Orders: PO2500006061 (17-Sep-2025, GSB), PO2500006052 (16-Sep-2025, Stone Dust), PO2500006320 (23-Sep-2025, Filling Sand) & WO2500001859 (IFFCO Paradip).',
    'Pradeep Mining & Constructions Pvt. Ltd. (AM/NS India R&R Colony, Paradeep): WO/PMC/USE/AMNS/R&R Colony/25-26/06 for 30 dwelling units & cattle sheds.',
    'Bhagaban Mohapatra Constructions & Engineers Pvt. Ltd. (IOCL Refinery Township): BMC/PDP/IOCL TS/WO-14 dated 01-Oct-2024 for bitumen road & infrastructure work.',
], size=8.2)

pdf.subhead('Work Company Logos & References')
pdf.body('Client credentials span IOCL Paradip, L&T Construction, IFFCO, Adani Wilmar, Coromandel (PPL), ESSAR Projects, Simplex Infrastructures, Punj Lloyd, KMV Projects and NALCO-related infrastructure corridors in Odisha.')

# PAGE 6
pdf.add_page()
pdf.section('06','PROJECT EXPERIENCE, SOLAR & KIRLOSKAR DG','Selected work areas, solar systems and Keshari Solutions Kirloskar DG offer.')
pdf.subhead('Selected / Representative Work Areas')
pdf.bullets([
    'Industrial and infrastructure support works around Paradeep/IOCL-area and Odisha project corridors.',
    'Piling/foundation works for structures requiring deep foundation and difficult soil handling.',
    'RCC building, R&R colony, core-house, road, drain and external development works.',
    'Kirloskar CPCB IV+ / Optiprime DG sets (15-3000 kVA), solar PV, LED solar street lighting & 11 kV substation work.',
    'Equipment deployment and transport for excavation, lifting, sheet piling and material movement.',
])
pdf.subhead('Solar, Kirloskar DG & Project Visuals')
imgs=[
    ('solar-street-highway-dusk.jpg','LED solar street lighting corridor (India)'),
    ('solar-industrial-shed-pv.jpg','Industrial rooftop solar PV plant (India)'),
    ('dg-kirloskar-small-15kva.jpg','Kirloskar Green DG 15-62.5 kVA (India)'),
    ('dg-kirloskar-mid-125kva.jpg','Kirloskar DG 82.5-250 kVA (India)'),
    ('dg-kirloskar-twin-1500kva.jpg','Kirloskar Optiprime 1010-3000 kVA bay'),
    ('substation-transformer-11kv.jpg','33 kV / 11 kV transformer yard (India)'),
]
y=pdf.get_y(); w=60; h=36; gap=5
for idx,(img,cap) in enumerate(imgs):
    row=idx//3; col=idx%3
    x=10+col*(w+gap); yy=y+row*(h+8)
    pdf.image_fit(img,x,yy,w,h,cap)
pdf.set_y(y+2*(h+8)+2)

pdf.box('Kirloskar DG Supply (15-3000 kVA) / Old DG Buy-Back / Upgrade',[
    'Exclusive supply, installation, commissioning and service support for Kirloskar Green CPCB IV+ & Optiprime DG sets (15 kVA to 3000 kVA).',
    'Sell your old DG and upgrade to a higher-capacity Kirloskar DG set after physical inspection and site load assessment.',
    'Support includes site load check, recommendation, transport/installation coordination, AMF/synchronization as required, and after-sales service.',
    'Buyback value, warranty, GST, transport, installation scope and payment schedule are confirmed only in the final written quotation/work order.'
], fill=(250,248,242), border=GOLD)

# PAGE 7
pdf.add_page()
pdf.section('07','COMMERCIAL PROCESS & CONTACT','Quick response for site visits, quotations and DG upgrade enquiries.')
pdf.two_col_boxes('How to Start a Project',[
    'Share project location, scope and timeline.',
    'Send drawings/BOQ/photos if available.',
    'We suggest method, equipment and execution plan.',
    'Receive quotation with scope and assumptions.',
    'Mobilise after confirmation and work order.'
],'DG Upgrade Enquiry - Send This',[
    'Current DG make/model/kVA/year.',
    'Running hours and condition.',
    'Ownership documents available (yes/no).',
    'Site location and required new kVA/load.',
    'Contact person and phone number.',
    'Photos/videos of DG (optional, helpful).'
])

pdf.box('Contact for Quotation / Site Visit',[
    'Biplab Keshari Parida  |  Phone/WhatsApp: +91 79784 94929  |  Somanath Nayak: +91 99384 71028  |  Ullas Chandra Barik: +91 73258 42627',
    'Email: debashyamconstruction@gmail.com  |  kesharisolutions91@gmail.com  |  somanathnayak333@gmail.com',
    'Office: Ground Floor, Plot No. 91/1079, Lane-9, Samantarapur, Near Young Phoenix Public School, Mahavir Nagar, Bhubaneswar, Khordha, Odisha - 751002',
    'Operational Hubs: Kujanga, Balarampur (754141) | Udayabat, Sriram Nagar, Paradeep (754142) | Naharkanta & Sahid Nagar, Bhubaneswar'
], fill=(244,248,252), border=NAVY)

pdf.subhead('Important Notes')
pdf.bullets([
    'This profile is for general capability presentation. Final scope, rates, taxes, warranty and timelines are governed by written quotation/work order.',
    'Equipment availability is subject to project schedule and prior deployment.',
    'All photography and equipment visuals reflect verified Indian machinery and Indian site setups; exact unit serials and live site photos are shared during tender discussion.',
    'Client/project references are shared for experience context; detailed documents can be provided on request where appropriate.'
], size=8.1)

pdf.ln(2)
pdf.set_fill_color(*NAVY); pdf.rect(10,pdf.get_y(),190,28,'F')
pdf.set_fill_color(*GOLD); pdf.rect(10,pdf.get_y(),2.2,28,'F')
pdf.set_xy(14,pdf.get_y()+4)
pdf.set_font('Helvetica','B',13); pdf.set_text_color(*WHITE)
pdf.cell(0,6,safe("Ready to discuss your project or DG upgrade?"),new_x='LMARGIN',new_y='NEXT')
pdf.set_x(14); pdf.set_font('Helvetica','B',9.5); pdf.set_text_color(255,220,120)
pdf.cell(0,5,safe('Call/WhatsApp: +91 79784 94929  |  Biplab Keshari Parida'),new_x='LMARGIN',new_y='NEXT')
pdf.set_x(14); pdf.set_font('Helvetica','',8.2); pdf.set_text_color(220,226,234)
pdf.cell(0,5,safe('debashyamconstruction@gmail.com  |  Bhubaneswar, Odisha'))

pdf.output(str(OUT))
shutil.copyfile(OUT, DOCS/OUT.name)
print('written', OUT, OUT.stat().st_size)
