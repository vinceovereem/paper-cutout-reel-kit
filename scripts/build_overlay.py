#!/usr/bin/env python3
"""Build the transparent overlay HTML (labels, notifications, chips, sticky notes,
WhatsApp chat, customer cards, captions, end card) from <project>/overlays.json
and the aligned voiceover words.

  python scripts/build_overlay.py <project>

Writes <build>/overlay.html and <build>/timing.json (event times used by mix_audio.py).

overlays.json (see examples/suzy-tutor/project/overlays.json for a filled-in one):
  duration, end_card_start, vo_words (path), vo_offset (0.15),
  display_map: [[[heard, tokens], "Shown"], ...]   e.g. [[["vsense"], "Vcents"]]
  caption_max_words (3), caption_max_chars (16),
  label: {text, sub, start, end},
  notifications: {start, end, top (915), spacing (136), items: [{t, icon: booking|whatsapp, app, title, body}]},
  chips: [{a, b, time, label}],
  notes: [{t, text, rot, x, y}], notes_end,
  chat: {start, end, clock, hide: [a, b], rows: [{kind: out|in|receipt, t, text, buttons?, id?, time?}],
         receipt: path, presses: [{id, t}], typing: [a, b]},
  customer_cards: {wa: {...}, bank: {...}, hide_until},
  end_card: {headline, cta, url},
  mix: {...}   (read by mix_audio.py)
Captions: bold uppercase, spoken word in emerald. They sit at y 1330 by default and move to
y 262 (smaller) while the phone is on screen, staying out of Instagram's top (~250 px) and
bottom (~400 px) UI zones.
"""
import html
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "kitlib"))
from common import build_dir, load_json, load_project, project_dir, rel, stage_assets  # noqa: E402

pdir = project_dir()
proj = load_project(pdir)
bdir = build_dir(pdir, proj)
stage_assets(bdir)
os.environ["PC_ASSET_BASE"] = "assets"
os.chdir(bdir)
from helpers import *  # noqa: E402,F401,F403  (vendored overlay kit)

O = load_json(pdir / "overlays.json")
D = float(O["duration"])
ENDT = float(O["end_card_start"])
OFF = float(O.get("vo_offset", 0.15))

words = load_json(rel(pdir, O["vo_words"]))
WD = [dict(text=w["w"] if "w" in w else w["text"], start=round((w["s"] if "s" in w else w["start"]) + OFF, 3),
           end=round((w["e"] if "e" in w else w["end"]) + OFF, 3)) for w in words]
dmap = [(tuple(src), disp) for src, disp in O.get("display_map", [])]
for base in [(("vsense",), "Vcents"), (("v", "sense"), "Vcents"), (("v", "-cents"), "Vcents")]:
    if base[0] not in [d[0] for d in dmap]:
        dmap.append(base)
chunks = caption_chunks([w for w in WD if w["start"] < ENDT - 0.1], dmap,
                        maxw=O.get("caption_max_words", 3), maxc=O.get("caption_max_chars", 16))

E = html.escape
WA = '<svg width="34" height="34" viewBox="0 0 24 24"><path fill="#fff" d="M12 2.2a9.7 9.7 0 0 0-8.3 14.8L2.4 21.6l4.7-1.2A9.7 9.7 0 1 0 12 2.2zm5.4 13.6c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 2 1.1 1 2 1.3 2.3 1.4.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.1.1.7-.1 1.3z"/></svg>'
CAL = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M9 14.5l2 2 4-4"/></svg>'


def notif(n):
    icon, bg = (CAL, "#10B981") if n.get("icon", "whatsapp") == "booking" else (WA, "#25D366")
    return (f'<div class="nt" data-t="{n["t"]}"><div class="ni" style="background:{bg}">{icon}</div>'
            f'<div class="nb"><div class="na">{E(n["app"])}<span>now</span></div>'
            f'<div class="nh">{E(n["title"])}</div><div class="nx">{n["body"]}</div></div></div>')


