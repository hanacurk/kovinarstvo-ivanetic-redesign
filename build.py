#!/usr/bin/env python3
"""Static site generator for kovinarstvoivanetic.si (redesign).
Run:  python3 build.py   → writes the six .html pages next to this file.
Shared data (services, machines, gallery) and layout live here; each page is one function."""
from pathlib import Path
from html import escape
from math import cos, sin, pi

ROOT = Path(__file__).parent
import hashlib
VER = {f: hashlib.md5((ROOT / f).read_bytes()).hexdigest()[:8] for f in ("css/site.css", "js/site.js")}
PHONE, PHONE_HREF = "+386 7 306 78 05", "+38673067805"
MAIL = "info@kovinarstvoivanetic.si"
SITE = "https://hanacurk.github.io/kovinarstvo-ivanetic-redesign/"  # change at launch: link previews need full addresses

NAV = [("index.html", "Domov"), ("storitve.html", "Storitve"), ("o-podjetju.html", "O podjetju"),
       ("kakovost.html", "Kakovost"), ("projekti.html", "EU projekti"), ("kontakt.html", "Kontakt")]

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
ICONS = {
    "turn":  '<path d="M2 9.5h4v5H2zM6 7h11v10H6zM17 10h5v4h-5z"/><path d="M9 7v10M12 7v10"/>',
    "mill":  '<path d="M9 2h6v5H9zM10 7h4l-.5 9h-3z"/><path d="M10.5 10l3 1.5M10.5 13l3 1.5"/><path d="M3 21h18M6 18h12"/>',
    "grind": '<circle cx="9" cy="9" r="6.5"/><circle cx="9" cy="9" r="1.6"/><path d="M2 21h20M14 18h7"/>',
    "bend":  '<path d="M2 20h8a8 8 0 0 0 8-8V3"/><path d="M2 15.5h8a3.5 3.5 0 0 0 3.5-3.5V3"/>',
    "weld":  '<path d="M3 21l7-7M9 11l4 4M13 15l4-4-4-4-4 4"/><path d="M18 4l1-2M21 7l2-1M20 3.5l2-1.5"/>',
    "heat":  '<path d="M12 2c2.5 3.5 6 6 6 11a6 6 0 0 1-12 0c0-2.8 1.5-4.6 2.8-6.3.6 1.8 1.6 3 3.2 3.3C12 7.5 11.6 5 12 2z"/>',
    "wire":  '<path d="M5 2v20M19 2v20"/><path d="M5 6c4 0 4 4 7 4s3 4 7 4"/><path d="M9 20h6"/>',
    "blast": '<path d="M3 12h7l3-3v6l-3-3"/><circle cx="16" cy="6" r=".9"/><circle cx="19" cy="9" r=".9"/><circle cx="17" cy="12" r=".9"/><circle cx="20" cy="15" r=".9"/><circle cx="16" cy="18" r=".9"/>',
    "plus":  '<path d="M4 7l8-4 8 4-8 4z"/><path d="M4 12l8 4 8-4M4 17l8 4 8-4"/>',
}
def ico(k):
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>'

def im(name):
    ext = "jpg" if name == "strojni-park" else "webp"
    return f"img/{name}.{ext}"

