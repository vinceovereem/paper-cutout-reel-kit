# v3 extensions for Days 4-10: documents, photos, Flows sheets, invoice, Paper Trail kit.
from lib3 import *

CSS4 = """
.ios .ph-img{margin:4px 4px 0;border-radius:14px;overflow:hidden;position:relative}
.ios .doc{margin:4px 4px 0;border-radius:12px;overflow:hidden;background:rgba(0,0,0,.04)}
.ios .out .doc{background:#CBEFC3}
.ios .doc .pv{height:176px;overflow:hidden;background:#fff;border-bottom:.5px solid rgba(0,0,0,.08);display:flex;justify-content:center;padding-top:10px}
.ios .doc .rw{display:flex;align-items:center;gap:10px;padding:9px 10px}
.ios .doc .ic{width:30px;height:36px;border-radius:4px;background:#E5484D;color:#fff;font-size:9px;font-weight:700;display:flex;align-items:flex-end;justify-content:center;padding-bottom:5px;position:relative;flex:none}
.ios .doc .nm{font-size:15px;font-weight:500;line-height:1.2}
.ios .doc .sz{font-size:12px;color:#8E8E93;margin-top:2px}
.ios .out .doc .sz{color:#5E7A5B}
.a4{width:280px;height:396px;background:#fff;font-family:Inter;color:#18181B;padding:22px 20px;position:relative;box-shadow:0 0 0 .5px rgba(0,0,0,.08)}
.a4 .t{font-family:Bakbak;font-size:22px;letter-spacing:.02em}
.a4 .no{color:#0E9F6E;font-weight:700;font-size:9.5px;margin-top:2px}
.a4 .lg{position:absolute;right:20px;top:20px;width:30px}
.a4 .mt{display:flex;gap:18px;margin-top:12px;font-size:7.5px;color:#71717A}
.a4 .mt b{display:block;color:#18181B;font-size:8px;font-weight:600;margin-top:1px}
.a4 .pp{display:flex;gap:14px;margin-top:14px}
.a4 .pp div{flex:1;font-size:7.5px;line-height:1.45;color:#3F3F46}
.a4 .pp i{display:block;font-style:normal;color:#A1A1AA;font-size:6.5px;letter-spacing:.12em;font-weight:600;margin-bottom:2px}
.a4 .pp b{color:#18181B;font-weight:600;font-size:8px}
.a4 table{width:100%;border-collapse:collapse;margin-top:16px;font-size:7.5px}
.a4 th{font-size:6.5px;letter-spacing:.1em;color:#A1A1AA;text-align:left;border-bottom:1px solid #E4E4E7;padding:0 0 4px;font-weight:600}
.a4 td{padding:6px 0;border-bottom:1px solid #F4F4F5;color:#27272A}
.a4 .r{text-align:right}
.a4 .tot{margin-top:8px;margin-left:auto;width:120px;font-size:7.5px}
.a4 .tot div{display:flex;justify-content:space-between;padding:2px 0;color:#52525B}
.a4 .tot .g{border-top:1px solid #18181B;margin-top:3px;padding-top:4px;color:#18181B;font-weight:700;font-size:9px}
.a4 .nv{font-size:7px;color:#71717A;margin-top:10px}
.a4 .pw{position:absolute;left:20px;bottom:16px;font-size:6.5px;color:#A1A1AA}
.ios .flow{display:flex;align-items:center;gap:10px;padding:10px 12px 4px}
.ios .flow .fi{width:36px;height:36px;border-radius:9px;background:#C2EBBB;display:flex;align-items:center;justify-content:center;flex:none}
.ios .vr{border-top:.5px solid rgba(0,0,0,.10);margin-top:6px;height:40px;display:flex;align-items:center;justify-content:center;color:#1F8A5B;font-weight:500;font-size:15.5px}
/* Flows form */
.sheet .fld{border:1px solid #C7C7CC;border-radius:10px;padding:8px 12px 9px;background:#fff;position:relative}
.sheet .fld .lb{font-size:12px;color:#6D6D72}
.sheet .fld .vv{font-size:16px;color:#000;margin-top:2px;min-height:21px}
.sheet .fld .vv.ph{color:#C7C7CC}
.sheet .hp{font-size:12.5px;color:#8E8E93;margin:5px 4px 0}
.sheet .fg{margin:0 16px 14px}
.sheet .white{background:#fff}
.pick .it{padding:12px 18px;border-top:.5px solid #E2E2E6}
.pick .it .n{font-size:15.5px;font-weight:600;letter-spacing:.01em}
.pick .it .a{font-size:13px;color:#8E8E93;margin-top:2px;line-height:1.3}
.pick .sel{background:#EAF7EF}
/* Paper Trail */
.paper{background:#FFFDF8;box-shadow:0 1px 1px rgba(60,40,10,.06),0 10px 30px rgba(60,40,10,.10);position:absolute}
.tape{position:absolute;width:150px;height:44px;background:rgba(236,222,180,.78);box-shadow:0 1px 2px rgba(0,0,0,.06)}
.hand{font-family:Caveat,'Noto Color Emoji';font-weight:600;color:#2B2B2B;line-height:1.05}
.mark{font-family:'Permanent Marker';color:#047856}
.mono{font-family:'IBM Plex Mono',monospace}
.sticky{position:absolute;background:#FFF1A8;box-shadow:0 2px 2px rgba(0,0,0,.05),0 12px 24px rgba(80,60,0,.12)}
"""
CSS4_ALL = CSS4