parts = []
L = O.get("label")
if L:
    parts.append(f'<div class="sc" data-in="{L.get("start", 0.15)}" data-out="{L["end"]}" data-k="rise" data-d="0.3">'
                 f'<div class="lt"><i></i>{E(L["text"])}<s>{L.get("sub", "")}</s></div></div>')
N = O.get("notifications")
if N:
    parts.append(f'<div id="nots">{"".join(notif(n) for n in N["items"])}</div>')
parts.append("".join(f'<div class="tc" data-a="{c["a"]}" data-b="{c["b"]}"><b>{E(c["time"])}</b>'
                     f'{(" · " + E(c["label"])) if c.get("label") else ""}</div>' for c in O.get("chips", [])))
parts.append("".join(f'<div class="sn" data-t="{n["t"]}" style="left:{n["x"]}px;top:{n["y"]}px;--r:{n.get("rot", 0)}deg">'
                     f'{E(n["text"])}</div>' for n in O.get("notes", [])))

C = O.get("chat")
SENDS, RECV, PRESSES = [], [], []
HIDE_A, HIDE_B = -1, -1
if C:
    clock = C.get("clock", "19:40")
    rows = []
    rec = C.get("receipt")
    for r in C["rows"]:
        t = r["t"]
        tm = r.get("time", clock)
        if r["kind"] == "out":
            rows.append((msg_out(r["text"], tm), t)); SENDS.append(t)
        elif r["kind"] == "in":
            btns = [("", b) for b in r.get("buttons", [])]
            rows.append((msg_in(r["text"], tm, btns, rid=r.get("id", ""), style=r.get("style", "")), t)); RECV.append(t)
        elif r["kind"] == "receipt":
            src = os.path.relpath(rel(pdir, rec), bdir)
            img = (f'<div style="position:relative;line-height:0"><img src="{src}" style="width:288px;height:410px;'
                   f'border-radius:8px;display:block"><span style="position:absolute;right:7px;bottom:5px;'
                   f'font:500 11px Rob;color:#fff;line-height:1;text-shadow:0 0 4px rgba(0,0,0,.6)">{tm}</span></div>')
            rows.append((msg_in_raw(img, "", style="width:auto;padding:3px"), t)); RECV.append(t)
    PRESSES = [[p["id"], p["t"], p["t"] + 0.3] for p in C.get("presses", [])]
    HIDE_A, HIDE_B = C.get("hide", [-1, -1])
    P = C.get("phone", {"zoom": 1.85, "x": 164, "y": 430, "h": 704})
    phone = phone2(rows, clock, P["h"], P["zoom"], P["x"], P["y"], ())
    parts.append(f'<div id="phw" class="sc" data-in="{C["start"]}" data-out="{C["end"]}" data-k="up" data-d="0.5">{phone}</div>')

CC = O.get("customer_cards")
CONFIRM = -1
if CC:
    wa, bk = CC["wa"], CC["bank"]
    CONFIRM = bk.get("confirm_at", bk["t"] + 0.4)
    parts.append(f'''<div id="par">
 <div class="pc wa" data-t="{wa["t"]}"><div class="ph"><span class="wi">{WA}</span>WhatsApp · now</div><div class="pt">{E(wa["title"])}</div><div class="pb">{wa["body"]}</div><div class="pl">{wa["link"]}</div></div>
 <div class="pc bk" data-t="{bk["t"]}"><div class="bl">Your bank app</div><div class="bt">{E(bk["title"])}</div><div class="ba">{E(bk["amount"])}</div><div class="bs">{E(bk["sub"])}</div><div class="bb2" id="cfm">Confirm payment</div></div>
</div>''')

EC = O.get("end_card", {})
parts.append(f'''<div class="sc" data-in="{ENDT}" data-k="pop" data-d="0.22"><div class="endc">
<div class="lg"><img src="{LOGO}"><b>Vcents</b></div>
<div class="h">{E(EC.get("headline", "Vcents on WhatsApp."))}</div>
<div class="cta"><div>{E(EC.get("cta", "Try it now for free"))}</div></div>
<div class="url">{E(EC.get("url", "v-cents.com"))}</div></div></div>''')
body = "\n".join(parts)

