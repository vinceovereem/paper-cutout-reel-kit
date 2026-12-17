# Vcents v3 design system: clean, no grain. iPhone WhatsApp UI rebuilt to the real Vcents spec.
import urllib.parse, random, os
# Assets are resolved relative to the overlay HTML. Set PC_ASSET_BASE to the relative
# path (from the HTML file) of the folder that holds brand/. Default: ./assets
BASE = os.environ.get("PC_ASSET_BASE", "assets")
CREAM="#F6F5F1"; INK="#18181B"; EM="#10B981"; G1="#047856"; G2="#004E3A"; G3="#1E3A32"
WA_GREEN="#1F8A5B"; WA_BTN="#1DAA61"; QUOTE="#6A5AE0"
LOGO=f"{BASE}/brand/vcent-logo.png"
# Spec v1.1: mark without wordmark = mark on its pale lime-to-green gradient (WhatsApp profile picture)
AVATAR=f"{BASE}/brand/vcents-avatar.png"
AV_HTML=f'<div class="av" style="background:url({AVATAR}) center/cover"></div>'

FONTS=f"""
@font-face{{font-family:Bakbak;src:url({BASE}/brand/bakbak-one.woff2) format('woff2');font-weight:400}}
@font-face{{font-family:Rob;src:url({BASE}/brand/roboto.woff2) format('woff2');font-weight:300 700}}
"""
WALL_SVG="""<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160' viewBox='0 0 160 160' fill='none' stroke='#B9AF9F' stroke-width='1.1' stroke-linecap='round' stroke-linejoin='round'>
<path d='M18 20c5-7 14-7 16 0s-9 12-16 7'/><circle cx='62' cy='18' r='6'/><path d='M100 12l3.5 8 8 1-6 5 2 8-7.5-4.5-7.5 4.5 2-8-6-5 8-1z'/><path d='M134 16h14v10h-9l-5 4v-4'/>
<path d='M14 64c0-5 9-5 9 0 0-5 9-5 9 0 0 7-9 11-9 12 0-1-9-5-9-12z'/><rect x='52' y='54' width='16' height='20' rx='3'/><path d='M92 60q7-9 14 0t14 0'/><circle cx='140' cy='66' r='8'/>
<path d='M16 108l7-11 7 11zM56 102c0-7 12-7 12 0v9H56z'/><path d='M92 100a9 9 0 1 0 18 0 9 9 0 1 0-18 0M101 95v5l3 3'/><path d='M132 96l9 16M141 96l-9 16'/>
<path d='M18 146q9-12 18 0'/><path d='M60 136v16M55 141l5-5 5 5'/><path d='M92 140h20l-4 11h-12z'/><path d='M134 138c4 0 6 3 6 6s-3 6-6 6M134 138v12'/></svg>"""
WALL="data:image/svg+xml,"+urllib.parse.quote(WALL_SVG, safe="/:=' ")