# id, icon, name, index line, index spec, plate figure, long text, typical parts, spec rows, photos
SERVICES = [
    ("struzenje", "turn", "CNC struženje", "Gredi, puše, prirobnice in obroči na CNC in klasičnih stružnicah.", "Ø 5–750 × 1.500 mm", "Ø 750",
     "Izdelujemo stružene strojne dele z zunanjimi in notranjimi premeri, stopnicami, utori ter navoji. Postopek prilagodimo obliki izdelka, materialu in naročeni količini.",
     "Gredi, puše, distančniki, obroči in prirobnice.",
     [("CNC stružnice", "GOODWAY, MAZAK, MONFORTS"), ("Premer obdelave", "Ø 5–750 mm"), ("Dolžina obdelave", "do 1.500 mm")],
     ["struzeni-deli", "ekstruderski-elementi"]),
    ("rezkanje", "mill", "CNC rezkanje", "3- in 5-osna obdelava ohišij, nosilcev in prostorskih oblik.", "5 osi · Ø 700 mm", "5 osi",
     "Izdelujemo rezkane strojne dele po naročnikovih risbah. S 3- in 5-osno obdelavo obdelujemo ravne površine, izvrtine, utore ter zahtevnejše oblike z več strani.",
     "Nosilci, ohišja, pritrdilne plošče in drugi strojni elementi.",
     [("3-osni CNC FEELER", "600 × 1.300 mm"), ("5-osni CNC HERMLE C400", "Ø 700 × 600 mm")],
     ["3-osno-rezkanje", "4-osno-rezkanje"]),
    ("brusenje", "grind", "Okroglo brušenje", "Končna obdelava valjastih površin na zahtevane mere.", "Ø 140 × 600 mm", "Ø 140",
     "Z okroglim brušenjem izvajamo končno obdelavo valjastih površin za doseganje zahtevanih dimenzij in kakovosti površine.",
     "Brušenje gredi, čepov in naležnih površin strojnih delov.",
     [("Premer", "do Ø 140 mm"), ("Dolžina", "do 600 mm")], ["okroglo-brusenje"]),
    ("erozija", "wire", "Žična erozija", "Konture in izrezi v trdih, električno prevodnih materialih.", "300 × 400 × 255 mm", "300 × 400",
     "Z žično elektroerozijsko obdelavo izdelujemo konture in izreze v električno prevodnih materialih. Primerna je tudi za trde materiale in oblike, ki jih je z rezkanjem težje izdelati.",
     "Profilni izrezi, prebojne odprtine in deli orodij.",
     [("Največja velikost", "300 × 400 mm"), ("Višina Z", "255 mm")], []),
    ("varjenje", "weld", "Varjenje MIG/TIG", "Manjši varjeni sestavi in povezovanje kovinskih delov.", "MIG · TIG", "MIG / TIG",
     "Izvajamo varjenje po postopkih MIG in TIG za manjše količine izdelkov. Postopek izberemo glede na material, obliko in zahteve varjenega sklopa.",
     "Manjši varjeni sestavi in povezovanje posameznih kovinskih delov.", [], []),
    ("krivljenje", "bend", "Krivljenje", "Krivljenje kovin po meri za različne oblike in materiale.", "Po meri", "Po meri",
     "Krivljenje kovin po meri. Prilagodljive rešitve za različne oblike in materiale.", "", [], []),
    ("kaljenje", "heat", "Kaljenje", "Termična obdelava za boljše mehanske lastnosti.", "Po specifikaciji", "Po specifikaciji",
     "Termična obdelava materialov za izboljšanje mehanskih lastnosti. Kaljenje izvajamo po specifikacijah naročnika.", "", [], []),
    ("peskanje", "blast", "Peskanje", "S keramičnimi kroglicami, za čiste in enakomerne površine.", "Keramične kroglice", "Keramične kroglice",
     "Izvajamo peskanje s keramičnimi kroglicami za čiščenje in obdelavo površin kovinskih izdelkov. Postopek prilagodimo materialu in želenemu videzu površine.", "", [], []),
    ("dopolnilne", "plus", "Dopolnilne obdelave", "Eloksiranje, EDM in barvanje, do končnega dela.", "En dobavitelj", "En dobavitelj",
     "Za izdelke, ki poleg strojne obdelave potrebujejo še dodatne postopke, organiziramo dopolnilne obdelave. Vi dobite končan del od enega dobavitelja.", "",
     [("Eloksiranje", "prek kooperantov"), ("Elektroerozija EDM", "prek kooperantov"), ("Barvanje", "lastno in s kooperanti")],
     ["struzeni-in-rezkani-elementi", "rezkani-nosilec"]),
]

# name, process, full envelope, bar length (mm), bar label
MACHINES = [
    ("GOODWAY · MAZAK · MONFORTS", "CNC struženje", "Ø 5–750 mm, dolžina do 1.500 mm", 1500, "1.500"),
    ("FEELER", "3-osno rezkanje", "Delovna miza 600 × 1.300 mm", 1300, "1.300"),
    ("HERMLE C400", "5-osno rezkanje", "Obdelovanec Ø 700 × 600 mm", 700, "Ø 700"),
    ("Okroglo brušenje", "Brušenje valjastih površin", "Ø 140 mm, dolžina do 600 mm", 600, "600"),
    ("Žična erozija", "Elektroerozija z žico", "300 × 400 mm, Z = 255 mm", 400, "400"),
]

GALLERY = [
    ("rezkana-prirobnica", "Rezkana prirobnica z izvrtinami", "Rezkanje"),
    ("4-osno-rezkanje", "Spiralni profil, 4-osno rezkanje", "Rezkanje"),
    ("valj-s-spiralnimi-utori", "Valj s spiralnimi utori", "Rezkanje"),
    ("struzeni-deli", "Stružene prirobnice in puše", "Struženje"),
    ("ekstruderski-elementi", "Elementi za ekstruderje", "Struženje, rezkanje"),
    ("okroglo-brusenje", "Okroglo brušen strojni del", "Brušenje"),
    ("struzeni-in-rezkani-elementi", "Struženi in rezkani deli, eloksirani", "Kombinirano"),
    ("3-osno-rezkanje", "Strojni element, 3-osno rezkanje", "Rezkanje"),
    ("rezkani-nosilec", "Rezkan nosilec po naročilu", "Rezkanje"),
]

def gallery(items):
    out = "".join(
        f'<button type="button" data-zoom="{im(n)}" aria-label="Povečaj: {escape(alt)}"><div class="im">'
        f'<img src="{im(n)}" alt="{escape(alt)}" loading="lazy"></div><span><b>{escape(alt)}</b><i>{escape(tag)}</i></span></button>'
        for n, alt, tag in items)
    return f'<div class="gal">{out}</div>'

def head(label, title, more=None, aside=None):
    m = f'<a class="link more" href="{more[0]}">{more[1]} {ARROW}</a>' if more else ""
    a = f'<p class="aside lead muted">{aside}</p>' if aside else ""
    return f'<div class="head"><span class="label">{label}</span><h2 class="d2">{title}</h2>{m}{a}</div>'

def machine_bars(note=True):
    rows = "".join(
        f'<div class="bar"><div><h3>{n}</h3><small>{p} · {env}</small></div>'
        f'<div class="track" aria-hidden="true"><b style="--w:{l/1500*100:.1f}%;animation-delay:{i*.08:.2f}s"><i></i></b></div>'
        f'<div class="v">{v}<span>mm</span></div></div>'
        for i, (n, p, env, l, v) in enumerate(MACHINES))
    nb = ('<p class="bars-note"><span>Največja mera obdelovanca po strojih, v merilu.</span>'
          '<span>Izvedljivost potrdimo po pregledu risbe in načina vpetja.</span></p>') if note else ""
    return f'<div class="bars">{rows}</div>{nb}'

