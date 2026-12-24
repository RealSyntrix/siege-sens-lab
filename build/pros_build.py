import os, re, json, datetime, html, statistics, collections
from common import HEAD, FOOT, D, canon

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pros.txt')
K = 0.28647889757
CHECKED = 'December 2, 2026'
TODAY = datetime.date.today().isoformat()

REGIONS = {  # raw -> (code, label)
    'NA': ('na', 'North America'), 'EU': ('eu', 'Europe'), 'SA': ('sa', 'South America'),
    'BR': ('sa', 'South America'), 'APAC North': ('apac', 'APAC North'), 'Asia': ('asia', 'Asia'),
    'OCE': ('oce', 'Oceania'), 'China': ('cn', 'China'),
}
REGION_ORDER = ['na', 'eu', 'sa', 'apac', 'asia', 'oce', 'cn']
REGION_LABEL = {c: l for c, l in REGIONS.values()}

def L(cm, d=1, unit=True):
    # a length: stored in cm, shown in inches by default, switched by the in/cm toggle
    t = f'<span data-cm="{cm:.4f}" data-d="{d}">{cm / 2.54:.{d}f}</span>'
    return t + (' <span data-u>in</span>' if unit else '')

NOTES = {
    'Dfuzr': 'With the default 0.02 multiplier, 82 sens would work out to about ' + L(4.0, 1) + ' per 360, so this uses the 0.00223 multiplier he has been listed with before, which gives a normal Siege sens.',
}

def cm360(dpi, sens, mult):
    return 360 / (sens * mult * K) / dpi * 2.54

def esc(s):
    return html.escape(str(s), quote=True)

def fmt_num(x):
    s = ('%g' % x)
    return s

players = []
for line in open(DATA):
    line = line.strip()
    if not line:
        continue
    name, reg, team, rid, dpi, h, v, m, ads, fov, ratio, mouse, upd = line.split('|')
    team = team.replace('Black Dragon|', 'Black Dragons')
    code, rlabel = REGIONS[reg]
    a = dict(re.findall(r'([\d.]+)[xX]=(\d+)', ads))
    p = dict(name=name, region=code, rlabel=rlabel, team=team, rid=int(rid), dpi=int(dpi), h=float(h), v=float(v),
             m=float(m), a1=int(a.get('1', 0)) or None, a25=int(a.get('2.5', 0)) or None, fov=int(fov), ratio=ratio,
             mouse='' if mouse == 'N/A' else mouse, upd=upd)
    for k in ('h', 'v'):
        if p[k] == int(p[k]):
            p[k] = int(p[k])
    p['cm'] = cm360(p['dpi'], p['h'], p['m'])
    p['eq'] = p['h'] * p['m'] / 0.02
    p['edpi'] = p['dpi'] * p['eq']
    p['flag'] = p['cm'] < 8 or p['cm'] > 120
    p['vflag'] = not 0.4 <= p['v'] / p['h'] <= 2.5  # vertical wildly different from horizontal: likely a typo
    players.append(p)

# slugs
names = collections.Counter(p['name'].lower() for p in players)
for p in players:
    base = re.sub(r'[^a-z0-9]+', '-', p['name'].lower()).strip('-')
    p['slug'] = base + ('-' + p['region'] if names[p['name'].lower()] > 1 else '')

players.sort(key=lambda p: p['name'].lower())
for p in players:
    p['dname'] = p['name'] + (' (' + p['team'] + ')' if names[p['name'].lower()] > 1 else '')
good = [p for p in players if not p['flag']]
cms = sorted(p['cm'] for p in good)
median_cm = statistics.median(cms)
dpi_counts = collections.Counter(p['dpi'] for p in good)
top_dpi, top_dpi_n = dpi_counts.most_common(1)[0]

FAMILIES = [('Superstrike', 'Logitech G Pro X2 Superstrike'), ('Superlight', 'Logitech G Pro X Superlight'),
            ('Viper', 'Razer Viper'), ('DeathAdder', 'Razer DeathAdder'), ('Zowie', 'Zowie'), ('Lamzu', 'Lamzu'),
            ('Finalmouse', 'Finalmouse'), ('Pulsar', 'Pulsar')]
fam = collections.Counter()
with_mouse = [p for p in players if p['mouse']]
for p in with_mouse:
    for key, label in FAMILIES:
        if key.lower() in p['mouse'].lower():
            fam[label] += 1
            break
top_mouse, top_mouse_n = fam.most_common(1)[0]

def band(cm):
    return 'fast' if cm < 25 else 'medium' if cm <= 40 else 'slow'

def hue(team):
    h = 0
    for ch in team:
        h = (h * 31 + ord(ch)) % 360
    return h