CSS = FONTS + """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:var(--W);height:var(--H);overflow:hidden}
body{font-family:Rob,'Noto Color Emoji',sans-serif;-webkit-font-smoothing:antialiased}
.frame{position:relative;width:var(--W);height:var(--H);overflow:hidden}
.abs{position:absolute}
.bak{font-family:Bakbak,'Noto Color Emoji',sans-serif;font-weight:400;line-height:.92;letter-spacing:-0.015em}
.lbl{font-family:Rob;font-weight:600;font-size:26px;letter-spacing:.14em;text-transform:uppercase}
.body{font-family:Rob;font-weight:400;font-size:36px;line-height:1.38}

/* ---- iPhone WhatsApp, 1pt = 1px, scaled with zoom ---- */
.ios{font-family:Inter,'Noto Color Emoji',sans-serif;width:393px;background:#EFEAE2;position:relative;overflow:hidden;color:#000;font-feature-settings:'cv11','ss01'}
.ios .wall{position:absolute;inset:0;background-image:url(WALL);background-size:150px 150px;opacity:.22}
.sb{font-family:Inter;color:#000;position:relative;z-index:3;height:48px;display:flex;align-items:center;justify-content:space-between;padding:4px 30px 0 40px;font-weight:600;font-size:16.5px;background:#F7F7F7}
.sb .ic{display:flex;gap:6px;align-items:center}
.ios .hd{position:relative;z-index:3;height:58px;display:flex;align-items:center;gap:10px;padding:0 14px 6px 12px;background:#F7F7F7;border-bottom:.5px solid rgba(0,0,0,.10)}
.ios .bk{width:38px;height:38px;border-radius:50%;background:rgba(255,255,255,.85);box-shadow:0 1px 3px rgba(0,0,0,.08),inset 0 0 0 .5px rgba(0,0,0,.06);display:flex;align-items:center;justify-content:center}
.ios .av{width:38px;height:38px;border-radius:50%;background:#DDF2E7;display:flex;align-items:center;justify-content:center}
.ios .av img{width:25px}
.ios .tt{flex:1;font-weight:600;font-size:17px;letter-spacing:-.01em}
.ios .pill{height:36px;padding:0 14px;border-radius:18px;background:rgba(255,255,255,.85);box-shadow:0 1px 3px rgba(0,0,0,.08),inset 0 0 0 .5px rgba(0,0,0,.06);display:flex;align-items:center;gap:18px}
.ios .msgs{position:relative;z-index:1;padding:10px 12px 12px}
.ios .day{display:table;margin:4px auto 12px;background:rgba(255,255,255,.9);color:#54656F;font-size:12.5px;font-weight:500;padding:4px 10px;border-radius:8px}
.ios .row{display:flex;margin-bottom:6px;position:relative}
.ios .row.out{justify-content:flex-end}
.ios .row.mt{margin-top:12px}
.ios .row.hasrx{margin-bottom:22px}
.ios .bb{position:relative;max-width:300px;border-radius:18px;font-size:16px;line-height:1.34;box-shadow:0 1px .6px rgba(0,0,0,.09);letter-spacing:-.005em}
.ios .in .bb{background:#fff}
.ios .out .bb{background:#D9FDD3}
.ios .tx{padding:8px 12px 8px 12px;display:flow-root}
.ios .meta{float:right;margin:8px 0 -3px 10px;font-size:11.5px;color:#8E8E93;display:inline-flex;align-items:center;gap:3px;line-height:1;position:relative;top:2px}
.ios .out .meta{color:#6F8A6C}
.ios .lnk{color:#1F8A5B;text-decoration:underline;word-break:break-all}
.ios .btn{border-top:.5px solid #E2E2E6;height:44px;display:flex;align-items:center;justify-content:center;gap:7px;color:#1F8A5B;font-size:16px;font-weight:500}
.ios .btn svg{flex:none}
.ios .q{margin:6px 6px 0 6px;background:#CBEFC3;border-radius:9px;border-left:4px solid #6A5AE0;padding:6px 10px 7px}
.ios .q b{display:block;color:#6A5AE0;font-size:14px;font-weight:600}
.ios .q span{display:block;color:#4C5E4A;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ios .rx{position:absolute;bottom:-15px;background:#fff;border-radius:14px;padding:2px 6px;font-size:15px;box-shadow:0 1px 3px rgba(0,0,0,.14);border:1.5px solid #EFEAE2}
.ios .fw{position:absolute;right:-40px;top:50%;margin-top:-15px;width:30px;height:30px;border-radius:50%;background:rgba(160,152,140,.45);display:flex;align-items:center;justify-content:center}
.ios .ib{position:relative;z-index:3;display:flex;align-items:center;gap:12px;padding:8px 12px 10px;background:#F7F7F7;border-top:.5px solid rgba(0,0,0,.08)}
.ios .ib .fld{flex:1;height:36px;border-radius:18px;background:#fff;border:.5px solid #D1D1D6;display:flex;align-items:center;justify-content:flex-end;padding:0 10px}
.ios .ib .mic{width:36px;height:36px;border-radius:50%;background:#1DAA61;display:flex;align-items:center;justify-content:center}
/* voice note */
.ios .vn{display:flex;align-items:center;gap:8px;padding:7px 10px 20px 8px;width:290px;position:relative}
.ios .vn .ph{width:46px;height:46px;border-radius:50%;position:relative;flex:none;display:flex;align-items:center;justify-content:center;font-weight:600;color:#fff;font-size:17px}
.ios .vn .mb{position:absolute;right:-3px;bottom:-2px;width:19px;height:19px;border-radius:50%;background:#D9FDD3;display:flex;align-items:center;justify-content:center}
.ios .vn .wv{flex:1;height:28px;display:flex;align-items:center;gap:2px;position:relative}
.ios .vn .wv i{display:block;width:2.6px;border-radius:2px;background:#AFC2AB}
.ios .vn .wv i.on{background:#3E9B62}
.ios .vn .dt{position:absolute;width:12px;height:12px;border-radius:50%;background:#3E9B62;top:8px}
.ios .vn .du{position:absolute;left:94px;bottom:6px;font-size:11.5px;color:#6F8A6C}
.ios .vn .meta{position:absolute;right:10px;bottom:6px;margin:0;top:auto;float:none}
/* receipt */
.rc{background:#141414;border-radius:16px;padding:18px 18px 14px;color:#fff;font-family:Inter}
.rc .top{display:flex;justify-content:space-between;align-items:center}
.rc .brand{display:flex;align-items:center;gap:6px;font-weight:600;font-size:14px}
.rc .brand img{width:20px}
.rc .paid{background:#10B981;color:#06281C;font-weight:700;font-size:11px;padding:4px 9px;border-radius:10px;letter-spacing:.04em}
.rc h3{font-family:Bakbak;font-weight:400;font-size:27px;margin:14px 0 4px;letter-spacing:-.01em}
.rc .dtm{color:#8C8C8C;font-size:12px}
.rc .chips{display:flex;gap:6px;margin:12px 0 14px}
.rc .chips span{background:#0E3326;color:#34D399;font-size:12px;font-weight:600;padding:5px 10px;border-radius:12px}
.rc .k{color:#8C8C8C;font-size:10px;letter-spacing:.14em;font-weight:600;margin-top:10px}
.rc .v{border-left:2px solid #10B981;padding-left:9px;margin-top:5px;font-weight:700;font-size:15.5px}
.rc .v i{display:block;font-style:normal;font-weight:400;color:#8C8C8C;font-size:12px;margin-top:2px}
.rc .wbtn{margin:18px auto 14px;display:table;white-space:nowrap;background:#10B981;color:#06281C;font-weight:600;font-size:11.5px;padding:8px 13px;border-radius:16px}
.rc .ft{border-top:1px solid #2A2A2A;padding-top:10px;font-size:10.5px;color:#8C8C8C;line-height:1.5}
.rc .ft b{color:#D4D4D4;font-weight:600}
/* iOS sheet */
.sheet{font-family:Inter,'Noto Color Emoji';background:#F2F2F7;border-radius:14px 14px 0 0;position:relative;color:#000}
.sheet .hdl{width:36px;height:5px;border-radius:3px;background:#C7C7CC;margin:7px auto 0}
.sheet .bar{display:flex;align-items:center;justify-content:space-between;padding:10px 16px 8px;font-size:17px}
.sheet .bar .c{color:#1F8A5B}
.sheet .bar b{font-weight:600}
.sheet .bar .m{width:30px;height:30px;border-radius:50%;background:#E3E3E8;display:flex;align-items:center;justify-content:center;color:#3C3C43;font-size:13px;letter-spacing:1px}
.sheet .grp{background:#fff;border-radius:12px;margin:0 16px}
.sheet .r{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-top:.5px solid #E2E2E6;min-height:58px}
.sheet .r:first-child{border-top:none}
.sheet .r .t{font-size:16px}
.sheet .r .s{font-size:13px;color:#8E8E93;margin-top:2px}
.sheet .rad{width:23px;height:23px;border-radius:50%;border:1.6px solid #C7C7CC;flex:none}
.sheet .rad.on{border:none;background:#1DAA61;display:flex;align-items:center;justify-content:center}
.sheet .sec{font-size:13px;color:#6D6D72;text-transform:uppercase;letter-spacing:.02em;margin:20px 32px 7px}
.sheet .cta{margin:20px 16px 0;height:50px;border-radius:25px;background:#1DAA61;color:#fff;font-weight:600;font-size:17px;display:flex;align-items:center;justify-content:center}
/* device */
.dev{position:absolute;background:#1A1A1C;border-radius:68px;padding:12px;box-shadow:0 40px 80px rgba(24,24,27,.22),0 8px 20px rgba(24,24,27,.10)}
.dev .scr{border-radius:56px;overflow:hidden;position:relative}
"""
CSS=CSS.replace("url(WALL)", f'url("{WALL}")')