def capability_index():
    pics = {s[0]: s[9][0] for s in SERVICES if s[9]} | {"rezkanje": "rezkana-prirobnica"}
    return '<div class="idx">' + "".join(
        f'<a href="storitve.html#{sid}"{f" data-img=\"{im(pics[sid])}\"" if sid in pics else ""}>'
        f'<h3>{name}</h3><p>{short}</p><span class="spec">{spec}</span><span class="arr">{ARROW}</span></a>'
        for sid, _, name, short, spec, *_ in SERVICES) + '</div>'

def cta(big='Imate<br>risbo<em>?</em>', text="Pošljite risbo ali 3D model, material, količino in želeni rok. Pregledamo izvedljivost in pripravimo ponudbo."):
    return f'''<section class="cta sec"><div class="wrap">
  <p class="big">{big}</p>
  <div class="row"><p>{text}</p>
    <div class="ch"><a href="mailto:{MAIL}">{MAIL}</a><a href="tel:{PHONE_HREF}">{PHONE}</a></div>
    <div class="btns"><a class="btn red" href="kontakt.html#povprasevanje">Povpraševanje {ARROW}</a></div></div>
</div></section>'''

def phero(crumb, title, lead, pic=None, cap=None, pos="50% 50%"):
    fig = (f'<figure class="cine"><div class="wrap"><img src="{im(pic)}" alt="{escape(cap)}" style="object-position:{pos}">'
           f'<figcaption>{cap}</figcaption></div></figure>') if pic else ""
    return f'''<section class="phero"><div class="wrap">
  <p class="crumb"><a href="index.html">Domov</a> &nbsp;/&nbsp; {crumb}</p>
  <h1 class="d1 reveal">{title}</h1><p class="lead reveal w2">{lead}</p></div></section>{fig}'''

# --- drawings -------------------------------------------------------------
def hero_photo():
    cx, cy, r = 495, 795, 262
    p1 = (cx + r*cos(pi*40/180), cy + r*sin(pi*40/180))
    return f'''<figure class="photo"><svg viewBox="0 0 1080 1440" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Rotor med 5-osnim CNC rezkanjem">
  <image class="pic" href="{im('5-osno-rezkanje-rotor')}" width="1080" height="1440"/>
  <g class="anno">
    <circle class="ln dash" cx="{cx}" cy="{cy}" r="{r}"/>
    <path class="ln" d="M{cx-22} {cy}h44M{cx} {cy-22}v44"/>
    <path class="ln tag" d="M{p1[0]:.0f} {p1[1]:.0f}L760 1130H1060"/>
    <circle class="dot tag" cx="{p1[0]:.0f}" cy="{p1[1]:.0f}" r="6"/>
    <rect class="tag" x="752" y="1142" width="308" height="92" fill="rgba(11,12,13,.62)"/>
    <text class="tag" x="772" y="1182">5-osno rezkanje</text>
    <text class="sub tag" x="772" y="1214">Rotor, prostorska oblika</text>
  </g></svg></figure>'''

def drawing():
    # schematic of a two-boss arm: outline from external tangents between two circles
    grid = "".join(f'<path class="g" d="M{x} 0V500"/>' for x in range(20, 400, 20)) + "".join(f'<path class="g" d="M0 {y}H400"/>' for y in range(20, 500, 20))
    hatch = "".join(f'<path class="h" d="M{x} 418l18-18"/>' for x in range(64, 236, 9))
    return f'''<svg class="draw" viewBox="0 0 400 500" role="img" aria-label="Shematski prikaz tehnične risbe">
  <rect width="400" height="500" fill="#f3f3f1"/>{grid}
  <path class="c" d="M50 300H240M140 210V390M240 170H340M290 100V240M120 317L310 153"/>
  <path class="o" d="M104 240L271 139A36 36 0 1 1 318 193L194 344A70 70 0 1 1 104 240Z"/>
  <circle class="o" cx="140" cy="300" r="46"/><circle class="o" cx="290" cy="170" r="19"/>
  <rect class="o" x="66" y="400" width="168" height="18"/>{hatch}
  <path class="d" d="M140 452V440M290 452V200M140 446H290M136 446l8-3v6zM294 446l-8-3v6z"/>
  <text x="200" y="440" text-anchor="middle">150</text>
  <path class="d" d="M362 300H330M362 170H318M356 170V300M356 166l-3 8h6zM356 304l-3-8h6z"/>
  <text x="368" y="239">130</text>
  <path class="d" d="M108 268L60 220H30"/><text x="30" y="214">Ø92 H7</text>
  <path class="d" d="M304 156L340 120H370"/><text x="336" y="114">Ø38</text>
  <rect x="12" y="462" width="148" height="28" fill="none" stroke="#0b0c0d" stroke-width=".6"/>
  <text class="t" x="20" y="480">Shematski prikaz · M 1:2</text>
</svg>'''

# red notes on the traced photos, in the 864 x 1080 space of the image files
def note(marks, labels):
    out = "".join(f'<path class="ax" d="M{x-w} {y}H{x+w}M{x} {y-h}V{y+h}"/>' for x, y, w, h in marks)
    for x, y, tx, ty, text, end in labels:
        lx = tx + 190 if end else tx - 190
        out += (f'<circle cx="{x}" cy="{y}" r="7"/><path d="M{x} {y}L{tx} {ty}H{lx}"/>'
                f'<text x="{lx}" y="{ty-14}" text-anchor="{"end" if end else "start"}">{text}</text>')
    return f'<svg class="note" viewBox="0 0 864 1080">{out}</svg>'

