# v2 reel kit: brand type (Bakbak One / Roboto / JetBrains Mono), real WhatsApp iOS UI from posts-v3 lib, word-synced captions.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib4 import *   # status, header, inputbar, msg_in, msg_out, msg_in_raw, meta, ticks, btn, device, page4, a4_invoice, doc_icon, LOGO, AVATAR ...

FOREST="#1E3A32"; MINT="#A7F3D0"; EMR="#10B981"
EXTRA = f"""
@font-face{{font-family:JBM;src:url({BASE}/brand/jetbrains-mono.ttf);font-weight:100 800}}
.eb{{position:absolute;left:88px;font-family:JBM;font-weight:600;font-size:28px;letter-spacing:.16em;text-transform:uppercase;color:{FOREST}}}
.eb i{{display:inline-block;width:12px;height:12px;border-radius:50%;background:{EMR};margin-right:14px;vertical-align:2px}}
.hl{{position:absolute;left:88px;right:88px;font-family:Bakbak;line-height:.95;letter-spacing:-.015em;color:{FOREST}}}
.hl .g{{color:{EMR}}}
.sc{{position:absolute;inset:0}}
.cap{{position:absolute;left:60px;right:60px;top:1416px;display:flex;justify-content:center;z-index:40}}
.cap .p{{background:{FOREST};color:{CREAM};font-family:Rob;font-weight:600;font-size:46px;line-height:1.2;padding:16px 30px 18px;border-radius:26px;white-space:nowrap}}
.cap .p span.on{{color:{MINT}}}
.dev{{box-shadow:0 40px 80px rgba(30,58,50,.20),0 8px 20px rgba(30,58,50,.10)}}
.ios .hd .sub{{display:block;font-size:12.5px;font-weight:400;color:#6B7B76;letter-spacing:0;margin-top:1px}}
.ios .hd .ttw{{flex:1;line-height:1.15}}
.ios .hd .ttw b{{font-weight:600;font-size:17px;letter-spacing:-.01em}}
.ios .anim{{overflow:hidden}}
.ios .anim>.row,.ios .anim>.day{{margin-bottom:0}}
.ios .bb .tx{{white-space:pre-line}}
.card{{position:absolute;background:#fff;border-radius:36px;box-shadow:0 30px 60px -28px rgba(30,58,50,.35),0 0 0 2px rgba(30,58,50,.05)}}
.bgp{{position:absolute;inset:-80px;background-size:cover;background-position:center;filter:blur(3px) saturate(.95);transform-origin:50% 50%}}
.bgo{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,58,50,.72) 0%,rgba(30,58,50,.34) 38%,rgba(30,58,50,.30) 62%,rgba(30,58,50,.66) 100%)}}
.dk .eb{{color:{MINT}}}
.dk .hl{{color:{CREAM}}}
.dk .hl .g{{color:{MINT}}}
.chip{{position:absolute;font-family:JBM;font-weight:700;font-size:26px;letter-spacing:.08em;padding:12px 20px;border-radius:14px}}
"""

def contact_header(name, sub_id, avatar_html):
    return (f'<div class="hd"><div class="bk">{svg_chev()}</div>{avatar_html}'
            f'<div class="ttw"><b>{name}</b><span class="sub" id="{sub_id}">online</span></div>'
            f'<div class="pill">{svg_video()}{svg_phone()}</div></div>')

def vcents_header(sub_id):
    return contact_header("Vcents Pay", sub_id, AV_HTML)

def day(label): return f'<div class="day">{label}</div>'

def phone(rows, hdr, clock, SH, Z, x, y, did, pre=()):
    """rows: list of (html, t). pre: rows already in chat when phone appears (always visible)."""
    ph = "".join(f'<div class="anim pre">{h}</div>' for h in pre)
    rh = "".join(f'<div class="anim" data-t="{t}">{h}</div>' for h, t in rows)
    inner = f'''<div class="ios" style="zoom:{Z};height:{SH}px"><div class="wall"></div>
<div class="msgs stack" style="position:absolute;left:0;right:0;bottom:54px;z-index:1">{ph}{rh}</div>
<div style="position:absolute;left:0;right:0;top:0;z-index:3">{status(clock)}{hdr}</div>
<div style="position:absolute;left:0;right:0;bottom:0;z-index:3">{inputbar()}</div></div>'''
    return device(x, y, inner, did=did)