FONT_FACES = """
@font-face{font-family:Caveat;src:url(assets/fonts/Caveat-VariableFont_wght.ttf);font-weight:400 700}
@font-face{font-family:'Permanent Marker';src:url(assets/fonts/PermanentMarker-Regular.ttf)}
@font-face{font-family:Inter;src:url(assets/fonts/Inter-VariableFont_opsz,wght.ttf);font-weight:100 900}
"""
EXTRA3 = FONT_FACES + """
html,body,.frame{background:transparent!important}
.cap{top:1330px!important;left:40px!important;right:40px!important}
.cap .p{background:none!important;padding:0!important;font-family:Bakbak!important;font-weight:400!important;font-size:80px!important;line-height:1.05!important;text-transform:uppercase;color:#fff!important;letter-spacing:.005em;-webkit-text-stroke:12px #1E3A32;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.35);white-space:normal!important;text-align:center}
.cap.sm .p{font-size:64px!important;-webkit-text-stroke:10px #1E3A32}
.cap .p span.on{color:#10B981!important}
.dev{box-shadow:0 30px 70px rgba(30,58,50,.40),0 6px 18px rgba(30,58,50,.25)!important}
.lt{position:absolute;left:72px;top:270px;font-family:JBM;font-weight:700;font-size:30px;letter-spacing:.14em;color:#F6F5F1;background:rgba(30,58,50,.92);padding:16px 24px;border-radius:14px;text-transform:uppercase;box-shadow:0 8px 18px rgba(0,0,0,.2)}
.lt i{display:inline-block;width:13px;height:13px;border-radius:50%;background:#10B981;margin-right:12px;vertical-align:2px}
.lt s{display:block;text-decoration:none;font-weight:500;font-size:24px;letter-spacing:.04em;text-transform:none;color:#A7F3D0;margin-top:6px}
.nt{position:absolute;left:70px;width:940px;display:flex;gap:22px;align-items:center;background:rgba(255,253,248,.97);border-radius:34px;padding:10px 28px;box-shadow:0 18px 36px -10px rgba(30,40,30,.35),0 0 0 1.5px rgba(30,58,50,.06);font-family:Inter,'Noto Color Emoji';opacity:0}
.ni{width:70px;height:70px;border-radius:18px;display:flex;align-items:center;justify-content:center;flex:none}
.nb{flex:1;min-width:0}
.na{font-size:22px;font-weight:600;letter-spacing:.08em;color:#6B7B76;display:flex;justify-content:space-between}
.na span{letter-spacing:0;font-weight:500;text-transform:none}
.nh{font-size:33px;font-weight:700;color:#18181B;margin-top:3px}
.nx{font-size:31px;color:#3F3F46;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tc{position:absolute;left:72px;top:270px;font-family:JBM;font-weight:600;font-size:34px;letter-spacing:.08em;text-transform:uppercase;color:#1E3A32;background:#F6F5F1;padding:14px 24px;border-radius:14px;box-shadow:0 10px 22px rgba(0,0,0,.22);visibility:hidden}
.tc b{color:#0E9F6E;font-weight:800}
.sn{position:absolute;width:360px;background:#FFF1A8;font-family:Caveat,'Permanent Marker','Noto Color Emoji',cursive;font-weight:700;font-size:52px;line-height:1.05;color:#2B2B2B;padding:26px 26px 30px;box-shadow:0 3px 3px rgba(0,0,0,.08),0 16px 26px rgba(60,40,0,.25);transform:rotate(var(--r));opacity:0}
.pc{position:absolute;left:80px;width:920px;font-family:Inter,'Noto Color Emoji';opacity:0;border-radius:34px;box-shadow:0 22px 40px -12px rgba(0,0,0,.4)}
.pc.wa{top:285px;background:#FFFDF8;padding:24px 30px 28px}
.pc .ph{display:flex;align-items:center;gap:12px;font-size:23px;color:#6B7B76;font-weight:600}
.pc .wi{width:40px;height:40px;border-radius:11px;background:#25D366;display:flex;align-items:center;justify-content:center}
.pc .wi svg{width:28px;height:28px}
.pc .pt{font-size:34px;font-weight:700;margin-top:12px;color:#18181B}
.pc .pb{font-size:31px;line-height:1.3;color:#3F3F46;margin-top:6px}
.pc .pl{display:inline-block;margin-top:14px;background:#DCF8C6;color:#075E54;font-weight:700;font-size:30px;padding:10px 22px;border-radius:16px}
.pc.bk{top:285px;left:150px;width:780px;background:#fff;padding:26px 34px 30px;text-align:center}
.bl{font-size:22px;letter-spacing:.12em;text-transform:uppercase;color:#71717A;font-weight:600}
.bt{font-size:30px;font-weight:600;color:#18181B;margin-top:8px}
.ba{font-family:Bakbak;font-size:76px;color:#18181B;margin-top:4px;line-height:1}
.bs{font-size:24px;color:#71717A;margin-top:6px}
.bb2{margin:18px auto 0;width:520px;height:76px;border-radius:38px;background:#1E3A32;color:#fff;font-size:30px;font-weight:700;display:flex;align-items:center;justify-content:center;position:relative}
.bb2.done{background:#10B981}
.endc{position:absolute;inset:0;background:#F6F5F1}
.endc .lg{position:absolute;left:0;right:0;top:470px;display:flex;justify-content:center;align-items:center;gap:24px}
.endc .lg img{height:110px}
.endc .lg b{font-family:Bakbak;font-weight:400;font-size:100px;color:#1E3A32;letter-spacing:-.01em}
.endc .h{position:absolute;left:80px;right:80px;top:700px;text-align:center;font-family:Bakbak;font-size:92px;line-height:1.22;color:#1E3A32}
.endc .cta{position:absolute;left:0;right:0;top:1010px;display:flex;justify-content:center}
.endc .cta div{background:#10B981;color:#fff;font-family:Bakbak;font-size:64px;padding:32px 76px 38px;border-radius:99px;box-shadow:0 14px 30px rgba(16,185,129,.30)}
.endc .url{position:absolute;left:0;right:0;top:1250px;text-align:center;font-family:JBM;font-weight:600;font-size:40px;letter-spacing:.06em;color:#1E3A32}
"""