def initials(name):
    n = re.sub(r'[^A-Za-z0-9]', '', name)
    return (n[:2] if len(n) > 1 else n).upper()

def avatar(p, size=''):
    hu = hue(p['team'])
    return f'<span class="av{size}" style="--h:{hu}" aria-hidden="true">{esc(initials(p["name"]))}</span>'

def share_code(p):
    ratio = p['ratio'].split(' ')[0].replace(':', 'x')
    ads = '_'.join(str(x) for x in (p['a1'], p['a25']) if x)
    return f"SSL1-{p['dpi']}-{fmt_num(p['h'])}-{fmt_num(p['v'])}-{fmt_num(p['m'])}-{p['fov']}-{ratio}-A{ads}-{re.sub(r'[^A-Za-z0-9_]', '', p['name'])}"

PROS_CSS = r"""
.av,.av-l{display:inline-grid;place-items:center;flex:none;border-radius:12px;color:#fff;font:700 17px/1 "Barlow Condensed",sans-serif;letter-spacing:.02em;
 background:linear-gradient(140deg,hsl(var(--h) 72% 52%),hsl(calc(var(--h) + 35) 70% 30%));box-shadow:inset 0 0 0 1px rgba(255,255,255,.18),0 2px 6px rgba(0,0,0,.25);width:42px;height:42px}
.av-l{width:84px;height:84px;border-radius:20px;font-size:36px}
.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:28px;align-items:center;margin-bottom:22px}
@media(max-width:860px){.hero{grid-template-columns:minmax(0,1fr)}}
.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.tile .big{font-size:clamp(28px,4vw,40px)}.tile .sub{font-size:14px;color:var(--mute)}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{font:600 15px Barlow,sans-serif;min-height:40px;padding:0 14px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
.chip[aria-pressed=true]{background:var(--red);border-color:var(--red);color:#fff}
.chip .n{opacity:.7;margin-left:4px;font-weight:400}.chip[aria-pressed=true] .n{opacity:1}
.ctrl{display:grid;grid-template-columns:100px 100px 120px minmax(0,1fr) 190px;gap:12px;align-items:end}
@media(max-width:760px){.ctrl{grid-template-columns:repeat(3,minmax(0,1fr))}.ctrl .wide{grid-column:1/-1}}
.plist{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--panel)}
.prow{display:grid;grid-template-columns:minmax(190px,2fr) 62px 74px 78px minmax(130px,1.3fr) 72px 92px minmax(120px,1.4fr);gap:10px;align-items:center;padding:10px 14px;border-top:1px solid var(--line);color:var(--ink);text-decoration:none;font-size:15px}
.prow:first-child{border-top:0}
a.prow:hover{background:light-dark(#f6f8fa,#1a2b39)}a.prow:focus-visible{outline:3px solid var(--red);outline-offset:-3px}
.prow.head{background:light-dark(#eef2f5,#112029);font-size:13px;color:var(--mute);padding-block:6px}
.prow.head button{font:600 13px Barlow,sans-serif;background:none;border:0;color:inherit;cursor:pointer;padding:6px 0;min-height:32px;text-align:left}
.prow.head button[data-sort]{color:var(--red)}.prow.head button[data-sort=up]::after{content:" ▲" / ""}.prow.head button[data-sort=down]::after{content:" ▼" / ""}
.who{display:flex;gap:12px;align-items:center;min-width:0}.who b{display:block;font-size:16px}.who small{display:block;color:var(--mute);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.cmc{display:grid;grid-template-columns:44px minmax(0,1fr);gap:8px;align-items:center}
.bar{height:8px;border-radius:4px;background:light-dark(#e3e8ec,#24384a);overflow:hidden}.bar i{display:block;height:100%;background:var(--red);border-radius:4px}
.mouse{color:var(--mute);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.warn{color:#d98a00;font-weight:600}
.empty{padding:28px;text-align:center;color:var(--mute)}
@media(max-width:760px){
 .prow.head{display:none}
 .prow{grid-template-columns:repeat(3,minmax(0,1fr));grid-template-areas:"who who who" "dpi sens cm" "ads fov edpi";gap:8px 10px;padding:14px}
 .prow>*{grid-area:auto}.c-who{grid-area:who}.c-dpi{grid-area:dpi}.c-sens{grid-area:sens}.c-cm{grid-area:cm}.c-ads{grid-area:ads}.c-fov{grid-area:fov}.c-edpi{grid-area:edpi}.c-mouse{display:none}
 .prow .num{text-align:left}.prow [data-l]::before{content:attr(data-l);display:block;font-size:12px;color:var(--mute)}
 .cmc{grid-template-columns:minmax(0,1fr);gap:0}.cmc .bar{display:none}.c-cm .num{color:var(--red);font-weight:700}
}
.fig{position:relative;height:190px}.fig svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mtxt{font-size:24px!important;white-space:normal!important;line-height:1.15}
@media(max-width:600px){.mtxt{font-size:18px!important}.tile .big{font-size:30px}}
.crumbs{font-size:14px;color:var(--mute);margin:0 0 16px}.crumbs a{color:var(--mute)}
.pt{display:grid;grid-template-columns:minmax(0,1.3fr) repeat(4,minmax(0,1fr));gap:12px;margin:12px 0}
.pt .feat{grid-row:span 2;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(160deg,hsl(var(--h) 60% 40% / .28),transparent 70%),var(--panel)}
.pt .feat .big{font-size:clamp(44px,7vw,64px)!important}
.pt .wtile{grid-column:span 2}
@media(max-width:760px){.pt{grid-template-columns:repeat(2,minmax(0,1fr))}.pt .feat{grid-column:1/-1;grid-row:auto}}
.phead{flex-wrap:nowrap!important}.phead>div{min-width:0}
@media(max-width:600px){.av-l{width:60px;height:60px;font-size:26px;border-radius:15px}.phead{gap:14px!important}}
.phead{display:flex;gap:20px;align-items:center;flex-wrap:wrap;margin-bottom:20px}
.phead h1{margin:0}.phead .meta{color:var(--mute)}
.plist2{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
.mini{display:flex;gap:10px;align-items:center;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--panel);color:var(--ink);text-decoration:none}
.mini:hover{border-color:var(--red)}.mini>span{min-width:0}.mini b{display:block}.mini small{display:block;color:var(--mute);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.note{border-left:3px solid #d98a00;padding:8px 12px;background:light-dark(#fff7e6,#2a2210);border-radius:0 8px 8px 0;margin:14px 0}
.cmp{font-size:19px;margin:14px 0 0}
.src{font-size:14px;color:var(--mute)}
"""