def svg_chev(): return '<svg width="12" height="20" viewBox="0 0 12 20"><path d="M10 2L2 10l8 8" fill="none" stroke="#000" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def svg_video(): return '<svg width="24" height="17" viewBox="0 0 24 17" fill="none" stroke="#000" stroke-width="1.7" stroke-linejoin="round"><rect x="1" y="1.5" width="15" height="14" rx="3.5"/><path d="M16 6.5l6-3.5v11l-6-3.5z"/></svg>'
def svg_phone(): return '<svg width="19" height="19" viewBox="0 0 24 24"><path d="M6.6 2.8l2.6 3.6-1.7 2.4a12 12 0 0 0 7.7 7.7l2.4-1.7 3.6 2.6-1.3 3.4c-.3.7-1 1.1-1.8 1C9.9 21 3 14.1 2.2 5.9c-.1-.8.3-1.5 1-1.8z" fill="none" stroke="#000" stroke-width="1.8" stroke-linejoin="round"/></svg>'
def svg_reply(): return '<svg width="16" height="14" viewBox="0 0 16 14"><path d="M6 1L1 6l5 5M1.5 6H10a5 5 0 0 1 5 5v2" fill="none" stroke="#8E8E93" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def svg_fwd(): return '<svg width="16" height="14" viewBox="0 0 16 14"><path d="M10 1l5 5-5 5M14.5 6H6a5 5 0 0 0-5 5v2" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def svg_plus(): return '<svg width="22" height="22" viewBox="0 0 22 22"><path d="M11 3v16M3 11h16" stroke="#1C1C1E" stroke-width="1.9" stroke-linecap="round"/></svg>'
def svg_cam(): return '<svg width="25" height="22" viewBox="0 0 25 22" fill="none" stroke="#1C1C1E" stroke-width="1.7" stroke-linejoin="round"><path d="M2 7a2 2 0 0 1 2-2h3l2-3h7l2 3h3a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z"/><circle cx="12.5" cy="12" r="4"/></svg>'
def svg_sticker(): return '<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="#1C1C1E" stroke-width="1.5" stroke-linejoin="round"><path d="M18 10.5V5a3 3 0 0 0-3-3H5a3 3 0 0 0-3 3v10a3 3 0 0 0 3 3h5.5z"/><path d="M18 10.5h-4.5a3 3 0 0 0-3 3V18"/><circle cx="7" cy="8" r=".8" fill="#1C1C1E"/><circle cx="12.5" cy="8" r=".8" fill="#1C1C1E"/></svg>'
def svg_mic(c="#fff"): return f'<svg width="16" height="20" viewBox="0 0 16 22"><rect x="4.5" y="1" width="7" height="12" rx="3.5" fill="{c}"/><path d="M1.5 10a6.5 6.5 0 0 0 13 0M8 16.5V21" stroke="{c}" stroke-width="1.8" fill="none" stroke-linecap="round"/></svg>'
def ticks(c="#53BDEB"): return f'<svg width="17" height="11" viewBox="0 0 17 11" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M1 6.2l2.8 2.8L9.6 2"/><path d="M6.6 8.6l.6.5L13.4 2"/></svg>'
SBI='<span class="ic"><svg width="18" height="12" viewBox="0 0 18 12"><rect x="0" y="8" width="3" height="4" rx=".8" fill="#000"/><rect x="5" y="5.5" width="3" height="6.5" rx=".8" fill="#000"/><rect x="10" y="3" width="3" height="9" rx=".8" fill="#000"/><rect x="15" y="0" width="3" height="12" rx=".8" fill="#000"/></svg><svg width="16" height="12" viewBox="0 0 24 18"><path d="M12 17l-3.2-3.8a5 5 0 0 1 6.4 0zM4.5 8.9a11 11 0 0 1 15 0l-2.2 2.6a7.6 7.6 0 0 0-10.6 0zM.5 4.4a17 17 0 0 1 23 0l-2.2 2.6a13.6 13.6 0 0 0-18.6 0z" fill="#000"/></svg><svg width="26" height="12" viewBox="0 0 26 12"><rect x=".5" y=".5" width="22" height="11" rx="3.4" fill="none" stroke="#000" stroke-opacity=".4"/><rect x="2" y="2" width="16" height="8" rx="2" fill="#000"/><path d="M24 4v4" stroke="#000" stroke-opacity=".4" stroke-width="1.5" stroke-linecap="round"/></svg></span>'