def lens(base, alt, first="Risba"):
    return (f'{base}<div class="alt" aria-hidden="true">{alt}</div><i class="ring" aria-hidden="true"></i>'
            f'<button type="button" class="flip" aria-pressed="false" aria-label="Pokaži: {first.lower()}"><span>{first}</span></button>')

def traced(n, alt, marks, labels):
    return lens(f'<img src="img/faza-{n}.webp" alt="{alt}" width="864" height="1080" loading="lazy">',
                f'<img src="img/risba-{n}.webp" alt="" width="864" height="1080" loading="lazy">' + note(marks, labels))

# ---------------- pages ----------------
def home():
    steps = [
        ("Risba", "Pregled risbe", "Preverimo mere, tolerance, material in način vpetja ter predlagamo postopek.",
         lens(drawing(), '<img src="img/del-1.webp" alt="" width="864" height="1080" loading="lazy">', "Izdelek")),
        ("Priprava", "Program in vpetje", "CAM program, izbira orodij in vpenjalne priprave za 5-osni center.", traced(2, "Obdelovalni center HERMLE C400 v delavnici", [(604, 500, 150, 130)],
                [(505, 420, 420, 250, "Krmilnik", False), (330, 560, 260, 700, "Delovni prostor", False)])),
        ("Obdelava", "5-osno rezkanje", "Zahtevna geometrija z več strani v enem vpetju, s sprotno kontrolo mer.", traced(3, "Ročica med 5-osnim rezkanjem", [(516, 200, 60, 210), (308, 420, 120, 90)],
                [(526, 235, 620, 150, "Rezkar", True), (640, 580, 610, 400, "Obdelovanec", True), (330, 740, 260, 900, "Vpetje", False)])),
        ("Kontrola", "Končni del", "Končna kontrola in, na zahtevo, merilni protokol ob dobavi.", traced(4, "Končana strojna elementa", [(262, 325, 200, 170), (595, 665, 150, 90)],
                [(400, 250, 540, 130, "Izvrtina", True), (595, 695, 560, 880, "Obdelan rob", True)])),
    ]
    case = "".join(f'<article><div class="frame">{media}</div><div class="stage"><b>{stage}</b><span>{i+1} / 4</span></div>'
                   f'<div><h3>{t}</h3><p>{d}</p></div></article>' for i, (stage, t, d, media) in enumerate(steps))
    return f'''
<section class="hero"><div class="grid">
  <div class="copy">
    <div>
      <h1 class="d1 reveal">Strojni deli<br>po vaši risbi.</h1>
      <p class="lead reveal w2">Struženje, 3- in 5-osno rezkanje, brušenje in žična erozija pod eno streho. Od prvega prototipa do serije, iz Omote pri Semiču.</p>
      <div class="btns reveal w3"><a class="btn red" href="kontakt.html#povprasevanje">Pošljite risbo {ARROW}</a><a class="btn ghost" href="storitve.html">Zmogljivosti</a></div>
    </div>
    <div class="facts reveal w4">
      <div><small>Tradicija</small><b>20+ let</b></div>
      <div><small>Struženje</small><b class="num">Ø 750 mm</b></div>
      <div><small>Rezkanje</small><b>5 osi</b></div>
      <div><small>Količine</small><b>od 1 kosa</b></div>
    </div>
  </div>
  {hero_photo()}
</div></section>

<section class="sec intro"><div class="wrap"><div class="grid12">
  <span class="label">O podjetju</span>
  <div class="say">Že več kot 20 let izdelujemo manjše in srednje velike strojne elemente po naročilu. <span>Za stranke iz avtomobilske industrije, robotike in drugih tehničnih panog, ki potrebujejo zanesljivo kakovost in kratke dobavne roke.</span>
    <div class="inds"><span>Avtomobilska industrija</span><span>Robotika</span><span>Medicinski pripomočki</span><span>Predelava plastike</span><span>Elektroindustrija</span></div>
    <p style="margin-top:32px"><a class="link" href="o-podjetju.html">Spoznajte podjetje {ARROW}</a></p></div>
  <figure><figcaption>Strojni park v Omoti pri Semiču. Družinsko podjetje, sodobno opremljena proizvodnja.</figcaption>
  <img src="{im('strojni-park')}" alt="Strojni park podjetja Kovinarstvo Ivanetič" loading="lazy"></figure>
</div></div></section>

<section class="sec steel"><div class="wrap">
  {head("Primer iz proizvodnje", "Od risbe do končnega dela.", aside="Kako poteka izdelava zahtevnega 5-osno rezkanega dela, od prvega pregleda risbe do dobave.")}
  <div class="dimline" aria-hidden="true"><i></i><span>En dobavitelj, en odgovoren sogovornik</span><i></i></div>
  <div class="case">{case}</div>
</div></section>

<section class="sec white"><div class="wrap">
  {head("Zmogljivosti", "Devet postopkov, ena delavnica.", ("storitve.html", "Vse storitve"))}
  {capability_index()}
</div></section>

<section class="sec dark"><div class="wrap">
  {head("Strojni park", "Delovna območja, v merilu.", aside="Pet strojnih skupin pokriva dele od drobnih puš do gredi dolžine 1,5 metra.")}
  {machine_bars()}
</div></section>

<section class="sec"><div class="wrap">
  {head("Iz naše proizvodnje", "Deli, ki smo jih izdelali.", ("storitve.html#galerija", "Celotna galerija"))}
  {gallery(GALLERY[:6])}
</div></section>

<section class="sec white"><div class="wrap qgrid">
  <div class="l"><span class="label">Kakovost</span><h2 class="d2" style="margin-top:28px">Natančnost, ki jo lahko preverite.</h2>
  <p class="lead muted" style="margin-top:28px">Mere spremljamo med obdelavo, ne šele na koncu. Na zahtevo priložimo merilni protokol.</p>
  <p style="margin-top:32px"><a class="link" href="kakovost.html">Kakovost in certifikati {ARROW}</a></p></div>
  <div class="r"><div class="qlist">
    <div><h3>Sprotna kontrola</h3><p>Spremljanje dimenzij in obdelave v vsaki fazi izdelave.</p></div>
    <div><h3>Merilni protokol</h3><p>Na zahtevo stranke priložen k dobavi.</p></div>
    <div><h3>Dokumentirani procesi</h3><p>Sistem vodenja kakovosti po standardu ISO 9001:2015.</p></div>
  </div></div>
</div></section>
{cta()}'''


