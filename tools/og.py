#!/usr/bin/env python3
# Pembuat gambar preview tautan (Open Graph / X card) per tulisan, 1200x630.
# Dipakai oleh blog.build(): satu gambar unik per judul -> assets/og/<sidik>.png
# Aman bila gagal: bila Pillow tidak ada / error, build memakai assets/og-image.png (gambar umum).
import os,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,".."))
W,H=1200,630
DESAIN="v1"  # naikkan bila tampilan diubah -> semua gambar dibuat ulang
def _font(name,size):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(HERE,"fonts",name),size)
def nama(title,kategori):
    return hashlib.md5(f"{DESAIN}|{kategori}|{title}".encode("utf-8")).hexdigest()[:12]
def _wrap(d,text,font,maxw):
    out=[];cur=""
    for w in text.split():
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw or not cur: cur=t
        else: out.append(cur);cur=w
    if cur: out.append(cur)
    return out
def buat(title,kategori,dest):
    """Tulis PNG ke dest. Mengembalikan True bila berhasil."""
    from PIL import Image,ImageDraw
    img=Image.new("RGB",(W,H),"#0E5A46"); px=img.load()
    # gradasi hijau (sama nuansanya dengan og-image umum): kiri-atas gelap -> kanan-bawah sedikit lebih terang
    for y in range(H):
        for x in range(0,W):
            t=(x/W*0.45+y/H*0.55)
            px[x,y]=(int(8+t*8),int(66+t*34),int(52+t*24))
    d=ImageDraw.Draw(img,"RGBA")
    # pin lokasi samar (ciri GWM) di kanan
    d.arc((860,70,1130,340),160,380,fill=(255,255,255,40),width=5)
    d.line([(868,251),(995,560),(1122,251)],fill=(255,255,255,40),width=5,joint="curve")
    # logo + nama blog
    try:
        lg=Image.open(os.path.join(ROOT,"assets","icon-192.png")).convert("RGBA").resize((76,76))
        img.paste(lg,(64,56),lg)
    except Exception: pass
    d.text((158,62),"GWM Blog",font=_font("Poppins-Bold.ttf",30),fill="#FFFFFF")
    d.text((158,102),"GOWITHDME",font=_font("Poppins-Medium.ttf",18),fill=(255,255,255,170))
    # pil kategori (oranye)
    kf=_font("Poppins-Bold.ttf",24); kt=kategori.upper()
    kw=int(d.textlength(kt,font=kf))+44
    d.rounded_rectangle((64,176,64+kw,226),radius=25,fill="#F5A623")
    d.text((64+22,181),kt,font=kf,fill="#0B3D31")
    # judul: sebesar mungkin, maks 4 baris, area y 250-505 (bawah dibiarkan kosong untuk label judul X di kiri-bawah)
    maxw=1072; lines=[]
    for size in (68,62,56,52,48,44):
        f=_font("Poppins-Bold.ttf",size); lines=_wrap(d,title,f,maxw)
        if len(lines)*int(size*1.22)<=255 and len(lines)<=4: break
    else:
        f=_font("Poppins-Bold.ttf",44); lines=_wrap(d,title,f,maxw)[:4]
        while d.textlength(lines[-1]+"…",font=f)>maxw: lines[-1]=lines[-1].rsplit(" ",1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1]+="…"
    lh=int(f.size*1.22); y=248
    for ln in lines: d.text((64,y),ln,font=f,fill="#FFFFFF"); y+=lh
    d.rectangle((64,y+22,64+90,y+28),fill="#F5A623")
    # alamat di kanan-bawah
    af=_font("Poppins-Medium.ttf",26); at="blog.gowithdme.com"
    d.text((W-64-d.textlength(at,font=af),H-70),at,font=af,fill="#F5A623")
    os.makedirs(os.path.dirname(dest),exist_ok=True)
    img.save(dest,"PNG",optimize=True); return True