def status(t="21:23", bg=None):
    s=f' style="background:{bg}"' if bg else ''
    return f'<div class="sb"{s}><span>{t}</span>{SBI}</div>'
def header():
    return f'<div class="hd"><div class="bk">{svg_chev()}</div>{AV_HTML}<div class="tt">Vcents Pay</div><div class="pill">{svg_video()}{svg_phone()}</div></div>'
def inputbar():
    return f'<div class="ib">{svg_plus()}<div class="fld">{svg_sticker()}</div>{svg_cam()}<div class="mic">{svg_mic()}</div></div>'
def meta(t,out=False): return f'<span class="meta">{t}{ticks() if out else ""}</span>'
def btn(emoji,label): return f'<div class="btn">{svg_reply()}<span>{emoji} {label}</span></div>' if emoji else f'<div class="btn">{svg_reply()}<span>{label}</span></div>'
def msg_in(html,t,buttons=(),cls="",style="",fwd=False,rid=""):
    b="".join(btn(*x) for x in buttons)
    f=f'<div class="fw">{svg_fwd()}</div>' if fwd else ''
    i=f' id="{rid}"' if rid else ''
    return f'<div class="row in {cls}"{i}><div class="bb" style="{style}"><div class="tx">{html}{meta(t)}</div>{b}{f}</div></div>'