def page4(body,W=1080,H=1440,bg=CREAM,extra=""):
    return page(body,W=W,H=H,bg=bg,extra=CSS4+extra)

def a4_invoice(no="INV-GB-26000014",date="27 Nov 2026",due="11 Dec 2026",frm=("Harry Dawson Plumbing","12 Wharf Street","Leeds LS2 7EQ"),
               to=("BRAMBLEWICK LETTINGS LTD","Unit 4, Fernhill Court","Leeds LS7 2QT"),lines=(("Replace kitchen tap and isolation valve, Flat 3, 22 Elm Row","1","£95.00","£95.00"),),total="£95.00"):
    rows="".join(f'<tr><td style="width:56%">{d}</td><td class="r">{q}</td><td class="r">{u}</td><td class="r">{a}</td></tr>' for d,q,u,a in lines)
    return f'''<div class="a4"><div class="t">INVOICE</div><div class="no">{no}</div><img class="lg" src="{LOGO}">
<div class="mt"><div>Invoice date<b>{date}</b></div><div>Due date<b>{due}</b></div></div>
<div class="pp"><div><i>FROM</i><b>{frm[0]}</b><br>{frm[1]}<br>{frm[2]}</div><div><i>BILL TO</i><b>{to[0]}</b><br>{to[1]}<br>{to[2]}</div></div>
<table><tr><th>DESCRIPTION</th><th class="r">QTY</th><th class="r">UNIT</th><th class="r">AMOUNT</th></tr>{rows}</table>
<div class="tot"><div><span>Subtotal</span><span>{total}</span></div><div class="g"><span>Total</span><span>{total}</span></div></div>
<div class="nv">No VAT charged on this invoice.</div><div class="pw">Powered by Vcents · v-cents.com</div></div>'''

def doc_icon(): return '<div class="ic">PDF</div>'
def invoice_msg(t,no="INV-GB-26000014",amount="£95.00",rid="",cls="",**kw):
    inner=f'''<div class="doc"><div class="pv" style="padding-top:0"><div style="zoom:1">{a4_invoice(no=no,total=amount,**kw)}</div></div>
<div class="rw">{doc_icon()}<div><div class="nm">{no}.pdf</div><div class="sz">1 page · PDF · 41 KB</div></div></div></div>
<div class="tx">🧾 Invoice {no} — {amount}{meta(t)}</div>'''
    return msg_in_raw(inner,"",cls=cls,style="width:290px",fwd=True,rid=rid)

def doc_out(name,info,t,preview_html="",caption="",cls="",rid=""):
    pv=f'<div class="pv">{preview_html}</div>' if preview_html else ''
    cap=f'<div class="tx">{caption}{meta(t,True)}</div>' if caption else f'<div class="tx" style="padding-top:2px">{meta(t,True)}</div>'
    i=f' id="{rid}"' if rid else ''
    return f'<div class="row out {cls}"{i}><div class="bb" style="width:280px"><div class="doc"><div class="vp">{pv}</div><div class="rw">{doc_icon()}<div><div class="nm">{name}</div><div class="sz">{info}</div></div></div></div>{cap}</div></div>'

def flow_reply(t,title="📝 Add details",cls="",rid=""):
    i=f' id="{rid}"' if rid else ''
    ic='<svg width="18" height="20" viewBox="0 0 18 20" fill="none" stroke="#1F7A4E" stroke-width="1.6" stroke-linejoin="round"><path d="M3 1h8l5 5v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1z"/><path d="M11 1v5h5M5.5 11h7M5.5 14.5h5"/></svg>'
    return f'''<div class="row out {cls}"{i}><div class="bb" style="width:250px"><div class="flow"><div class="fi">{ic}</div><div><div style="font-weight:600;font-size:15.5px">{title}</div><div style="font-size:13px;color:#5E7A5B;margin-top:1px">Response sent</div></div></div>
<div class="tx" style="padding-top:0">{meta(t,True)}</div><div class="vr">View response</div></div></div>'''