def head(title, desc, canonical, wide=True):
    h = HEAD.format(title=title, desc=desc).replace('</style>', PROS_CSS + '</style>', 1)
    h = canon(h, canonical.lstrip('/'))
    if wide:
        h = h.replace('<main>', '<main class="wide" style="max-width:1240px">')
    return h

def foot(script=''):
    f = FOOT
    if script:
        f = f.replace('</body>', '<script>\n{\n' + script + '\n}\n</script>\n</body>')
    return f

# ---------------- index page ----------------
js_players = [dict(n=p['name'], s=p['slug'], t=p['team'], r=p['region'], dpi=p['dpi'], h=p['h'], v=p['v'], m=p['m'],
                   a1=p['a1'], a25=p['a25'], fov=p['fov'], ar=p['ratio'], mo=p['mouse'], cm=round(p['cm'], 3),
                   e=round(p['edpi']), f=p['flag'], hu=hue(p['team']), i=initials(p['name'])) for p in players]
rc = collections.Counter(p['region'] for p in players)
chips = '<button class="chip" data-r="all" aria-pressed="true">All<span class="n">%d</span></button>' % len(players) + ''.join(
    f'<button class="chip" data-r="{c}" aria-pressed="false">{REGION_LABEL[c]}<span class="n">{rc[c]}</span></button>' for c in REGION_ORDER if rc[c])