def msg_in_raw(inner,t_html,buttons=(),cls="",style="",fwd=False,rid=""):
    b="".join(btn(*x) for x in buttons); f=f'<div class="fw">{svg_fwd()}</div>' if fwd else ''
    i=f' id="{rid}"' if rid else ''
    return f'<div class="row in {cls}"{i}><div class="bb" style="{style}">{inner}{t_html}{b}{f}</div></div>'
def msg_out(html,t,quote=None,react=None,cls="",style="",rid=""):
    q=f'<div class="q"><b>Vcents Pay</b><span>{quote}</span></div>' if quote else ''
    r=f'<div class="rx" style="left:8px">{react}</div>' if react else ''
    i=f' id="{rid}"' if rid else ''
    cls=cls+(" hasrx" if react else "")
    return f'<div class="row out {cls}"{i}><div class="bb" style="{style}">{q}<div class="tx">{html}{meta(t,True)}</div>{r}</div></div>'
def wave(n=38,seed=5,progress=0.0):
    r=random.Random(seed); o=[]
    for k in range(n):
        h=min(24,4+abs(r.gauss(0,1))*8+(7 if 5<k<30 else 0)*r.random())
        o.append(f'<i class="{"on" if k/n<progress else ""}" style="height:{h:.1f}px"></i>')
    return "".join(o)
def voice(dur="0:09",t="21:20",progress=0.0,initials="CR",col="#C2410C",cls="",rid=""):
    i=f' id="{rid}"' if rid else ''
    play='<svg width="16" height="18" viewBox="0 0 16 18"><path d="M2 1.5v15l12.5-7.5z" fill="#7C8A7A"/></svg>'
    return f'''<div class="row out {cls}"{i}><div class="bb"><div class="vn"><div class="ph" style="background:{col}">{initials}<div class="mb">{svg_mic("#1DAA61").replace('width="16" height="20"','width="9" height="12"')}</div></div>
<div class="pb" style="width:18px;margin-left:4px">{play}</div><div class="wv">{wave(progress=progress)}<div class="dt" style="left:{progress*178:.1f}px"></div></div>
<span class="du">{dur}</span><span class="meta">{t}{ticks()}</span></div></div></div>'''
def receipt(amount="£50.00",frm="Juan Martínez",to="Anna Clarke Tutoring",dt="26/11/2026 · 17:08",ref="7c3e91d2a4",desc="Maths lesson, Thu 26 Nov"):
    return f'''<div class="rc"><div class="top"><div class="brand"><img src="{LOGO}">Vcents</div><div class="paid">PAID</div></div>
<h3>Payment received</h3><div class="dtm">{dt}</div><div class="chips"><span>Payment</span><span>{amount}</span></div>
<div class="k">FROM</div><div class="v">{frm}</div><div class="k" style="margin-top:12px">TO</div><div class="v">{to}<i>United Kingdom</i></div>
<div class="wbtn">📞 Pay via WhatsApp on wa.me/vcents</div>
<div class="ft"><b>REF</b> {ref}<br>{desc}<br>Powered by Vcents · United Kingdom · v-cents.com</div></div>'''
def receipt_msg(amount,frm,first,t,**kw):
    inner=f'<div style="padding:5px 5px 0">{receipt(amount=amount,frm=frm,**kw)}</div><div class="tx">✅ Received {amount} from {frm}{meta(t)}</div>'
    return msg_in_raw(inner,"",[("🧾","Issue invoice"),("💷","Check balance"),("💻","Dashboard")],style="width:300px",fwd=True)
