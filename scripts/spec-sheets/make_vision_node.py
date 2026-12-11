#!/usr/bin/env python3
"""Genera la ficha técnica PDF del Vision Node a partir de la tarjeta en index.html.
Uso: python3 scripts/spec-sheets/make_vision_node.py  (requiere google-chrome)"""
import re, html, subprocess, pathlib, base64
root = pathlib.Path(__file__).resolve().parents[2]
s = (root/'index.html').read_text()
card = re.search(r'<article class="robot-offer vision-node".*?</article>', s, re.S).group(0)
def pairs(tag, txt):
    out=[]
    for m in re.finditer(r'<%s(?: data-en="([^"]*)")?>(.*?)</%s>'%(tag,tag), txt, re.S):
        es=html.unescape(m.group(2)); en=html.unescape(m.group(1)) if m.group(1) else es
        out.append((es,en))
    return out
desc = re.search(r'<p data-en="([^"]*)">(Placa[^<]*)</p>', card)
excl = re.search(r'<p class="vn-exclusive" data-en="([^"]*)">([^<]*)</p>', card)
model = re.search(r'<p class="vn-model" data-en="([^"]*)">([^<]*)</p>', card)
lis = pairs('li', card); dts = pairs('dt', card); dds = pairs('dd', card)
assert len(dts)==len(dds)==11 and len(lis)==5
from PIL import Image
import io
def b64(p, w, fmt='JPEG', bg=(0xED,0xF2,0xF7)):
    im=Image.open(root/p).convert('RGBA'); im.thumbnail((w,w),Image.LANCZOS)
    if fmt=='JPEG':
        base=Image.new('RGBA',im.size,bg+(255,)); base.alpha_composite(im); im=base.convert('RGB')
    buf=io.BytesIO(); im.save(buf,fmt,quality=86,optimize=True)
    return f'data:image/{fmt.lower()};base64,'+base64.b64encode(buf.getvalue()).decode()
logo=b64('simbolo-cognition.png',160,'PNG'); angle=b64('img/vision-node-angle.png',1000); front=b64('img/vision-node-front.png',800)
L={'es':dict(i=1,tag='FICHA TÉCNICA',fun='Funciones',spec='Especificaciones',avail='Disponible bajo pedido',
            contact='Pedidos y consultas',view1='Vista en tres cuartos',view2='Vista frontal'),
   'en':dict(i=0,tag='TECHNICAL SPECIFICATIONS',fun='Functions',spec='Specifications',avail='Available on request',
            contact='Orders and inquiries',view1='Three-quarter view',view2='Front view')}
def page(lang):
    t=L[lang]; k=0 if lang=='es' else 1
    pick=lambda pr: html.escape(pr[k])
    rows=''.join(f'<tr><th>{pick(a)}</th><td>{pick(b)}</td></tr>' for a,b in zip(dts,dds))
    items=''.join(f'<li>{pick(x)}</li>' for x in lis)
    g=lambda m:html.escape(m.group(2) if lang=='es' else m.group(1))
    return f'''<section class="page">
<header><div class="brand"><img src="{logo}" alt=""><span>COGNITION<small>INDUSTRIES</small></span></div><div class="doc">{t['tag']}<br><b>{lang.upper()}</b></div></header>
<div class="hero"><div class="title"><p class="eyebrow">{t['avail']}</p><h1>Vision Node</h1><p class="model">{g(model)}</p><p class="desc">{g(desc)}</p><p class="excl">{g(excl)}</p></div>
<figure class="main"><img src="{angle}" alt=""><figcaption>{t['view1']}</figcaption></figure></div>
<div class="cols"><div><h2>{t['fun']}</h2><ul>{items}</ul><figure class="front"><img src="{front}" alt=""><figcaption>{t['view2']}</figcaption></figure></div>
<div><h2>{t['spec']}</h2><table>{rows}</table></div></div>
<footer><div><b>{t['contact']}</b><br>orders@cognitionindustries.com</div><div class="site">cognitionindustries.com</div></footer></section>'''
css='''@page{size:Letter;margin:0}*{box-sizing:border-box}body{margin:0;font:10.5pt/1.5 Arial,Helvetica,sans-serif;color:#071D3B}
.page{width:8.5in;height:11in;padding:.55in .6in .5in;position:relative;page-break-after:always;overflow:hidden}
.page:last-child{page-break-after:auto}
header{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #071D3B;padding-bottom:14px}
.brand{display:flex;align-items:center;gap:10px}.brand img{width:34px;height:34px}.brand span{font-weight:700;font-size:15pt;letter-spacing:.06em;line-height:1}.brand small{display:block;font-size:7.5pt;letter-spacing:.32em;color:#0066FF;margin-top:3px}
.doc{text-align:right;font-size:7.5pt;letter-spacing:.18em;color:#526279}.doc b{color:#0066FF}
.hero{display:grid;grid-template-columns:1fr 1.1fr;gap:22px;align-items:center;margin-top:26px}
.eyebrow{font-size:7.5pt;letter-spacing:.18em;text-transform:uppercase;color:#0066FF;font-weight:700;margin:0 0 6px}
h1{font-size:34pt;line-height:1;margin:0 0 8px;letter-spacing:-.01em}.model{color:#0066FF;font-weight:700;margin:0 0 12px}
.desc{color:#526279;margin:0 0 14px}.excl{font-weight:700;border-left:3px solid #0066FF;padding-left:10px;margin:0}
figure{margin:0;background:#EDF2F7;border-radius:6px;text-align:center}figure img{display:block;width:100%;height:auto}
figure.main{padding:18px 16px 8px}figcaption{font-size:7pt;color:#526279;letter-spacing:.08em;text-transform:uppercase;padding:4px 0 2px}
.cols{display:grid;grid-template-columns:.9fr 1.1fr;gap:26px;margin-top:24px}
h2{font-size:9pt;letter-spacing:.16em;text-transform:uppercase;color:#0066FF;margin:0 0 8px;padding-bottom:6px;border-bottom:1px solid #D8E0EB}
ul{margin:0 0 18px;padding-left:16px}li{margin-bottom:5px}
figure.front{padding:12px 14px 6px}
table{width:100%;border-collapse:collapse;font-size:9.5pt}th,td{text-align:left;vertical-align:top;padding:6px 0;border-bottom:1px solid #D8E0EB}th{color:#526279;font-weight:400;width:44%;padding-right:10px}
footer{position:absolute;left:.6in;right:.6in;bottom:.45in;display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #071D3B;padding-top:10px;font-size:9pt}
footer .site{color:#0066FF;font-weight:700}'''
doc=f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Vision Node · PIN-01</title><style>{css}</style></head><body>{page("es")}{page("en")}</body></html>'
tmp=root/'scripts/spec-sheets/vision-node.html'; tmp.write_text(doc)
out=root/'docs/vision-node-pin01-ficha.pdf'
subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--no-pdf-header-footer',
  f'--print-to-pdf={out}',tmp.as_uri()],check=True,capture_output=True)
tmp.unlink(); print(out)