def services():
    nav = "".join(f'<a href="#{s[0]}">{s[2]}</a>' for s in SERVICES) + '<a href="#galerija">Galerija</a>'
    blocks = []
    for sid, ic, name, short, spec, plate, text, use, specs, pics in SERVICES:
        dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in specs)
        dl = f"<dl>{dl}</dl>" if dl else ""
        use_html = f'<p class="use"><b>Tipični izdelki</b>{use}</p>' if use else ""
        if pics:
            media = f'<div class="pics{" one" if len(pics) == 1 else ""}">' + "".join(f'<img src="{im(p)}" alt="{escape(name)}" loading="lazy">' for p in pics) + "</div>"
        else:
            media = f'<div class="plate">{ico(ic)}<div><p class="k">{plate}</p><small>{name}</small></div></div>'
        blocks.append(f'<article class="sd" id="{sid}"><div class="body"><h2>{name}</h2><p class="lead">{text}</p>{use_html}{dl}</div>{media}</article>')
    return f'''
{phero("Storitve", "Celovita obdelava kovin in plastike.", "Devet postopkov, en dobavitelj. Posamezni kosi, prototipi in serije iz kovin, aluminija in plastike, dvo- in tridimenzionalno.", "valj-s-spiralnimi-utori", "Valj s spiralnimi utori", "50% 50%")}
<section class="sec" style="padding-top:clamp(56px,7vw,112px)"><div class="wrap svc-layout">
  <nav class="svc-nav" aria-label="Storitve">{nav}</nav>
  <div>{"".join(blocks)}</div>
</div></section>
<section class="sec dark" id="strojni-park"><div class="wrap">{head("Strojni park", "Delovna območja, v merilu.")}{machine_bars()}</div></section>
<section class="sec" id="galerija"><div class="wrap">{head("Galerija", "Izdelki in obdelava.")}{gallery(GALLERY)}</div></section>
{cta()}'''


def about():
    return f'''
{phero("O podjetju", "Družinsko podjetje, industrijska natančnost.", "Kovinarstvo Ivanetič d.o.o. iz Omote pri Semiču že več kot 20 let izdeluje strojne elemente in obdeluje kovine ter plastiko po naročilu.", "strojni-park", "Strojni park v Omoti pri Semiču", "50% 60%")}
<section class="sec intro"><div class="wrap"><div class="grid12">
  <span class="label">Kdo smo</span>
  <div class="say">Izdelujemo manjše in srednje velike strojne elemente. <span>Proizvodnja je prilagojena serijskim izdelkom ter izdelavi posameznih in prototipskih strojnih delov, na CNC in klasičnih strojih.</span></div>
</div></div></section>
<section class="sec white"><div class="wrap">
  {head("Naše prednosti", "Na čem gradimo dolgoročna sodelovanja.")}
  <div class="vals">
    <div><b>Izkušnje</b><p>Več kot 20 let tradicije v kovinarstvu in obdelavi po naročilu.</p></div>
    <div><b>Ekipa</b><p>Usposobljen kader, redno izobraževanje in strokovno znanje.</p></div>
    <div><b>Natančnost</b><p>Skrbna obdelava in sprotna kontrola izdelkov v vsaki fazi.</p></div>
    <div><b>Oprema</b><p>5-osni HERMLE C400, CNC stružnice, brušenje in žična erozija.</p></div>
  </div>
</div></section>
<section class="sec"><div class="wrap split">
  <div class="a"><img src="{im('obdelava-v-cnc-centru')}" alt="Obdelava strojnega elementa v CNC centru" loading="lazy" style="object-position:45% 50%"></div>
  <div class="b"><span class="label">Naše stranke</span><h2 class="d3">Tehnološko zahtevni izdelki in kratki dobavni roki.</h2>
  <p class="lead muted">Naše stranke prihajajo s specializiranih tehničnih področij, med drugim iz avtomobilske industrije in robotike.</p>
  <p>Dolgoletne izkušnje, usposobljen kader, natančnost in prilagodljivost v logistiki so temelj dolgoročnega sodelovanja. Naš cilj je nuditi kakovostne storitve, pridobivati nove stranke in nadgrajevati znanje.</p>
  <p>Nudimo stružene in rezkane dele iz kovin, aluminija in plastike. Ponudba obsega tudi brušenje, varjenje, krivljenje in kaljenje. Kontrolo izdelka izvajamo že pri sami izdelavi.</p>
  <p><a class="link" href="storitve.html#strojni-park">Oglejte si strojni park {ARROW}</a></p></div>
</div></section>
<section class="sec white"><div class="wrap">{head("Iz delavnice", "Utrinki iz proizvodnje.")}{gallery([("hermle-c400", "HERMLE C400 v delavnici", "Strojni park"), ("5-osno-rezkanje-element", "Ročica med 5-osnim rezkanjem", "Rezkanje"), ("strojna-elementa", "Strojna elementa po naročilu", "Končni deli")])}</div></section>
{cta()}'''