NS, NE = (N["start"], N["end"]) if N else (-1, -1)
NTOP, NSPACE = (N.get("top", 915), N.get("spacing", 136)) if N else (915, 136)
NOTES_END = O.get("notes_end", C["start"] if C else ENDT)
CS, CE = (C["start"], C["end"]) if C else (-1, -1)
TYP_A, TYP_B = C.get("typing", [-1, -1]) if C else (-1, -1)
WA_END = CC["bank"]["t"] if CC else -1
WA_T = CC["wa"]["t"] if CC else -1
DONE_AT = CC["bank"].get("paid_at", CONFIRM + 0.15) if CC else -1

js = '''
const PRESSES=%s, HA=%s, HB=%s, NS=%s, NE=%s, NTOP=%s, NSPACE=%s, NOTES_END=%s, CS=%s, CE=%s,
      TYP_A=%s, TYP_B=%s, WA_T=%s, WA_END=%s, CONFIRM=%s, DONE_AT=%s, ENDT=%s;
const cl2=x=>Math.max(0,Math.min(1,x)), ez=x=>1-Math.pow(1-cl2(x),3);
function custom(t){
  const el=document.getElementById('typed');
  if(el){ el.innerHTML='<span class="ph"></span>';
    document.getElementById('snd').style.display='none'; document.getElementById('mic').style.display='flex'; document.getElementById('cam').style.display='inline';
    const sub=document.getElementById('sub'); sub.textContent = (t>TYP_A&&t<TYP_B)?'typing…':'online'; }
  for(const [id,a,b] of PRESSES){ const bt=document.querySelector('#'+id+' .btn'); if(!bt) continue;
    const on=t>=a&&t<b+0.15; bt.classList.toggle('press',on);
    if(on){ const p=Math.min(1,(t-a)/(b+0.15-a)); bt.style.setProperty('--s',(0.55+0.75*p).toFixed(3)); bt.style.setProperty('--o',(1-0.55*p).toFixed(3)); } }
  const ph=document.getElementById('phw');
  if(ph){ if(t>=HA-0.05&&t<HB){ph.style.opacity=0;}
    else if(t>=HB&&t<HB+0.25){ph.style.opacity=Math.min(+ph.style.opacity||1,cl2((t-HB)/0.2)); ph.style.transform='translateY('+((1-ez((t-HB)/0.25))*120)+'px)';} }
  // notifications stack (newest on top)
  const NN=[...document.querySelectorAll('.nt')]; const vis=NN.filter(n=>t>=+n.dataset.t).reverse();
  NN.forEach(n=>{n.style.opacity=0;});
  if(t>NS&&t<NE){ vis.forEach((n,r)=>{ const s=+n.dataset.t, p=ez((t-s)/0.25); const y=NTOP+r*NSPACE - (1-p)*12; n.style.top=y+'px'; n.style.opacity=(r<3?1:Math.max(0,1-(r-2)*1.0))*cl2((t-s)/0.15)*cl2((NE-t)/0.12); n.style.transform='scale('+(0.94+0.06*p)+')'; }); }
  document.querySelectorAll('.tc').forEach(c=>{const a=+c.dataset.a,b=+c.dataset.b; const on=t>=a&&t<b; c.style.visibility=on?'visible':'hidden'; if(on){const R=[-1.5,1,-0.5,1.5][Math.floor(t*8)%%4]; c.style.transform='rotate('+R+'deg) scale('+(0.9+0.1*ez((t-a)/0.12))+')';}});
  document.querySelectorAll('.sn').forEach(n=>{const s=+n.dataset.t; const p=ez((t-s)/0.18); n.style.opacity=(t>=s&&t<NOTES_END)?cl2((t-s)/0.1)*cl2((NOTES_END-t)/0.15):0; const R=parseFloat(n.style.getPropertyValue('--r')); const j=[0,1,-1,0.5][Math.floor(t*6)%%4]; n.style.transform='rotate('+(R+j)+'deg) scale('+(1.25-0.25*p)+')';});
  document.querySelectorAll('.pc').forEach(c=>{const s=+c.dataset.t; const e=c.classList.contains('wa')?WA_END:HB; const on=t>=s&&t<e; c.style.opacity=on?cl2((t-s)/0.15)*cl2((e-t)/0.1):0; c.style.transform='translateY('+((1-ez((t-s)/0.25))*40)+'px)';});
  const cf=document.getElementById('cfm');
  if(cf){ const done=t>=DONE_AT; cf.classList.toggle('done',done); cf.textContent=done?'✓ Paid':'Confirm payment'; cf.style.transform=(t>=CONFIRM&&t<DONE_AT)?'scale(.95)':'none'; }
  const cap=document.getElementById('cap'); const inPh=(t>=CS&&t<HA)||(t>=HB&&t<CE);
  cap.style.setProperty('top',(inPh?262:1330)+'px','important'); cap.classList.toggle('sm',inPh); cap.style.visibility=(t>=ENDT-0.03)?'hidden':'visible';
}''' % tuple(json.dumps(x) for x in (PRESSES, HIDE_A, HIDE_B, NS, NE, NTOP, NSPACE, NOTES_END, CS, CE,
                                   TYP_A, TYP_B, WA_T, WA_END, CONFIRM, DONE_AT, ENDT))

build("overlay.html", body, chunks, js, D)
h = open("overlay.html").read().replace("</style>", EXTRA2 + EXTRA3 + "</style>", 1)
open("overlay.html", "w").write(h)
json.dump(dict(sends=SENDS, recv=RECV, presses=[p[1] for p in PRESSES], confirm=CONFIRM, paid=DONE_AT,
               customer_wa=WA_T, notifications=[n["t"] for n in (N["items"] if N else [])],
               dur=D, ENDT=ENDT, chunks=[[w["text"] for w in c] for c in chunks]),
          open("timing.json", "w"), ensure_ascii=False, indent=1)
print("overlay.html written;", len(chunks), "caption chunks")
print(" | ".join(" ".join(w["text"] for w in c) for c in chunks))
