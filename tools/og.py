#!/usr/bin/env python3
# Pembuat gambar preview tautan (Open Graph / X card) per tulisan, 1200x630.
# Dipakai oleh blog.build(): satu gambar unik per judul -> assets/og/<sidik>.png
# Aman bila gagal: bila Pillow tidak ada / error, build memakai assets/og-image.png (gambar umum).
import os,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,".."))
W,H=1200,630
DESAIN="v3"  # naikkan bila tampilan diubah -> semua gambar dibuat ulang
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
GELAP,HIJAU,ORANYE,MUDA=(7,48,37),(15,92,72),(228,80,26),(190,214,205)
def _g(d,cx,cy,r,w,putih,oranye):
    """Huruf G logo (sama dengan assets/favicon.svg): busur putih + garis oranye, ujung membulat."""
    from math import cos,sin,radians
    d.arc((cx-r-w/2,cy-r-w/2,cx+r+w/2,cy+r+w/2),0,330,fill=putih,width=int(w))
    titik=lambda x,y,c: d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c)
    titik(cx+r*cos(radians(330)),cy+r*sin(radians(330)),putih)
    d.line((cx,cy,cx+r,cy),fill=oranye,width=int(w)); titik(cx,cy,oranye); titik(cx+r,cy,oranye)
def _latar():
    """Latar gradasi + cincin G samar di kanan, lalu logo dan nama merek di kiri atas. Digambar 2x agar tepi halus."""
    from PIL import Image,ImageDraw
    a=Image.new("RGB",(2,2)); a.putdata([GELAP,(10,66,51),(10,66,51),(17,98,76)])
    img=a.resize((W*2,H*2),Image.BILINEAR).convert("RGBA")
    lap=Image.new("RGBA",img.size,(0,0,0,0)); _g(ImageDraw.Draw(lap),2220,930,470,170,(255,255,255,13),(255,255,255,13))
    img.alpha_composite(lap); d=ImageDraw.Draw(img)
    d.rounded_rectangle((144,112,288,256),radius=34,fill=HIJAU,outline=(60,128,108),width=3)
    _g(d,216,184,38,18,(255,255,255),ORANYE)
    f=_font("Poppins-Bold.ttf",68); x=320
    for t,c in (("GoWith",(255,255,255)),("DME",(255,112,60))):
        d.text((x,184),t,font=f,fill=c,anchor="lm"); x+=d.textlength(t,font=f)
    return img,d,x
def _simpan(img,dest):
    from PIL import Image
    os.makedirs(os.path.dirname(dest) or ".",exist_ok=True)
    img.convert("RGB").resize((W,H),Image.LANCZOS).quantize(128,dither=Image.NONE).save(dest,"PNG",optimize=True); return True  # 128 warna: ~3x lebih kecil, gradasi tetap halus
def _alamat(d,teks):
    f=_font("Poppins-Medium.ttf",46); d.text((W*2-144,184),teks,font=f,fill=MUDA,anchor="rm")
def umum(dest,baris,sub,alamat):
    """Gambar bawaan situs (beranda dan halaman tanpa gambar sendiri). Pojok kiri bawah kosong: tertutup label judul di X."""
    img,d,_=_latar(); _alamat(d,alamat)
    f=_font("Poppins-Bold.ttf",148); y=370
    for ln in baris: d.text((140,y),ln,font=f,fill=(255,255,255)); y+=182
    d.rounded_rectangle((144,y+48,304,y+64),radius=8,fill=ORANYE)
    d.text((144,y+112),sub,font=_font("Poppins-Medium.ttf",54),fill=MUDA)
    return _simpan(img,dest)
def buat(title,kategori,dest):
    """Tulis PNG ke dest. Mengembalikan True bila berhasil."""
    img,d,x=_latar(); _alamat(d,"blog.gowithdme.com")
    kf=_font("Poppins-Bold.ttf",44); kt=kategori.upper(); kw=d.textlength(kt,font=kf)+80
    d.rounded_rectangle((144,350,144+kw,446),radius=48,fill=ORANYE)
    d.text((184,398),kt,font=kf,fill=(255,255,255),anchor="lm")
    maxw=W*2-288
    for size in (136,124,112,100,92):
        f=_font("Poppins-Bold.ttf",size); lines=_wrap(d,title,f,maxw)
        if len(lines)<=3 and len(lines)*int(size*1.22)<=510: break
    else:
        if len(lines)>4:
            lines=lines[:4]
            while d.textlength(lines[-1]+"…",font=f)>maxw and " " in lines[-1]: lines[-1]=lines[-1].rsplit(" ",1)[0]
            lines[-1]+="…"
    lh=int(f.size*1.22); y=490
    for ln in lines: d.text((140,y),ln,font=f,fill=(255,255,255)); y+=lh
    return _simpan(img,dest)