def screen(msgs_html,h,t="21:23",zoom=2.2,inputb=True,top_offset=0,bottom=False):
    if bottom:
        return f'<div class="ios" style="zoom:{zoom};height:{h}px"><div class="wall"></div><div class="msgs" style="position:absolute;left:0;right:0;bottom:54px;z-index:1">{msgs_html}</div><div style="position:absolute;left:0;right:0;top:0;z-index:3">{status(t)}{header()}</div><div style="position:absolute;left:0;right:0;bottom:0;z-index:3">{inputbar()}</div></div>'
    ib=f'<div style="position:absolute;left:0;right:0;bottom:0;z-index:3">{inputbar()}</div>' if inputb else ''
    return f'<div class="ios" style="zoom:{zoom};height:{h}px"><div class="wall"></div>{status(t)}{header()}<div class="msgs" style="margin-top:{top_offset}px">{msgs_html}</div>{ib}</div>'
def device(x,y,inner,did=""):
    i=f' id="{did}"' if did else ''
    return f'<div class="dev"{i} style="left:{x}px;top:{y}px"><div class="scr">{inner}</div></div>'
def floating(rows_html,zoom=2.6,width=393):
    """Chat rows floating on a brand background (no phone)."""
    return f'<div class="ios" style="zoom:{zoom};width:{width}px;background:transparent;overflow:visible"><div class="msgs" style="padding:0">{rows_html}</div></div>'
def logo_lockup(x,y,col=INK,h=56):
    return f'<div class="abs" style="left:{x}px;top:{y}px;display:flex;align-items:center;gap:14px"><img src="{LOGO}" style="height:{h}px"><span class="bak" style="font-size:{int(h*.72)}px;color:{col};line-height:1">Vcents</span></div>'
def page(body,W=1080,H=1440,bg=CREAM,extra=""):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>:root{{--W:{W}px;--H:{H}px}}{CSS}{extra}</style></head><body><div class="frame" style="background:{bg}">{body}</div></body></html>'

# ---------- bottom sheet: Pending invoices ----------
def sheet_pending(sel=(1,),action=0,apply_on=False,items=None):
    items=items or [("Juan Martínez","£50.00","#3f8a2c91d0 · 19 Nov · Not invoiced"),("Oliver Bennett","£40.00","#9b14e07c2f · 12 Nov · Not invoiced"),("Sophie Hughes","£90.00","#c51d8a3e60 · 21 Nov · Not invoiced")]
    acts=[("🔔","Send a reminder"),("🔗","Get payment link"),("✅","Mark as paid"),("🗑️","Cancel / void"),("🧾","Issue new invoices")]
    chk='<svg width="12" height="10" viewBox="0 0 12 10"><path d="M1 5l3.5 3.5L11 1.5" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    rows="".join(f'<div class="r"><div><div class="t">{n} · {a}</div><div class="s">{sub}</div></div><div class="rad{" on" if k in sel else ""}">{chk if k in sel else ""}</div></div>' for k,(n,a,sub) in enumerate(items))
    ar="".join(f'<div class="r" style="min-height:50px"><div class="t">{e}&nbsp; {l}</div><div class="rad{" on" if k==action else ""}">{chk if k==action else ""}</div></div>' for k,(e,l) in enumerate(acts))
    ab="#1DAA61" if apply_on else "#E3E3E8"; ac="#fff" if apply_on else "#A1A1A6"
    return f'''<div class="sheet" style="width:393px;padding-bottom:26px"><div class="hdl"></div><div class="bar"><span class="c">Cancel</span><b>Pending invoices</b><span class="m">•••</span></div>
<div style="padding:8px 20px 4px"><div style="font-weight:700;font-size:26px;letter-spacing:-.02em">Pending invoices</div><div style="font-size:15px;color:#3C3C43;margin-top:6px;line-height:1.35">Tick the ones you want, then choose what to do.</div></div>
<div class="sec">Select invoices</div><div class="grp">{rows}</div>
<div class="sec">What should I do with them?</div><div class="grp">{ar}</div>
<div class="cta" style="background:{ab};color:{ac}">Apply</div>
<div style="display:flex;align-items:center;justify-content:center;gap:6px;margin-top:16px;font-size:12.5px;color:#8E8E93"><img src="{LOGO}" style="width:15px">Managed by Vcents Pay. <b style="color:#1F8A5B;font-weight:600">Learn more</b></div></div>'''