body = f'''<div class="hero">
  <div>
    <h1>R6 pro settings</h1>
    <p style="margin:0">Sens, DPI, ADS, FOV and mouse for <b>{len(players)} Rainbow Six Siege pros</b> across every major region, converted to <span data-u="per">in/360</span> so you can compare them fairly. Enter your own sens (and multiplier, if you changed it) to see where you land and which pros play closest to you.</p>
  </div>
  <div class="tiles">
    <div class="tile"><div class="lab">Pros tracked</div><div class="big r">{len(players)}</div><div class="sub">{len(set(p["team"] for p in players))} teams, {len([c for c in REGION_ORDER if rc[c]])} regions</div></div>
    <div class="tile"><div class="lab">Median sens</div><div class="big"><span data-cm="{median_cm:.4f}">{median_cm/2.54:.1f}</span><small data-u>in</small></div><div class="sub">per 360°</div></div>
    <div class="tile"><div class="lab">Most used DPI</div><div class="big">{top_dpi}</div><div class="sub">{round(top_dpi_n/len(good)*100)}% of pros</div></div>
    <div class="tile"><div class="lab">Most used mouse</div><div class="big mtxt">{esc(top_mouse)}</div><div class="sub">{top_mouse_n} of {len(with_mouse)} pros who list one</div></div>
  </div>
</div>

<div class="tool" style="margin-top:0">
  <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:baseline">
    <h2 style="margin:0">How fast do pros aim?</h2><span class="lab" id="youlab">Enter your sens below to see yourself on the chart</span>
  </div>
  <div class="fig" id="hist" role="img" aria-label="Chart of how many pros use each turn distance range"><svg></svg></div>
</div>

<div class="tool">
  <div class="ctrl">
    <div><label for="dpi">Your DPI</label><input type="number" id="dpi" min="50" step="50" placeholder="800"></div>
    <div><label for="sens">Your sens</label><input type="number" id="sens" min="1" step="1" placeholder="10"></div>
    <div><label for="mult">Multiplier</label><input type="number" id="mult" min="0.0001" step="0.001" value="0.02"></div>
    <div class="wide"><label for="q">Search player, team or mouse</label><input type="search" id="q" placeholder="e.g. G2, Shaiiko or Superstrike"></div>
    <div class="wide"><label for="sort">Sort by</label><select id="sort"><option value="n">Name</option><option value="cm" id="sortcm">in/360 (fast to slow)</option><option value="-cm" id="sortcm2">in/360 (slow to fast)</option><option value="e">eDPI (low to high)</option><option value="t">Team</option><option value="dpi">DPI (low to high)</option><option value="-dpi">DPI (high to low)</option><option value="-e">eDPI (high to low)</option><option value="-n">Name (Z to A)</option><option value="close">Closest to my sens</option></select></div>
  </div>
  <div class="chips" id="chips" style="margin-top:16px" role="group" aria-label="Region">{chips}</div>
  <p class="cmp" id="you" aria-live="polite"></p>
</div>

<div class="plist" id="plist">
  <div class="prow head">
    <span><button data-k="n">Player</button></span><span class="num"><button data-k="dpi">DPI</button></span><span class="num">Sens</span><span class="num"><button data-k="e">eDPI</button></span>
    <span><button data-k="cm"><span data-u="per">in/360</span></button></span><span class="num">ADS 1x / 2.5x</span><span class="num">FOV · ratio</span><span>Mouse</span>
  </div>
  <div id="rows"></div>
</div>
<p class="src">Settings checked {CHECKED}; each player page shows when their settings were last updated. eDPI and <span data-u="per">in/360</span> are converted to the default 0.02 multiplier so everyone compares fairly. Rows marked ⚠ have values that look like a typo and are left out of the stats. Spot something out of date? Let us know on the <a href="/contact.html">contact page</a>.</p>

<h2>Should you copy a pro's sens?</h2>
<p>A pro's sens is a good place to start, not a finish line. Their settings are built around their own mousepad, arm or wrist style and thousands of hours of muscle memory. Use this list to see what range works at the top level, then use the <a href="/#finder">sens finder</a> to tune your own.</p>
<h2>Why pros use slow sens in Siege</h2>
<p>Siege is about holding tight angles, pre-aiming head level and winning the first shot. You rarely need to spin around in a split second like in a fast arena shooter. A lower sens makes small corrections more precise, which is why the median pro here sits at {L(median_cm, 0)} per 360°.</p>
<h2>What is the multiplier some pros use?</h2>
<p>Some pros change the hidden MouseSensitivityMultiplierUnit in GameSettings.ini from the default 0.02 to something smaller, like 0.01, 0.002 or 0.001, and raise their in-game sens to match. It gives finer steps between sens values, which is why you'll see pros on sens like 55 or 82. This page converts everyone back to the default so eDPI and <span data-u="per">in/360</span> line up. Learn more on the <a href="/edpi.html">eDPI page</a>.</p>
'''