def caption_chunks(words, display_map, maxw=4, maxc=24):
    """words: aligned words (with tags). display_map: list of (tuple_of_src_words_lower, display) merges."""
    W = []; intag = False
    for w in words:
        tx = w['text']
        if tx.startswith('['): intag = True
        if not intag: W.append(w)
        if tx.endswith(']'): intag = False
    toks = []; i = 0
    while i < len(W):
        hit = None
        for src, disp in display_map:
            n = len(src)
            seg = [re.sub(r'[^\w\-]', '', x['text']).lower() for x in W[i:i+n]]
            if seg == list(src):
                hit = (n, disp); break
        if hit:
            n, disp = hit
            punct = re.search(r'[.,?!]+["”]?$', W[i+n-1]['text'])
            toks.append(dict(text=disp + (punct.group(0) if punct else ''), start=W[i]['start'], end=W[i+n-1]['end'])); i += n
        else:
            toks.append(dict(text=W[i]['text'].replace('V-cents', 'Vcents'), start=W[i]['start'], end=W[i]['end'])); i += 1
    chunks = []; seg = []
    def flush():
        nonlocal seg
        if not seg: return
        n = 1
        while True:
            per = -(-len(seg)//n)
            parts = [seg[i:i+per] for i in range(0, len(seg), per)]
            if all(len(p) <= maxw and len(' '.join(x['text'] for x in p)) <= maxc for p in parts): break
            n += 1
        chunks.extend(parts); seg = []
    for k, t in enumerate(toks):
        seg.append(t)
        if re.search(r'[.?!,]["”]?$', t['text']): flush()
    flush()
    return chunks

JS = r"""
const cl=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-cl(x),3), io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const $$=s=>[...document.querySelectorAll(s)];
// measure chat rows
$$('.stack').forEach(st=>{st._rows=[...st.querySelectorAll('.anim')];st._rows.forEach(r=>{r._h=parseFloat(getComputedStyle(r).height);});});
function chats(t){
  $$('.stack').forEach(st=>{st._rows.forEach(r=>{ if(r.classList.contains('pre')){r.style.height=r._h+'px';r.style.marginBottom='6px';return;}
      const s=+r.dataset.t,p=ease((t-s)/0.30); r.style.height=(r._h*p)+'px'; r.style.marginBottom=(6*p)+'px'; r.style.opacity=cl((t-s)/0.18);
      const bb=r.querySelector('.bb,.day'); if(bb){bb.style.transform=`scale(${0.92+0.08*ease((t-s)/0.28)})`; bb.style.transformOrigin=r.querySelector('.out')?'right bottom':'left bottom';}
  });});
}
function scenes(t){
  $$('[data-in]').forEach(e=>{const a=+e.dataset.in,b=e.dataset.out?+e.dataset.out:1e9,k=e.dataset.k||'rise',d=+(e.dataset.d||0.45);
    const pi=ease((t-a)/d), po=1-cl((t-b)/0.25); e.style.opacity=Math.min(cl((t-a)/(d*0.7)),po);
    let tr=''; if(k==='rise')tr=`translateY(${(1-pi)*50}px)`; else if(k==='pop')tr=`scale(${0.86+0.14*pi})`; else if(k==='up')tr=`translateY(${(1-pi)*260}px)`; else if(k==='none')tr='';
    e.style.transform=tr; e.style.visibility=(t<a-0.01||t>b+0.3)?'hidden':'visible';});
}
function kb(t){
  $$('.kb').forEach(e=>{const a=+e.dataset.a,b=+e.dataset.b,p=cl((t-a)/(b-a));e.style.transform=`scale(${1.06+0.10*p}) translateY(${-p*18}px)`;});
}
function subs(t){
  const el=document.getElementById('cap'); if(window.COVER){el.innerHTML='';return}
  let ci=-1; CH.forEach((c,k)=>{if(t>=c[0].start-0.05)ci=k});
  if(ci<0){el.innerHTML='';return}
  const c=CH[ci], nx=ci+1<CH.length?CH[ci+1][0].start-0.05:1e9;
  if(t>Math.min(nx,c[c.length-1].end+0.5)){el.innerHTML='';return}
  const h=c.map(w=>`<span class="${t>=w.start-0.03&&t<w.end+0.06?'on':''}">${w.text}</span>`).join(' ');
  if(el.dataset.k!==h){el.innerHTML=`<div class="p">${h}</div>`;el.dataset.k=h}
}
"""

def build(path, body, chunks, js_extra, dur):
    js = JS + f"\nconst CH={json.dumps(chunks)};\nwindow.COVER=location.hash==='#cover';\n" + js_extra + \
        "\nwindow.render=function(t){scenes(t);chats(t);kb(t);subs(t);if(window.custom)custom(t);};\nwindow.render(0);"
    html = page4(body + '<div class="cap" id="cap"></div>', W=1080, H=1920, extra=EXTRA)
    html = html.replace('</body>', f'<script>{js}</script></body>')
    open(path, 'w').write(html)

PHOTO_BASE = os.environ.get("PC_PHOTO_BASE", "photos/")  # not used by the paper-cutout reel
def photo_bg(name, a, b, pos="center", ov=""):
    return (f'<div style="position:absolute;inset:0;overflow:hidden"><div class="bgp kb" data-a="{a}" data-b="{b}" '
            f'style="background-image:url({PHOTO_BASE}{name});background-position:{pos}"></div><div class="bgo" style="{ov}"></div></div>')