# ---------- pay by bank (payer side, neutral provider) ----------
def paybybank(payer="Juan",payee="Anna Clarke Tutoring",amount="50.00",acct="****4821",sort="04-12-58",ref="Maths lesson 26 Nov",h=852):
    tick='<svg width="16" height="16" viewBox="0 0 16 16"><circle cx="8" cy="8" r="8" fill="#DCF5E9"/><path d="M4.5 8.2l2.3 2.3 4.7-4.8" fill="none" stroke="#10A86B" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    bank='<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#0F2A4A" stroke-width="1.6" stroke-linejoin="round"><path d="M3 9l9-5 9 5zM5 9v8M9.7 9v8M14.3 9v8M19 9v8M3 20h18"/></svg>'
    def r(k,v,last=False): return f'<div style="display:flex;justify-content:space-between;padding:9px 0;{"" if last else "border-bottom:1px solid #EEF1F5;"}font-size:14.5px"><span style="color:#64748B">{k}</span><span style="color:#0F2A4A;font-weight:600">{v}</span></div>'
    return f'''<div style="width:393px;height:{h}px;background:#EEF2F7;font-family:Inter,'Noto Color Emoji';position:relative;overflow:hidden">{status("17:07",bg="#EEF2F7")}
<div style="margin:6px 14px 0;height:34px;border-radius:12px;background:#E1E6EE;display:flex;align-items:center;justify-content:center;gap:6px;color:#64748B;font-size:13.5px"><svg width="10" height="12" viewBox="0 0 10 12"><rect x="1" y="5" width="8" height="6.5" rx="1.5" fill="#64748B"/><path d="M2.8 5V3.6a2.2 2.2 0 0 1 4.4 0V5" fill="none" stroke="#64748B" stroke-width="1.3"/></svg>secure payment</div>
<div style="padding:16px 20px 0"><div style="width:44px;height:44px;border-radius:50%;background:#0F2A4A;color:#fff;font-weight:600;font-size:19px;display:flex;align-items:center;justify-content:center">{payer[0]}</div>
<div style="color:#64748B;font-size:15px;margin-top:10px">Hi {payer},</div><div style="color:#0F2A4A;font-weight:700;font-size:25px;line-height:1.2;letter-spacing:-.02em;margin-top:4px">Pay {payee}<br>£{amount}</div></div>
<div style="margin:18px 16px 0;background:#fff;border-radius:16px;padding:16px 18px 6px;box-shadow:0 1px 2px rgba(15,42,74,.06)"><div style="font-weight:700;color:#0F2A4A;font-size:16px">Summary</div><div style="color:#64748B;font-size:13px;margin:4px 0 6px;line-height:1.4">To consent to this transaction, please check the details below.</div>
{r("Payment amount","£ "+amount)}{r("Pay to",payee)}{r("Account number",acct)}{r("Sort code",sort)}{r("Reference",ref,True)}</div>
<div style="margin:14px 16px 0;background:#fff;border-radius:16px;border:2px solid #10B981;padding:16px 18px"><div style="display:flex;align-items:center;gap:12px">{bank}<div style="flex:1"><div style="display:flex;align-items:center;gap:8px"><b style="color:#0F2A4A;font-size:16px">Pay by Bank</b><span style="background:#DCF5E9;color:#0A8F5A;font-size:11px;font-weight:600;padding:3px 8px;border-radius:10px">Recommended</span></div><div style="color:#64748B;font-size:13px;margin-top:2px">Pay securely via your banking app</div></div>
<div style="width:22px;height:22px;border-radius:50%;border:2px solid #10B981;display:flex;align-items:center;justify-content:center"><div style="width:11px;height:11px;border-radius:50%;background:#10B981"></div></div></div>
<div style="display:flex;flex-direction:column;gap:8px;margin-top:14px;font-size:13.5px;color:#334155">{"".join(f'<div style="display:flex;gap:8px;align-items:center">{tick}{x}</div>' for x in ["Instant settlement","Bank-level security","Quick and easy approval"])}</div></div>
</div>'''