def quality():
    return f'''
{phero("Kakovost", "Kakovost, preverjena med izdelavo.", "Kakovost izdelkov preverjamo že med obdelavo, ne šele na koncu. Na zahtevo stranke priložimo merilni protokol.", "okroglo-brusenje", "Okroglo brušen strojni del", "50% 45%")}
<section class="sec white"><div class="wrap">
  {head("Kako zagotavljamo kakovost", "Natančnost v vsaki fazi.")}
  <div class="vals three">
    <div><b>Kontrola</b><p>Sprotno spremljanje dimenzij in obdelave na stroju in po vsaki operaciji.</p></div>
    <div><b>Dokumentacija</b><p>Preglednost postopkov in dokumentacije za vsako naročilo.</p></div>
    <div><b>Izboljševanje</b><p>Nadgrajevanje znanja, opreme in proizvodnih procesov.</p></div>
  </div>
</div></section>
<section class="sec"><div class="wrap qgrid">
  <div class="l"><span class="label">Certifikat</span><h2 class="d2" style="margin-top:28px">ISO 9001:2015</h2>
  <p class="lead muted" style="margin-top:24px">Sistem vodenja kakovosti po standardu ISO 9001:2015.</p></div>
  <div class="r"><div class="facts-tbl">
    <div><dt>Številka certifikata</dt><dd>SI010381</dd></div>
    <div><dt>Obdobje arhivske kopije</dt><dd class="num">21. 10. 2023 – 20. 10. 2026</dd></div>
    <div><dt>Aktualna dokumentacija</dt><dd><a class="link" href="mailto:{MAIL}?subject=Aktualna%20dokumentacija%20ISO%209001">Na zahtevo {ARROW}</a></dd></div>
  </div>
  <div class="iso"><div class="seal">ISO<br>9001<br>2015</div><p class="note">Prikazani podatki se nanašajo na arhivsko kopijo certifikata. Za aktualno dokumentacijo se obrnite na podjetje.</p></div></div>
</div></section>
{cta('Merilni<br>protokol<em>?</em>', "Označite ga v povpraševanju in ga priložimo ob dobavi.")}'''


def projects():
    stars = "".join(f'<circle r="1.7" fill="#ffcc00" cx="{12*cos(i*pi/6):.2f}" cy="{12*sin(i*pi/6):.2f}"/>' for i in range(12))
    return f'''
{phero("EU projekti", "Ponovni zagon kovinarske proizvodnje.", "Projekt, sofinanciran iz Evropskega sklada za regionalni razvoj: nova oprema, usposabljanja in trajnostna strategija.", "hermle-c400", "Strojni park", "50% 50%")}
<section class="sec"><div class="wrap qgrid">
  <div class="l"><span class="label">Evropski sklad za regionalni razvoj</span>
  <h2 class="d3" style="margin-top:28px">Ponovni zagon predelave kovin in ohranjanje zaposlitev s širitvijo proizvodnega sortimana, nabora strank in trajnostno strategijo</h2>
  <div class="facts-tbl" style="margin-top:36px">
    <div><dt>Številka projekta</dt><dd>C2130-21500027 / OP20.07371/1</dd></div>
    <div><dt>Kratek naziv</dt><dd>Ponovni zagon kovinarske proizvodnje</dd></div>
    <div><dt>Vrednost projekta</dt><dd class="num">199.996,50 EUR</dd></div>
  </div>
  <div class="eu" style="margin-top:28px"><span class="flag" aria-hidden="true"><svg width="34" height="34" viewBox="-17 -17 34 34">{stars}</svg></span>
  <span>Naložbo sofinancirata Republika Slovenija in Evropska unija iz Evropskega sklada za regionalni razvoj.</span></div></div>
  <div class="r prose">
    <h3>Namen projekta</h3>
    <p>Namen projekta je podpreti ponovni zagon podjetja in omogočiti 100-odstotno ohranitev obstoječih delovnih mest kot v obdobju pred krizo COVID-19. To bomo zagotovili z nakupom opreme, izvedbo usposabljanj, spremembo trženjskih procesov in pripravo trajnostne strategije.</p>
    <p>Z nakupom nove opreme bo podjetje lahko diverzificiralo prodajo na trge, ki so v krizi COVID-19 manj prizadeti: izdelovanje izdelkov za različne robote, medicinske pripomočke, predelavo plastike, električno industrijo in druge panoge. Večji nabor potencialnih naročnikov bo zmanjšal tveganje izgube trga, naročil in delovnih mest ter odvisnost od posameznih naročnikov.</p>
    <p>Podjetje bo z novo opremo in novimi produkti za druge industrije lahko nadomestilo izpad naročil prejšnjih naročnikov. S trajnostno strategijo bomo poskrbeli za celovit načrt trajnostnega razvoja in vzdržnosti podjetja ter trajnostno ravnanje z odpadki.</p>
    <h3>Financiranje</h3>
    <p class="muted">Projekt sofinancirata Republika Slovenija in Evropska unija iz Evropskega sklada za regionalni razvoj. Projekt se financira iz Operativnega programa za izvajanje evropske kohezijske politike v obdobju 2014–2020, v okviru prednostne osi »Dinamično in konkurenčno podjetništvo za zeleno gospodarsko rast«, prednostne naloge »Spodbujanje podjetništva, zlasti z omogočanjem lažje gospodarske izrabe novih idej in spodbujanjem ustanavljanja novih podjetij, vključno s podjetniškimi inkubatorji« in specifičnega cilja »Povečanje dodane vrednosti MSP«.</p>
  </div>
</div></section>'''


