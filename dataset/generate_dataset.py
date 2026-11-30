from pathlib import Path
from datetime import date, timedelta
import json, random, subprocess
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).parent
PDF = ROOT / 'pdf'; PNG = ROOT / 'png'; GT = ROOT / 'ground_truth'
for d in (PDF, PNG, GT): d.mkdir(exist_ok=True)
random.seed(20261128)
TOTAL_PO = 200
vendors = ['PT Nusantara Teknologi','CV Sumber Makmur','PT Cipta Sarana Abadi','UD Berkah Jaya','PT Mitra Solusi Digital','CV Karya Mandiri']
products = [('Laptop bisnis 14 inci', 'unit', 12500000), ('Kertas A4 80 gsm', 'rim', 65000), ('Tinta printer hitam', 'botol', 185000), ('Kursi kerja ergonomis', 'unit', 1850000), ('Kabel HDMI 2 meter', 'unit', 85000), ('Router jaringan dual band', 'unit', 725000), ('Lemari arsip besi', 'unit', 2350000), ('Map folder biru', 'pak', 45000), ('Monitor LED 24 inci', 'unit', 2150000), ('Meja kerja modular', 'unit', 2750000)]
layouts = [
    {'name':'header-kiri-bergaris','align':TA_LEFT,'grid':True,'ppn':True,'font':'Helvetica'},
    {'name':'header-kanan-tanpa-garis','align':TA_RIGHT,'grid':False,'ppn':False,'font':'Helvetica'},
    {'name':'header-tengah-serif','align':TA_CENTER,'grid':True,'ppn':True,'font':'Times-Roman'},
    {'name':'banner-tipis','align':TA_LEFT,'grid':True,'ppn':True,'font':'Helvetica'},
    {'name':'dua-kolom-mono','align':TA_LEFT,'grid':False,'ppn':False,'font':'Courier'},
]
def rupiah(n): return 'Rp {:,.0f}'.format(n).replace(',', '.')
def make_po(i):
    layout = layouts[i % 5]; po_no = f'PO-2026-{i+1:04d}'; po_date = date(2026,1,5)+timedelta(days=i*3); delivery=po_date+timedelta(days=14+(i%5))
    vendor=vendors[i%len(vendors)]; count=2+(i%4); items=[]
    for j in range(count):
        name, unit, price = products[(i+j*2)%len(products)]; qty=1+(i+j)%8; sub=qty*price; items.append({'nama_barang':name,'qty':qty,'satuan':unit,'harga_satuan':price,'subtotal':sub})
    subtotal=sum(x['subtotal'] for x in items); has_ppn=layout['ppn']; ppn=round(subtotal*0.11) if has_ppn else 0; total=subtotal+ppn; noise = {'blur': i%7==0, 'rotasi_derajat': (-1.5 if i%11==0 else 1.2 if i%13==0 else 0), 'kontras_rendah': i%9==0}
    data={'no_po':po_no,'tanggal_po':po_date.isoformat(),'vendor':vendor,'vendor_alamat':f'Jl. Contoh No. {10+i}, Jakarta','termin_pembayaran':'30 hari setelah invoice' if i%3 else '50% di muka, 50% setelah pengiriman','tanggal_pengiriman':delivery.isoformat(),'subtotal':subtotal,'ppn':ppn,'total':total,'status':'uploaded','layout':layout['name'],'noise':noise,'items':items}
    styles=getSampleStyleSheet(); base=ParagraphStyle('base', parent=styles['Normal'], fontName=layout['font'], fontSize=9, leading=12); title=ParagraphStyle('title', parent=base, fontSize=15, leading=18, alignment=layout['align'], textColor=colors.HexColor('#153a5b')); small=ParagraphStyle('small', parent=base, fontSize=8, leading=10)
    doc=SimpleDocTemplate(str(PDF/f'{po_no}.pdf'), pagesize=A4, rightMargin=16*mm,leftMargin=16*mm,topMargin=14*mm,bottomMargin=14*mm); story=[]
    if layout['name']=='banner-tipis': story.append(Table([[Paragraph('<b>PURCHASE ORDER</b>', title)]], colWidths=[178*mm], style=TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#dceaf5')),('BOX',(0,0),(-1,-1),0.8,colors.HexColor('#5e88a8')),('LEFTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)])))
    else: story.append(Paragraph('PURCHASE ORDER', title))
    story += [Spacer(1,5*mm), Paragraph(f'<b>{po_no}</b>', base), Spacer(1,2*mm)]
    info=[[Paragraph(f'<b>Vendor</b><br/>{vendor}<br/>{data["vendor_alamat"]}',small), Paragraph(f'<b>Tanggal PO</b><br/>{po_date.strftime("%d-%m-%Y")}<br/><br/><b>Pengiriman</b><br/>{delivery.strftime("%d-%m-%Y")}',small)], [Paragraph(f'<b>Termin pembayaran</b><br/>{data["termin_pembayaran"]}',small), Paragraph('<b>Mata uang</b><br/>Rupiah (IDR)',small)]]
    t=Table(info,colWidths=[104*mm,74*mm]); t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BOX',(0,0),(-1,-1),0.4,colors.HexColor('#b8c4cf')),('INNERGRID',(0,0),(-1,-1),0.25,colors.HexColor('#d6dde3')),('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#f5f8fa')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)])); story += [t,Spacer(1,5*mm)]
    rows=[[Paragraph('<b>No</b>',small),Paragraph('<b>Nama barang</b>',small),Paragraph('<b>Qty</b>',small),Paragraph('<b>Satuan</b>',small),Paragraph('<b>Harga satuan</b>',small),Paragraph('<b>Subtotal</b>',small)]]
    for k,x in enumerate(items,1): rows.append([str(k),Paragraph(x['nama_barang'],small),str(x['qty']),x['satuan'],rupiah(x['harga_satuan']),rupiah(x['subtotal'])])
    table=Table(rows,colWidths=[10*mm,67*mm,15*mm,20*mm,32*mm,34*mm]); st=[('FONTNAME',(0,0),(-1,-1),layout['font']),('FONTSIZE',(0,0),(-1,-1),8),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#244c68')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ALIGN',(0,0),(0,-1),'CENTER'),('ALIGN',(2,1),(2,-1),'RIGHT'),('ALIGN',(4,1),(-1,-1),'RIGHT'),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]
    if layout['grid']: st += [('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#aebdca'))]
    else: st += [('LINEBELOW',(0,0),(-1,0),0.8,colors.HexColor('#244c68')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8fa')])]
    table.setStyle(TableStyle(st)); story += [table,Spacer(1,4*mm)]
    sums=[['Subtotal',rupiah(subtotal)]]
    if has_ppn: sums.append(['PPN 11%',rupiah(ppn)])
    sums.append(['TOTAL',rupiah(total)]); summary=Table(sums,colWidths=[50*mm,45*mm],hAlign='RIGHT'); summary.setStyle(TableStyle([('ALIGN',(1,0),(-1,-1),'RIGHT'),('FONTNAME',(0,0),(-1,-1),layout['font']),('FONTSIZE',(0,0),(-1,-1),9),('LINEABOVE',(0,-1),(-1,-1),1.1,colors.HexColor('#244c68')),('FONTNAME',(0,-1),(-1,-1),'Helvetica-Bold'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)])); story += [summary,Spacer(1,13*mm),Paragraph('Disiapkan oleh,                              Disetujui oleh,',small),Spacer(1,13*mm),Paragraph('(________________)                          (________________)',small)]
    doc.build(story)
    subprocess.run(['pdftoppm','-png','-f','1','-singlefile','-r','150',str(PDF/f'{po_no}.pdf'),str(PNG/f'{po_no}')],check=True,stdout=subprocess.DEVNULL)
    img=Image.open(PNG/f'{po_no}.png').convert('RGB')
    if noise['blur']: img=img.filter(ImageFilter.GaussianBlur(radius=0.65))
    if noise['kontras_rendah']: img=ImageEnhance.Contrast(img).enhance(0.72)
    if noise['rotasi_derajat']: img=img.rotate(noise['rotasi_derajat'], expand=True, fillcolor='white')
    img.save(PNG/f'{po_no}.png', optimize=True)
    (GT/f'{po_no}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for i in range(TOTAL_PO): make_po(i)
print(f'Generated {TOTAL_PO} PO PDFs, PNGs, and ground truth JSON files.')
