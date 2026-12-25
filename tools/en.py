# Halaman versi Inggris: /en/<kategori>/<alamat>.html. Sumber terjemahan: data/en/ (dibuat tools/terjemah.py).
import os,re,json,hashlib
TAG="en"  # tag di Panel Admin yang meminta versi Inggris (tidak ditampilkan sebagai topik)
CAT={"berita":"News","opini":"Opinion & Stories","gaya-hidup":"Lifestyle","hiburan":"Entertainment","wisata":"Travel","teknologi":"Technology",
     "tips":"Tips & Guides","panduan-konser":"Concert Guides","tips-gunung":"Hiking Tips","review":"Reviews","komunitas":"Community"}
MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

def minta(x): return any(str(t).strip().lower()==TAG for t in x.get("tags") or [])
def inggris(body):
    w=re.findall(r"[a-z]+",re.sub(r"<[^>]+>|https?://\S+"," ",body).lower())
    en=sum(k in ("the","and","of","is","to","with","that","for") for k in w)
    idn=sum(k in ("yang","dan","di","ini","itu","untuk","dengan","dari") for k in w)
    return en>5 and en>2*idn
def berkas(root,x): return f'{root}/data/en/{x["category"]}__{x["slug"]}.json'
def baca(root,x):
    try: return json.load(open(berkas(root,x),encoding="utf-8"))
    except (OSError,ValueError): return {}
def sidik(x): return hashlib.sha1(json.dumps([x["title"],x["body"],x.get("description") or ""]).encode()).hexdigest()
def tanpa_kata_kunci(body):
    return re.sub(r"\s*(?:<p>\s*)?(?:<(?:em|i)>\s*|\*\*)?Kata kunci\s*:[^\n<]*(?:</(?:em|i)>\s*)?(?:</p>)?\s*$","",body,flags=re.I)

def hreflang(canon_id,canon_en):
    return "".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l,u in (("id",canon_id),("en",canon_en),("x-default",canon_id)))

def halaman(BL,x,t,BASE,counts):
    p="../../"; k=x["category"]; canon=x["_en"]
    y={"title":t["title"],"body":t["body"],"is_html":x.get("is_html")}
    h=BL.add_ids(BL.render(y,BASE)); ex=(t.get("description") or "").strip()[:200] or BL.excerpt(h); m=BL.mins(h)
    d=BL.pdate(x.get("published_at")); tgl=f"{d.day} {MON[d.month-1]} {d.year}" if d else ""
    ld=BL.ldj({"@context":"https://schema.org","@type":"BlogPosting","headline":t["title"],"description":ex,"inLanguage":"en","url":canon,
               "mainEntityOfPage":canon,"datePublished":x.get("published_at"),"dateModified":x.get("updated_at") or x.get("published_at"),
               "image":x.get("_og") or f"{BASE}/assets/og-image.png?v=2","translationOfWork":{"@type":"BlogPosting","url":x["_canon"]},
               "author":{"@type":"Organization","name":"GoWithDME"}})
    head=BL.head(p,f'{t["title"]} – Blog GoWithDME',ex,canon,BASE,hreflang(x["_canon"],canon)+ld,"article",x.get("_og"),lang="en")
    shr="".join(f'<a class="bl-sb bl-sb-{c}" target="_blank" rel="noopener noreferrer" href="{BL.esc(u)}">{n}</a>' for n,u,c in BL.sharelinks(canon,t["title"]))
    return (head+BL.top(p,k,counts,False)+
      f'<main class="wrap bl-main bl-art-wrap"><div class="bl-grid bl-grid-a">'
      f'<article class="bl-art bl-c-{k}" id="blArt" data-k="{k}/{x["slug"]}" data-title="{BL.esc(t["title"])}" data-url="{BL.esc(canon)}">'
      f'<nav class="bl-bc" aria-label="Breadcrumb"><a href="{p}">Blog</a><span>›</span><span>{BL.esc(CAT[k])}</span></nav>'
      f'<h1>{BL.esc(t["title"])}</h1><p><a href="{p}{k}/{x["slug"]}" hreflang="id">Baca dalam bahasa Indonesia</a></p>'
      f'<p class="bl-muted">{tgl} · {m} min read</p>'
      f'<div class="bl-share" role="group" aria-label="Share">{shr}<button type="button" class="bl-sb bl-sb-cp" data-copy>Copy link</button></div>'
      f'{BL.cover_fig(dict(x,title=t["title"],_html=h))}<div class="bl-body" id="blBody">{BL.inject_ad(h).replace(chr(62)+"Iklan</small>",">Advertisement</small>")}</div>{BL.srcbox(x).replace("Sumber rujukan:","Source:")}'
      f'<section class="bl-rel" hidden></section></article></div></main>'+BL.foot(p))