def photo_jobsheet(w=262,h=236):
    """A clean vector 'photo' of a handwritten job sheet lying on a worktop."""
    lines=["Flat 3, 22 Elm Row","New kitchen tap","+ isolation valve","2 hrs · £95","Bill: Bramblewick","Lettings (agent)"]
    ls="".join(f'<div style="height:29px;border-bottom:1px solid #C9DCEB;font-size:21px;padding-left:2px;white-space:nowrap;display:flex;align-items:flex-end;padding-bottom:1px">{l}</div>' for k,l in enumerate(lines))
    return f'''<div class="ph-img" style="width:{w}px;height:{h}px;background:linear-gradient(160deg,#8C9AA3,#6F7E88)">
<div style="position:absolute;left:34px;top:10px;width:200px;height:222px;background:#FCFBF6;transform:rotate(-4deg);box-shadow:0 6px 14px rgba(0,0,0,.25);padding:12px 10px 0 22px;border-left:2px solid #F2B8B5">
<div class="hand" style="font-size:21px">{ls}</div></div>
<div style="position:absolute;right:-20px;bottom:18px;width:90px;height:16px;border-radius:8px;background:#E7A23B;transform:rotate(-28deg);box-shadow:0 3px 6px rgba(0,0,0,.25)"></div></div>'''

def photo_msg(t,caption,photo=None,cls="",rid=""):
    i=f' id="{rid}"' if rid else ''
    return f'<div class="row out {cls}"{i}><div class="bb" style="width:270px">{photo or photo_jobsheet()}<div class="tx">{caption}{meta(t,True)}</div></div></div>'

def sheet_frame(title,body,w=393,cancel="Cancel",extra_style=""):
    return f'''<div class="sheet" style="width:{w}px;padding-bottom:22px;{extra_style}"><div class="hdl"></div><div class="bar"><span class="c">{cancel}</span><b>{title}</b><span class="m">•••</span></div>{body}
<div style="display:flex;align-items:center;justify-content:center;gap:6px;margin-top:16px;font-size:12.5px;color:#8E8E93"><img src="{LOGO}" style="width:15px">Managed by Vcents Pay. <b style="color:#1F8A5B;font-weight:600">Learn more</b></div></div>'''

def sheet_invoice_details(bill="BRAMBLEWICK LETTINGS LTD",addr="Unit 4, Fernhill Court\nLeeds LS7 2QT",co="",what="Replace kitchen tap and isolation valve, Flat 3, 22 Elm Row",vat="",style=""):
    def f(lb,v,ph="",big=False,counter=None):
        vv=f'<div class="vv{" ph" if not v else ""}" style="{"min-height:44px;white-space:pre-line" if big else ""}">{v or ph}</div>'
        c=f'<span style="position:absolute;right:10px;bottom:6px;font-size:11px;color:#AEAEB2">{counter}</span>' if counter else ''
        return f'<div class="fld"><div class="lb">{lb}</div>{vv}{c}</div>'
    body=f'''<div style="padding:4px 20px 14px;font-size:20px;font-weight:700;letter-spacing:-.01em;line-height:1.25">Anything left blank is simply left off.</div>
<div class="fg">{f("Bill to",bill)}<div class="hp">Their official name</div></div>
<div class="fg">{f("Their address (Optional)",addr,big=True,counter=str(300-len(addr)))}</div>
<div class="fg">{f("Their VAT / company no. (Optional)",co,ph="Their VAT / company no.")}</div>
<div class="fg">{f("What it's for",what)}</div>
<div class="fg">{f("Your VAT number (Optional)",vat,ph="Your VAT number")}<div class="hp">Leave blank if you're not VAT registered</div></div>
<div class="cta" style="margin-top:6px">Create invoice</div>'''
    return sheet_frame("Invoice details",body,extra_style=style)