def contact():
    procs = '<option value="">Izberite</option>' + "".join(f"<option>{s[2]}</option>" for s in SERVICES) + "<option>Kombinacija postopkov</option>"
    people = [("Milan Ivanetič", "Direktor", "+386 31 415 391"), ("Uroš Ivanetič", "Vodja proizvodnje", "+386 40 883 126"),
              ("Pisarna", "Stacionarni telefon", "+386 7 306 78 05"), ("Pisarna", "Mobilni telefon", "+386 40 133 891")]
    ppl = "".join(f'<div><span><b>{n}</b><span>{r}</span></span><a href="tel:{t.replace(" ", "")}">{t}</a></div>' for n, r, t in people)
    up = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M12 16V4M7 9l5-5 5 5M4 15v5h16v-5"/></svg>'
    return f'''
<section class="dark chero"><div class="wrap">
  <p class="crumb" style="font-size:14px;color:var(--on-2);margin-bottom:clamp(24px,4vw,56px)"><a href="index.html">Domov</a> &nbsp;/&nbsp; Kontakt</p>
  <h1 class="big reveal">Pošljite<br>risbo.</h1>
  <div class="direct reveal w2">
    <div><small>Pisarna</small><a href="tel:{PHONE_HREF}">{PHONE}</a></div>
    <div><small>E-pošta</small><a href="mailto:{MAIL}">{MAIL}</a></div>
    <div><small>Naslov</small><a href="https://maps.google.com/?q=Omota+8,+8333+Semi%C4%8D" target="_blank" rel="noopener">Omota 8, 8333 Semič</a></div>
  </div>
</div></section>
<section class="sec" id="povprasevanje"><div class="wrap cgrid">
  <div class="f">
    <span class="label">Povpraševanje</span>
    <h2 class="d3" style="margin:24px 0 48px">Opišite, kaj potrebujete. Pripravimo ponudbo.</h2>
    <form id="rfq" novalidate>
      <label class="fld" for="f-name">Ime in priimek *<input id="f-name" name="name" required autocomplete="name"></label>
      <label class="fld" for="f-company">Podjetje<input id="f-company" name="company" autocomplete="organization"></label>
      <label class="fld" for="f-email">E-pošta *<input id="f-email" name="email" type="email" required autocomplete="email"></label>
      <label class="fld" for="f-phone">Telefon<input id="f-phone" name="phone" type="tel" autocomplete="tel"></label>
      <label class="fld" for="f-process">Postopek<select id="f-process" name="process">{procs}</select></label>
      <label class="fld" for="f-material">Material<input id="f-material" name="material" placeholder="npr. 42CrMo4, AlMg3, POM"></label>
      <label class="fld" for="f-qty">Količina<input id="f-qty" name="qty" placeholder="npr. 1 prototip ali 200 kosov letno"></label>
      <label class="fld" for="f-due">Želeni rok<input id="f-due" name="due" type="date"></label>
      <label class="fld full" for="f-msg">Opis zahteve *<textarea id="f-msg" name="msg" required placeholder="Tolerance, površinska obdelava, posebne zahteve"></textarea></label>
      <label class="drop full" for="f-file">{up}<span><b>Risba ali 3D model</b><span id="f-file-name">Povlecite datoteko sem ali kliknite za izbiro</span></span>
        <input id="f-file" name="file" type="file" accept=".pdf,.dxf,.dwg,.step,.stp,.igs,.iges"></label>
      <label class="chk full" for="f-protocol"><input id="f-protocol" name="protocol" type="checkbox"> Potrebujem merilni protokol ob dobavi</label>
      <label class="chk full" for="f-gdpr"><input id="f-gdpr" name="gdpr" type="checkbox" required> Strinjam se, da podatke uporabite za odgovor na to povpraševanje. *</label>
      <p class="formmsg" id="formmsg" role="status">Odprli smo vaš poštni program s pripravljenim sporočilom. Risbo priložite in sporočilo pošljite.</p>
      <div class="full"><button class="btn ink" type="submit">Pošlji povpraševanje {ARROW}</button></div>
    </form>
  </div>
  <aside>
    <span class="label">Kontaktne osebe</span>
    <div class="people" style="margin-top:24px">{ppl}</div>
    <p style="margin-top:36px"><b>KOVINARSTVO IVANETIČ d.o.o.</b><br>Omota 8, 8333 Semič<br>Slovenija</p>
    <p class="muted" style="margin-top:14px;font-size:15px">ID za DDV: SI 93955146<br>TRR (NLB): SI56 0243 0001 3879 971</p>
    <p class="note" style="margin-top:36px">Podatke iz povpraševanja (ime, e-pošta, sporočilo ter morebitno podjetje in telefon) uporabimo izključno za odgovor na vaše povpraševanje. Za vprašanja glede obdelave podatkov pišite na <a href="mailto:{MAIL}" style="text-decoration:underline">{MAIL}</a>.</p>
  </aside>
</div></section>
<iframe class="map" title="Lokacija: Omota 8, Semič" loading="lazy" src="https://www.google.com/maps?q=Omota+8,+8333+Semi%C4%8D&amp;output=embed"></iframe>'''