# ---------- Payment made page with clean mascot ----------
MASCOT='''<svg width="250" height="200" viewBox="0 0 250 200">
<path d="M40 110c-8-48 30-86 82-88 56-2 96 26 92 76-4 46-40 82-96 80-50-2-71-24-78-68z" fill="#DCEBFB"/>
<g fill="none" stroke-linecap="round" stroke-width="5"><path d="M32 52l8 6" stroke="#F87171"/><path d="M214 40l-4 10" stroke="#14B8A6"/><path d="M222 140l9 3" stroke="#10B981"/><path d="M26 150l7-6" stroke="#14B8A6"/><path d="M190 182l6 6" stroke="#F87171"/></g>
<path d="M200 70l3 9 9 3-9 3-3 9-3-9-9-3 9-3z" fill="#FBBF24"/>
<g><circle cx="58" cy="128" r="17" fill="#FCD34D" stroke="#D99A06" stroke-width="3"/><text x="58" y="135" text-anchor="middle" font-family="Inter" font-weight="800" font-size="19" fill="#B57F05">£</text></g>
<g><circle cx="196" cy="118" r="15" fill="#FCD34D" stroke="#D99A06" stroke-width="3"/><text x="196" y="124" text-anchor="middle" font-family="Inter" font-weight="800" font-size="17" fill="#B57F05">£</text></g>
<g><circle cx="176" cy="160" r="12" fill="#FCD34D" stroke="#D99A06" stroke-width="3"/><text x="176" y="165" text-anchor="middle" font-family="Inter" font-weight="800" font-size="13" fill="#B57F05">£</text></g>
<g stroke="#0B5A41" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M88 96L66 68"/><path d="M160 96l22-28"/><path d="M110 166l-4 18h-8"/><path d="M138 166l4 18h8"/></g>
<path d="M124 52c32 0 52 20 52 50s-20 52-52 52c-8 0-15-1-21-4l-18 10 5-19c-11-9-18-23-18-39 0-30 20-50 52-50z" fill="#fff" stroke="#0B5A41" stroke-width="4.5" stroke-linejoin="round"/>
<circle cx="108" cy="94" r="5" fill="#0B5A41"/><circle cx="140" cy="94" r="5" fill="#0B5A41"/>
<path d="M108 112c4 16 28 16 32 0z" fill="#F472B6" stroke="#0B5A41" stroke-width="4" stroke-linejoin="round"/>
<circle cx="98" cy="108" r="5" fill="#FBCFE8"/><circle cx="150" cy="108" r="5" fill="#FBCFE8"/></svg>'''
def paymentmade(h=852,stat=True,t="17:08",mt=30,pad=26):
    return f'''<div style="width:393px;height:{h}px;background:linear-gradient(180deg,#D9F5E8 0%,#EAF8F1 55%,#F5FBF8 100%);font-family:Inter;position:relative;overflow:hidden">{status(t,bg="transparent") if stat else ""}
<div style="margin:{mt}px 18px 0;background:#fff;border-radius:28px;padding:{pad}px 24px {pad}px;text-align:center;box-shadow:0 6px 24px rgba(4,120,86,.10)">
<div style="width:52px;height:52px;border-radius:50%;background:#E3F6EC;margin:0 auto;display:flex;align-items:center;justify-content:center"><img src="{LOGO}" style="width:32px"></div>
<div style="margin:14px auto 0;width:250px">{MASCOT}</div>
<div style="font-weight:800;font-size:28px;letter-spacing:-.02em;color:#0B1F17;margin-top:8px">Payment made</div>
<div style="font-size:15px;color:#4B5B54;line-height:1.45;margin:10px 6px 0">That's done — your bank is processing the payment. A receipt is on its way to you on WhatsApp.</div>
<div style="display:inline-flex;align-items:center;gap:6px;background:#E3F6EC;color:#047856;font-size:12.5px;font-weight:600;padding:6px 12px;border-radius:14px;margin-top:16px"><span style="width:7px;height:7px;border-radius:50%;background:#10B981"></span>Payments · UK</div>
<div style="margin:20px 0 0;height:50px;border-radius:25px;background:#10B981;color:#fff;font-weight:600;font-size:16.5px;display:flex;align-items:center;justify-content:center">Back to WhatsApp</div>
<div style="font-size:12.5px;color:#9AA5A0;margin-top:12px">Taking you back automatically…</div></div></div>'''