index_js = 'const P=' + json.dumps(js_players, separators=(',', ':')) + ';\n' + r"""
const $=id=>document.getElementById(id);
const K=0.28647889757,cm360=(s,d,m=0.02)=>360/(s*m*K)/d*2.54;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const MAXCM=80;let region='all',me=null;
const REG={na:'NA',eu:'EU',sa:'SA',apac:'APAC N',asia:'Asia',oce:'OCE',cn:'China'};
try{const s=JSON.parse(localStorage.getItem('sensLab')||'{}');if(s.dpi)$('dpi').value=s.dpi;if(s.hori)$('sens').value=s.hori;if(s.unit)$('mult').value=s.unit}catch(e){}
const hr=location.hash.slice(1);if(REG[hr])region=hr;
function row(p){
  const w=Math.min(100,p.cm/MAXCM*100).toFixed(1);
  const sens=p.h===p.v?p.h:p.h+'/'+p.v;
  return `<a class="prow" href="/pros/${p.s}.html">
  <span class="c-who who"><span class="av" style="--h:${p.hu}" aria-hidden="true">${esc(p.i)}</span><span style="min-width:0"><b>${esc(p.n)}${p.f?' <span class="warn" title="Values look unusual and may be a typo">⚠</span>':''}</b><small>${esc(p.t)} · ${REG[p.r]}</small></span></span>
  <span class="c-dpi num" data-l="DPI">${p.dpi}</span>
  <span class="c-sens num" data-l="Sens">${sens}${p.m!==0.02?`<small class="lab" style="display:block">×${p.m}</small>`:''}</span>
  <span class="c-edpi num" data-l="eDPI">${p.e.toLocaleString()}</span>
  <span class="c-cm cmc" data-l="${U.per}"><span class="num">${U.f(p.cm)}</span><span class="bar"><i style="width:${w}%"></i></span></span>
  <span class="c-ads num" data-l="ADS 1x / 2.5x">${p.a1??'–'} / ${p.a25??'–'}</span>
  <span class="c-fov num" data-l="FOV · ratio">${p.fov} · ${esc(p.ar.split(' ')[0])}</span>
  <span class="c-mouse mouse" title="${esc(p.mo)}">${esc(p.mo||'–')}</span></a>`;
}
function render(){
  const dpi=parseFloat($('dpi').value),s=parseFloat($('sens').value),m=parseFloat($('mult').value)>0?parseFloat($('mult').value):0.02;
  me=dpi>0&&s>0?cm360(s,dpi,m):null;
  const q=$('q').value.trim().toLowerCase();
  let list=P.filter(p=>(region==='all'||p.r===region)&&(!q||[p.n,p.t,p.mo].some(x=>x.toLowerCase().includes(q))));
  const sv=$('sort').value;
  const by={n:(a,b)=>a.n.localeCompare(b.n,undefined,{sensitivity:'base'}),t:(a,b)=>a.t.localeCompare(b.t)||a.n.localeCompare(b.n),cm:(a,b)=>a.cm-b.cm,e:(a,b)=>a.e-b.e,dpi:(a,b)=>a.dpi-b.dpi||a.cm-b.cm};
  if(sv==='close'){if(me)list.sort((a,b)=>(a.f-b.f)||Math.abs(a.cm-me)-Math.abs(b.cm-me));else list.sort(by.n)}
  else if(sv[0]==='-')list.sort((a,b)=>(a.f-b.f)||-by[sv.slice(1)](a,b));
  else list.sort((a,b)=>(['cm','e'].includes(sv)?(a.f-b.f):0)||by[sv](a,b));
  document.querySelectorAll('.prow.head button').forEach(x=>{const k=x.dataset.k;const on=sv===k||sv==='-'+k;x.setAttribute('aria-pressed',on);if(on)x.dataset.sort=sv[0]==='-'?'down':'up';else delete x.dataset.sort});
  $('rows').innerHTML=list.length?list.map(row).join(''):'<div class="empty">No pros match that search.</div>';
  document.querySelectorAll('#chips .chip').forEach(c=>c.setAttribute('aria-pressed',c.dataset.r===region));
  const good=P.filter(p=>!p.f);
  if(me){
    const slower=good.filter(p=>p.cm>me+0.05).length,faster=good.filter(p=>p.cm<me-0.05).length,pS=Math.round(slower/good.length*100),pF=Math.round(faster/good.length*100);
    const close=[...good].sort((a,b)=>Math.abs(a.cm-me)-Math.abs(b.cm-me)).slice(0,3);
    $('you').innerHTML=`You turn at <b>${U.f(me)} ${U.per}</b>${Math.abs(m-0.02)>1e-9?` (same as ${(s*m/0.02).toFixed(2)} sens at the default 0.02)`:''}. ${pS}% of pros use a slower sens than you and ${pF}% use a faster one. Closest to you: `+close.map(p=>`<a href="/pros/${p.s}.html">${esc(p.n)}</a> (${U.f(p.cm)})`).join(', ')+'.';
    $('youlab').textContent='The red line is you';
    try{const st=JSON.parse(localStorage.getItem('sensLab')||'{}');st.dpi=dpi;st.hori=s;st.unit=m;localStorage.setItem('sensLab',JSON.stringify(st))}catch(e){}
  }else{$('you').textContent='';$('youlab').textContent='Enter your sens below to see yourself on the chart'}
  hist();
}
const fig=$('hist'),svg=fig.querySelector('svg');
function hist(){
  const W=fig.clientWidth,H=fig.clientHeight;if(!W)return;
  // bins in the chosen unit: 5 cm or 2 in wide
  const inch=U.unit==='in',step=inch?2:5,MAXU=inch?32:MAXCM,meU=me&&U.v(me),bins=Array.from({length:MAXU/step+1},()=>0);
  P.filter(p=>!p.f&&(region==='all'||p.r===region)).forEach(p=>bins[Math.min(bins.length-1,Math.floor(U.v(p.cm)/step))]++);
  const max=Math.max(1,...bins),pb=22,pt=16,bw=W/bins.length;
  const small=W<520;
  let out='';
  bins.forEach((n,i)=>{const h=(H-pb-pt)*n/max,x=i*bw+2,y=H-pb-h;
    const inMe=meU&&meU>=i*step&&(meU<(i+1)*step||i===bins.length-1&&meU>=MAXU);
    out+=`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(1,bw-4).toFixed(1)}" height="${h.toFixed(1)}" rx="3" fill="${inMe?'#e8352a':'currentColor'}" opacity="${inMe?1:.28}"><title>${i*step}–${(i+1)*step} ${U.unit}: ${n} pros</title></rect>`;
    if(n&&!small)out+=`<text x="${(x+bw/2-2).toFixed(1)}" y="${(y-4).toFixed(1)}" text-anchor="middle" font-size="11" fill="currentColor" opacity=".7">${n}</text>`;
    if(i%(small?4:2)===0)out+=`<text x="${(i*bw).toFixed(1)}" y="${H-4}" font-size="12" fill="currentColor" opacity=".7">${i*step}${i===0?' '+U.unit:''}</text>`;
  });
  if(me){const x=Math.min(W-2,meU/step*bw);out+=`<line x1="${x}" x2="${x}" y1="${pt-6}" y2="${H-pb}" stroke="#e8352a" stroke-width="2.5"/><text x="${Math.min(W-30,x+6)}" y="${pt}" font-size="13" font-weight="700" fill="#e8352a">You</text>`}
  svg.innerHTML=out;
}
const ro=new ResizeObserver(hist);ro.observe(fig);
document.querySelectorAll('#chips .chip').forEach(c=>c.onclick=()=>{region=c.dataset.r;history.replaceState(null,'',region==='all'?location.pathname:'#'+region);render()});
document.querySelectorAll('.prow.head button').forEach(b=>b.onclick=()=>{const k=b.dataset.k,sel=$('sort');sel.value=sel.value===k?'-'+k:k;render()});
['dpi','sens','mult','q','sort'].forEach(id=>$(id).addEventListener('input',render));
const sortLab=()=>{$('sortcm').textContent=U.per+' (fast to slow)';$('sortcm2').textContent=U.per+' (slow to fast)'};
addEventListener('unitchange',()=>{sortLab();render()});sortLab();
render();
"""
open(os.path.join(D, 'pros.html'), 'w').write(
    head('R6 pro settings: sens, DPI & ADS for %d pros' % len(players),
         'Rainbow Six Siege pro settings for %d players: sensitivity, DPI, eDPI, cm/360, ADS, FOV and mouse, with a tool to find the pros closest to your sens.' % len(players),
         '/pros.html') + body + foot(index_js))