def sheet_pick_client(items=(("BRAMBLEWICK LETTINGS LTD","Unit 4, Fernhill Court, Leeds LS7 2QT"),("BRAMBLEWICK PROPERTY SERVICES LTD","41 Kirkgate, Wakefield WF1 1HX"),("BRAMBLEWICK HOMES (LEEDS) LTD","7 Park Square East, Leeds LS1 2NE")),sel=0,style=""):
    its="".join(f'<div class="it{" sel" if k==sel else ""}"><div class="n">{n}</div><div class="a">{a}</div></div>' for k,(n,a) in enumerate(items))
    return f'''<div class="sheet pick" style="width:393px;background:#fff;padding-bottom:16px;{style}"><div class="hdl"></div>
<div style="display:flex;align-items:center;justify-content:space-between;padding:12px 18px 10px"><b style="font-size:19px">🏢 Pick client</b><span style="width:30px;height:30px;border-radius:50%;background:#EFEFF4;display:flex;align-items:center;justify-content:center"><svg width="11" height="11" viewBox="0 0 11 11"><path d="M1 1l9 9M10 1l-9 9" stroke="#6D6D72" stroke-width="1.8" stroke-linecap="round"/></svg></span></div>
<div style="font-size:13px;color:#6D6D72;padding:8px 18px 6px;font-weight:600">Companies House</div>{its}
<div style="font-size:13px;color:#6D6D72;padding:16px 18px 6px;font-weight:600;border-top:.5px solid #E2E2E6">Contacts and manual</div>
<div class="it"><div class="n" style="font-weight:500">Use saved contact</div><div class="a">Keep this client and use their saved billing details</div></div>
<div class="it"><div class="n" style="font-weight:500">✏️ None of these</div><div class="a">Enter the details myself</div></div>
<div style="text-align:center;font-size:12.5px;color:#8E8E93;margin-top:12px">Tap an item to select it</div></div>'''

def dim_chat_with_sheet(chat_rows,sheet_html,h,t,zoom,sheet_top):
    return f'''<div class="ios" style="zoom:{zoom};height:{h}px"><div class="wall"></div>{status(t)}{header()}<div class="msgs">{chat_rows}</div>
<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div><div style="position:absolute;left:0;top:{sheet_top}px;z-index:5">{sheet_html}</div></div>'''

def cta_band(top=1170,h=270):
    return f'''<div class="abs" style="left:0;right:0;top:{top}px;height:{h}px;background:{G2}"></div>
<div class="abs" style="left:88px;top:{top+50}px;color:#fff;font-family:Rob;font-size:42px;font-weight:600">Say hi on WhatsApp</div>
<div class="abs" style="left:88px;top:{top+108}px;color:#A7F3D0;font-family:Rob;font-size:32px">Link in bio · +44 7344 670250</div>
<div class="abs" style="right:88px;top:{top+64}px;display:flex;align-items:center;gap:12px"><img src="{LOGO}" style="height:64px"><span class="bak" style="font-size:46px;color:#fff">Vcents</span></div>'''

def cta_slide(big="£0",l1="a month while we build.",l2="No contract.",foot="Save this for later."):
    return f'''{logo_lockup(88,96,col="#fff",h=54)}
<div class="abs bak" style="left:84px;top:360px;font-size:250px;color:#fff">{big}</div>
<div class="abs" style="left:90px;top:620px;font-family:Rob;font-weight:500;font-size:58px;color:#fff;line-height:1.15">{l1}</div>
<div class="abs" style="left:90px;top:710px;font-family:Rob;font-size:38px;color:#A7F3D0">{l2}</div>
<div class="abs" style="left:88px;right:88px;top:1060px;height:1px;background:rgba(255,255,255,.18)"></div>
<div class="abs" style="left:88px;top:1110px;color:#fff;font-family:Rob;font-size:44px;font-weight:600">Say hi on WhatsApp</div>
<div class="abs" style="left:88px;top:1172px;color:#A7F3D0;font-family:Rob;font-size:34px">Link in bio · +44 7344 670250</div>
<div class="abs" style="left:88px;top:1250px;color:rgba(255,255,255,.6);font-family:Rob;font-size:28px">{foot}</div>'''

TAG=lambda t,c=G1: f'<div class="lbl" style="color:{c}">{t}</div>'
def head(tag,h,sub,fs=96,lines=1,width=940):
    return f'''<div class="abs" style="left:88px;top:100px">{TAG(tag)}</div>
<div class="abs bak" style="left:88px;top:150px;width:{width}px;font-size:{fs}px;color:{INK};white-space:nowrap">{h}</div>
<div class="abs body" style="left:90px;top:{150+int(fs*0.92*lines)+26}px;width:900px;color:#52525B">{sub}</div>'''
SWIPE=f'<span style="display:flex;align-items:center;gap:10px;color:{G1};font-weight:600">Swipe <svg width="34" height="20" viewBox="0 0 34 20"><path d="M2 10h28M22 2l8 8-8 8" fill="none" stroke="{G1}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'

class Jobs:
    def __init__(s,day): s.day=day; s.J=[]
    def save(s,name,html,w=1080,h=1440):
        p=f'html/{s.day}-{name}.html'; open(p,'w').write(html)
        s.J.append(dict(out=f'posts-v3/{s.day}/{name}.png',html=f'posts-v3/_build/{p}',w=w,h=h))
    def dump(s):
        import json; json.dump(s.J,open(f'jobs-{s.day}.json','w'))
