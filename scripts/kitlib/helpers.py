import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

EXTRA2 = f"""
.lab{{position:absolute;left:0;right:0;top:150px;text-align:center;font-family:JBM;font-weight:600;font-size:28px;letter-spacing:.18em;text-transform:uppercase;color:{FOREST}}}
.lab i{{display:inline-block;width:12px;height:12px;border-radius:50%;background:{EMR};margin-right:14px;vertical-align:3px}}
.ios .ib .fld{{justify-content:space-between;padding:0 10px 0 12px;font-size:15.5px;color:#000;font-family:Inter,'Noto Color Emoji',sans-serif}}
.ios .ib .fld .ph{{color:#B5B5BA}}
.ios .ib .fld .car{{display:inline-block;width:1.6px;height:19px;background:#1DAA61;vertical-align:-4px;margin-left:1px}}
.ios .ib .snd{{width:36px;height:36px;border-radius:50%;background:#1DAA61;display:none;align-items:center;justify-content:center}}
.ios .row .bb .tx b{{font-weight:600}}
.ios .btn{{position:relative;font-weight:600}}
.ios .btn.press{{background:#E9F7F1}}
.ios .btn.press::before{{content:'';position:absolute;left:50%;top:50%;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;border:3px solid {EMR};background:rgba(16,185,129,.16);transform:scale(var(--s,1));opacity:var(--o,1)}}
.dev{{border-bottom-left-radius:0!important;border-bottom-right-radius:0!important;padding-bottom:0!important}}
.dev .scr{{border-bottom-left-radius:0!important;border-bottom-right-radius:0!important}}
.ios .draft{{margin:6px 0 2px;padding:5px 8px;border-left:3px solid #1DAA61;background:rgba(0,0,0,.045);border-radius:4px;font-size:15px;line-height:1.3}}
.ios .nog{{display:block;margin-top:5px;font-size:13.5px;color:#54656F}}
.ios .safe{{position:absolute;left:0;right:0;bottom:0;height:52px;background:#F7F7F7;z-index:3}}
.ios .safe i{{position:absolute;left:50%;top:22px;width:134px;height:5px;margin-left:-67px;border-radius:3px;background:#111}}
"""
SAFE=52
def ibar():
    snd='<svg width="18" height="18" viewBox="0 0 24 24"><path d="M3 20.5 21.5 12 3 3.5v6.6L15.5 12 3 13.9z" fill="#fff"/></svg>'
    return (f'<div class="ib">{svg_plus()}<div class="fld"><span id="typed"></span>{svg_sticker()}</div>'
            f'<span id="cam">{svg_cam()}</span><div class="mic" id="mic">{svg_mic()}</div><div class="snd" id="snd">{snd}</div></div>')
def phone2(rows, clock, SH, Z, x, y, pre=()):
    ph = "".join(f'<div class="anim pre">{h}</div>' for h in pre)
    rh = "".join(f'<div class="anim" data-t="{t}">{h}</div>' for h, t in rows)
    inner = f'''<div class="ios" style="zoom:{Z};height:{SH}px"><div class="wall"></div>
<div class="msgs stack" style="position:absolute;left:0;right:0;bottom:{54+SAFE}px;z-index:1">{ph}{rh}</div>
<div style="position:absolute;left:0;right:0;top:0;z-index:3">{status(clock)}{vcents_header("sub")}</div>
<div style="position:absolute;left:0;right:0;bottom:{SAFE}px;z-index:3">{ibar()}</div><div class="safe"><i></i></div></div>'''
    return device(x, y, inner, did="dev")
def inv_card(no,date,due,frm,to,line,total,name,clock,bid):
    cap=f"🧾 Invoice for {name}, {total}<br>🔗 <b>Payment link included</b>"
    inner=f'''<div class="doc"><div class="pv" style="padding-top:0"><div>{a4_invoice(no=no,date=date,due=due,frm=frm,to=to,lines=((line,"1",total,total),),total=total)}</div></div>
<div class="rw">{doc_icon()}<div><div class="nm">{no}.pdf</div><div class="sz">1 page · PDF · Payment link included</div></div></div></div>
<div class="tx">{cap}{meta(clock)}</div>'''
    return msg_in_raw(inner,"",[("",f"Send to {name}")],style="width:282px",rid=bid)
def remind(name,no,draft,t):
    return msg_in(f'⏰ {name} hasn\'t paid {no} yet. Here\'s a reminder ready to go:<div class="draft">{draft}</div><span class="nog">Nothing goes out until you send it.</span>',t,[("✅","Send reminder")],rid="rem")