PAGES = [
    ("index.html", "Kovinarstvo Ivanetič | Strojni deli po naročilu, CNC struženje in rezkanje", "CNC struženje do Ø 750 mm, 5-osno rezkanje, okroglo brušenje in žična erozija po risbi. Prototipi in serije iz Semiča, Slovenija.", home),
    ("storitve.html", "Storitve | Kovinarstvo Ivanetič", "CNC struženje, 3- in 5-osno rezkanje HERMLE C400, okroglo brušenje, žična erozija, varjenje MIG/TIG, kaljenje in dopolnilne obdelave.", services),
    ("o-podjetju.html", "O podjetju | Kovinarstvo Ivanetič", "Družinsko podjetje iz Omote pri Semiču z več kot 20-letno tradicijo v obdelavi kovin in plastike.", about),
    ("kakovost.html", "Kakovost | Kovinarstvo Ivanetič", "Sprotna kontrola kakovosti, merilni protokol na zahtevo in sistem vodenja kakovosti ISO 9001:2015.", quality),
    ("projekti.html", "EU projekti | Kovinarstvo Ivanetič", "Ponovni zagon kovinarske proizvodnje, sofinanciran iz Evropskega sklada za regionalni razvoj.", projects),
    ("kontakt.html", "Kontakt | Kovinarstvo Ivanetič", "Pošljite risbo za ponudbo. Omota 8, 8333 Semič. Tel. +386 7 306 78 05.", contact),
]

def layout(fname, title, desc, main):
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == fname else ""}>{t}</a>' for h, t in NAV)
    svc = "".join(f'<li><a href="storitve.html#{s[0]}">{s[2]}</a></li>' for s in SERVICES[:6])
    ld = ('{"@context":"https://schema.org","@type":"LocalBusiness","name":"KOVINARSTVO IVANETIČ d.o.o.",'
          '"address":{"@type":"PostalAddress","streetAddress":"Omota 8","postalCode":"8333","addressLocality":"Semič","addressCountry":"SI"},'
          f'"telephone":"{PHONE}","email":"{MAIL}","vatID":"SI93955146","url":"https://www.kovinarstvoivanetic.si/"}}')
    return f'''<!DOCTYPE html>
<html lang="sl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="theme-color" content="#0b0c0d">
<meta name="robots" content="noindex, nofollow">
<meta property="og:type" content="website"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE}{'' if fname == 'index.html' else fname}"><meta property="og:locale" content="sl_SI">
<meta property="og:image" content="{SITE}img/predogled.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Rotor med 5-osnim CNC rezkanjem"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="img/icon.png"><link rel="apple-touch-icon" href="img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@200..600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css?v={VER['css/site.css']}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><div class="wrap">
  <a class="logo" href="index.html" aria-label="Kovinarstvo Ivanetič, domov"><img src="img/logo.png" alt="Kovinarstvo Ivanetič" width="161" height="30"></a>
  <nav aria-label="Glavni meni">{nav}</nav>
  <a class="tel" href="tel:{PHONE_HREF}">{PHONE}</a>
  <a class="btn red" href="kontakt.html#povprasevanje">Pošljite risbo</a>
  <button class="burger" type="button" aria-label="Meni" aria-expanded="false"><i></i><i></i></button>
</div></header>
<main>{main}</main>
<footer><div class="wrap">
  <div class="cols">
    <div class="brand"><img src="img/logo.png" alt="Kovinarstvo Ivanetič"><p style="max-width:34ch">Strojni deli po naročilu. Struženje, rezkanje, brušenje in obdelava kovin. Več kot 20 let tradicije.</p></div>
    <div class="c1"><h4>Storitve</h4><ul>{svc}</ul></div>
    <div class="c2"><h4>Podjetje</h4><ul><li><a href="o-podjetju.html">O podjetju</a></li><li><a href="kakovost.html">Kakovost</a></li><li><a href="projekti.html">EU projekti</a></li><li><a href="kontakt.html">Kontakt</a></li></ul></div>
    <div class="c3"><h4>Kontakt</h4><ul><li>Omota 8, 8333 Semič</li><li><a href="tel:{PHONE_HREF}">{PHONE}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li>ID za DDV SI 93955146</li></ul></div>
  </div>
  <p class="word" aria-hidden="true">Ivanetič</p>
  <div class="legal"><span>© 2026 KOVINARSTVO IVANETIČ d.o.o. · Koncept prenove spletne strani, ni uradna stran</span><a href="projekti.html">Sofinancirano iz Evropskega sklada za regionalni razvoj</a></div>
</div></footer>
<script src="js/site.js?v={VER['js/site.js']}"></script>
</body>
</html>
'''

if __name__ == "__main__":
    for fname, title, desc, fn in PAGES:
        (ROOT / fname).write_text(layout(fname, title, desc, fn()), encoding="utf-8")
        print("wrote", fname)