# ---------------- player pages ----------------
os.makedirs(os.path.join(D, 'pros'), exist_ok=True)
for f in os.listdir(os.path.join(D, 'pros')):
    os.remove(os.path.join(D, 'pros', f))

def pct_faster(p):  # share of pros with a faster sens (lower cm/360)
    return round(sum(1 for q in good if q['cm'] < p['cm'] - 0.05) / len(good) * 100)
def pct_slower(p):  # share of pros with a slower sens (higher cm/360)
    return round(sum(1 for q in good if q['cm'] > p['cm'] + 0.05) / len(good) * 100)

for p in players:
    n = esc(p['dname'])
    sens_txt = f"{fmt_num(p['h'])}" if p['h'] == p['v'] else f"{fmt_num(p['h'])} horizontal / {fmt_num(p['v'])} vertical"
    sens_short = f"{fmt_num(p['h'])}" if p['h'] == p['v'] else f"{fmt_num(p['h'])}/{fmt_num(p['v'])}"
    similar = sorted((q for q in good if q is not p), key=lambda q: abs(q['cm'] - p['cm']))[:6]
    mates = [q for q in players if q['team'] == p['team'] and q is not p]
    code = share_code(p)
    mult_line = ''
    if p['m'] != 0.02:
        mult_line = f" Because {n} uses a {fmt_num(p['m'])} multiplier instead of the default 0.02, that {fmt_num(p['h'])} sens feels the same as {p['eq']:.2f} at the default."
    if p['flag']:
        speed = f"Those numbers work out to {L(p['cm'])} per 360°, which is far outside the normal range for Siege, so one of the listed values is probably a typo."
    else:
        speed = (f"That works out to <b>{L(p['cm'])} per 360°</b> and an eDPI of {round(p['edpi']):,}, a {band(p['cm'])} sens by Siege standards. "
                 f"Of the {len(good)} pros we track, {pct_faster(p)}% use a faster sens and {pct_slower(p)}% use a slower one.")
    ads_txt = ''
    if p['a1'] or p['a25']:
        ads_txt = f" For ADS they run {p['a1'] or '–'} on 1x and {p['a25'] or '–'} on 2.5x,"
    else:
        ads_txt = ' They play'
    mouse_txt = f" Their mouse is the {esc(p['mouse'])}." if p['mouse'] else ''
    prose = (f"<p>{n} plays for {esc(p['team'])} in {p['rlabel']}. They use {p['dpi']} DPI with an in-game sensitivity of {sens_txt} "
             f"and a {fmt_num(p['m'])} multiplier. {speed}{mult_line}</p>"
             f"<p>{ads_txt.strip()} with a field of view of {p['fov']} on a {esc(p['ratio'])} aspect ratio.{mouse_txt}</p>")
    note = ''
    if p['flag']:
        note = f'<div class="note">⚠ These settings look unusual ({L(p["cm"], 1, False)} <span data-u="per">in/360</span>). One of the values may be a typo, so double-check before copying them. This player is left out of the site-wide stats.</div>'
    if p['vflag']:
        note += f'<div class="note">⚠ The listed vertical sens ({fmt_num(p["v"])}) is far from the horizontal ({fmt_num(p["h"])}), so it may be a typo. Check it before copying.</div>'
    if p['name'] in NOTES:
        note += f'<div class="note">{NOTES[p["name"]]}</div>'
    small_tiles = [
        ('eDPI', f"{round(p['edpi']):,}"), ('DPI', str(p['dpi'])), ('Sens', sens_short), ('Multiplier', fmt_num(p['m'])),
        ('ADS 1x', str(p['a1'] or '–')), ('ADS 2.5x', str(p['a25'] or '–')), ('FOV', str(p['fov'])), ('Aspect ratio', esc(p['ratio'])),
    ]
    feat = (f'<div class="tile feat" style="--h:{hue(p["team"])}"><div class="lab"><span data-u>in</span> per 360°</div>'
            f'<div class="big r">{L(p["cm"], 1, False)}<small data-u>in</small></div>'
            f'<div class="sub">{"Unusual value, may be a typo" if p["flag"] else band(p["cm"]).capitalize() + " sens · pro median is " + L(median_cm)}</div></div>')
    tiles_html = feat + ''.join(f'<div class="tile"><div class="lab">{l}</div><div class="big" style="font-size:30px">{v}</div></div>' for l, v in small_tiles)
    mouse_tile = f'<div class="tile" style="margin-top:12px"><div class="lab">Mouse</div><div style="font-size:19px;font-weight:600">{esc(p["mouse"]) if p["mouse"] else "Not listed"}</div></div>'
    def mini(q):
        return f'<a class="mini" href="/pros/{q["slug"]}.html">{avatar(q)}<span><b>{esc(q["name"])}</b><small>{esc(q["team"])} · {L(q["cm"])}</small></span></a>'
    mates_html = (f'<h2>{esc(p["team"])} teammates</h2><div class="plist2">' + ''.join(mini(q) for q in mates) + '</div>') if mates else ''
    faq = f'''<h2>What is {n}'s R6 sens?</h2>
<p>{n} uses {sens_txt} sensitivity at {p['dpi']} DPI with a {fmt_num(p['m'])} multiplier{', with ADS at ' + str(p['a1']) + ' (1x) and ' + str(p['a25']) + ' (2.5x)' if p['a1'] and p['a25'] else ''}.</p>
<h2>What DPI does {n} use?</h2>
<p>{n} plays on {p['dpi']} DPI.</p>
''' + (f'''<h2>What mouse does {n} use?</h2>
<p>{n} uses the {esc(p['mouse'])}.</p>
''' if p['mouse'] else '')
    body = f'''<p class="crumbs"><a href="/pros.html">Pro settings</a> › <a href="/pros.html#{p['region']}">{p['rlabel']}</a> › {n}</p>
<div class="phead">{avatar(p, '-l')}<div><h1>{n} R6 settings</h1><div class="meta">{esc(p['team'])} · {p['rlabel']} · Updated {esc(p['upd'])}</div></div></div>
{note}
<div class="pt">{tiles_html}</div>
{mouse_tile}
<div class="actions"><a class="btn p" style="display:inline-flex;align-items:center;text-decoration:none" href="/?c={esc(code)}">Load {n}'s settings into the calculator</a><a class="btn" style="display:inline-flex;align-items:center;text-decoration:none" href="/share.html?c={esc(code)}">Share code</a></div>

<div class="tool">
  <h2 style="margin-top:0">Compare with your sens</h2>
  <div class="g3">
    <div><label for="dpi">Your DPI</label><input type="number" id="dpi" min="50" step="50" placeholder="800"></div>
    <div><label for="sens">Your sens</label><input type="number" id="sens" min="1" step="1" placeholder="10"></div>
    <div><label for="mult">Your multiplier <span class="hint">· default 0.02</span></label><input type="number" id="mult" min="0.0001" step="0.001" value="0.02"></div>
  </div>
  <p class="cmp" id="out" aria-live="polite">Enter your DPI and sens to compare with {n}.</p>
</div>

<h2>About {n}'s setup</h2>
{prose}

<h2>Pros with a similar sens</h2>
<div class="plist2">{''.join(mini(q) for q in similar)}</div>
{mates_html}
{faq}
<p class="src">Settings last updated {esc(p['upd'])}. Pros change their settings often, so these may not be their very latest. <span data-u="per">in/360</span> and eDPI are calculated by Siege Sens Lab at the default 0.02 multiplier. <a href="/pros.html">See all {len(players)} pros</a>.</p>
'''
    pjs = f"const PCM={p['cm']:.4f},PN={json.dumps(p['dname'])},FLAG={'true' if p['flag'] else 'false'};" + r"""
const $=id=>document.getElementById(id);const K=0.28647889757,cm360=(s,d,m=0.02)=>360/(s*m*K)/d*2.54;
try{const s=JSON.parse(localStorage.getItem('sensLab')||'{}');if(s.dpi)$('dpi').value=s.dpi;if(s.hori)$('sens').value=s.hori;if(s.unit)$('mult').value=s.unit}catch(e){}
function go(){
  const d=parseFloat($('dpi').value),s=parseFloat($('sens').value),mv=parseFloat($('mult').value),m=mv>0?mv:0.02,nd=Math.abs(m-0.02)>1e-9;
  if(!(d>0&&s>0))return;
  const me=cm360(s,d,m),r=PCM/me,match=360/(PCM/2.54*d)/(m*K);
  const rel=Math.abs(r-1)<0.03?`You and ${PN} turn at almost exactly the same speed.`:
    `${PN}'s sens is ${r>1?'slower':'faster'} than yours: they move the mouse ${r>1?r.toFixed(2)+'× as far as you':'only '+Math.round(r*100)+'% as far as you'} for a full turn.`;
  $('out').innerHTML=FLAG?`You turn at <b>${U.f(me)} ${U.per}</b>. ${PN}'s listed settings look unusual, so this comparison may not be accurate.`:
    `You turn at <b>${U.f(me)} ${U.per}</b>, ${PN} turns at <b>${U.f(PCM)} ${U.unit}</b>. ${rel} To match ${PN} at ${d} DPI${nd?` and your ${m} multiplier`:''}, set your sens to <b>${match.toFixed(2)}</b>${Math.abs(match-Math.round(match))>0.05?` (closest whole number: ${Math.max(1,Math.round(match))})`:''}.`;
  try{const st=JSON.parse(localStorage.getItem('sensLab')||'{}');st.dpi=d;st.hori=s;st.unit=m;localStorage.setItem('sensLab',JSON.stringify(st))}catch(e){}
}
['dpi','sens','mult'].forEach(id=>$(id).addEventListener('input',go));addEventListener('unitchange',go);go();
"""
    title = f"{p['dname']} R6 settings: sens, DPI & ADS"
    desc = (f"{p['name']} ({p['team']}) Rainbow Six Siege settings: {sens_short} sens at {p['dpi']} DPI, "
            f"{p['cm']:.1f} cm/360, ADS {p['a1'] or '–'}/{p['a25'] or '–'}, FOV {p['fov']}, {p['ratio']}"
            + (f", {p['mouse']}" if p['mouse'] else '') + '.')
    out = head(title, esc(desc), f"/pros/{p['slug']}.html", wide=False).replace('<main>', '<main style="max-width:1000px">', 1) + body + foot(pjs)
    open(os.path.join(D, 'pros', p['slug'] + '.html'), 'w').write(out)

# ---------------- sitemap ----------------
pages = ['', 'edpi.html', 'fov.html', 'graphics.html', 'convert.html', 'pros.html', 'share.html', 'guide.html', 'about.html', 'contact.html', 'privacy.html'] + ['pros/%s.html' % p['slug'] for p in players]
x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>https://siegesenslab.com/{pg}</loc><lastmod>{TODAY}</lastmod></url>\n' for pg in pages) + '</urlset>\n'
open(os.path.join(D, 'sitemap.xml'), 'w').write(x)

print(len(players), 'players', len(good), 'good', 'median', round(median_cm, 1), 'top dpi', top_dpi, top_dpi_n, 'mouse', top_mouse, top_mouse_n, len(with_mouse))
print('flagged:', [(p['name'], round(p['cm'], 1)) for p in players if p['flag']])
print('slugs dup check', len(set(p['slug'] for p in players)))
