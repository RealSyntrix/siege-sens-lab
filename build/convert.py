from common import *

# Builds site/convert.html: hipfire sens converter between Siege and other shooters (same cm/360).
def page(fname, title, desc, body, script):
    h = HEAD.format(title=title, desc=desc).replace('<main>', '<main class="wide">')
    h = h.replace('</style>', '''.big{font:700 44px/1 Barlow,sans-serif;color:var(--red);margin:6px 0 2px}
.big small{font-size:18px;color:var(--mute);margin-left:6px;font-weight:600}
td.n b{color:var(--ink)}tr.me td{color:var(--red);font-weight:700}
.swap{font:600 15px Barlow,sans-serif;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer;margin-top:28px}
</style>''', 1)
    out = h + body + FOOT.replace('</body>', '<script>\n{\n' + script + '\n}\n</script>\n</body>')
    open(os.path.join(D, fname), 'w').write(canon(out, fname))

page('convert.html', 'Siege sens converter: Valorant, CS2, Apex, Fortnite and more',
'Convert your sensitivity between Rainbow Six Siege and Valorant, CS2, Apex Legends, Overwatch 2, Call of Duty, Fortnite, Marvel Rivals and Deadlock with the same cm/360.',
'''<h1>Sens converter</h1>
<p>Bring your aim from another game into Siege, or take your Siege sens somewhere else. This matches your <b>hipfire turn distance</b> (<span data-u="per">in/360</span>), so a full turn takes the same mouse movement in both games.</p>

<div class="tool">
  <div class="g2">
    <div>
      <h2 style="margin-top:0">From</h2>
      <label for="g1">Game</label><select id="g1"></select>
      <label for="s1">Sensitivity <span class="hint" id="s1h"></span></label><input type="number" id="s1" step="any" min="0">
      <label for="d1">Mouse DPI</label><input type="number" id="d1" step="1" min="50">
      <div id="m1w"><label for="m1">Siege multiplier <span class="hint">· GameSettings.ini, default 0.02</span></label><input type="number" id="m1" step="any" min="0"></div>
    </div>
    <div>
      <h2 style="margin-top:0">To</h2>
      <label for="g2">Game</label><select id="g2"></select>
      <label for="d2">Mouse DPI</label><input type="number" id="d2" step="1" min="50">
      <div id="m2w"><label for="m2">Siege multiplier <span class="hint">· GameSettings.ini, default 0.02</span></label><input type="number" id="m2" step="any" min="0"></div>
      <button class="swap" id="swap" type="button">⇄ Swap games</button>
    </div>
  </div>
  <div style="margin-top:20px">
    <div class="lab">Set this in <span id="g2n"></span></div>
    <div class="big" id="out">–</div>
    <p id="note" class="mute" style="margin:6px 0 0"></p>
  </div>
  <div class="actions"><button class="btn p" id="copy">Copy</button><span class="hint" id="copied" aria-live="polite"></span></div>
</div>

<h2>Same turn in every game</h2>
<p class="mute" id="tabhint"></p>
<div class="scroll"><table><thead><tr><th>Game</th><th class="n">Sensitivity</th><th class="n">eDPI</th></tr></thead><tbody id="tab"></tbody></table></div>

<h2>What this does and doesn't match</h2>
<p><b>It matches hipfire 360 distance.</b> Every shooter turns your view a fixed amount per mouse count. The converter uses each game's value, so a full turn feels the same distance on your pad. It's the most common way to carry aim between games, and the best starting point.</p>
<p><b>FOV changes the feel a little.</b> Siege's FOV is measured differently from most games, so the same <span data-u="per">in/360</span> can look slightly faster or slower on screen. If it feels off, adjust a step or two, then lock it in with the <a href="/#finder">sens finder</a>.</p>
<p><b>ADS and scopes don't carry over directly.</b> Every game handles zoom differently. Set your hipfire here, then dial in Siege's ADS values in the <a href="/">calculator</a>.</p>
<p><b>Siege only takes whole numbers.</b> If your converted Siege sens lands between two numbers, the closest one can be a few percent off. Set the multiplier in GameSettings.ini to 0.002 for steps that are 10 times finer. The converter shows the exact value to use when that helps.</p>
<p><b>Turn off mouse acceleration</b> in Windows (untick "Enhance pointer precision") and in any game that has it, or no converter can match your aim.</p>
''',
r"""
const $=id=>document.getElementById(id);
const SIEGE_K=0.2864788976; // Siege: degrees per count = sens x multiplier x 0.2865 (0.00573 at the default 0.02)
// [name, degrees per count at sens 1, decimals the game takes, unit shown]
const G={
 siege:['Rainbow Six Siege',null,0,''],
 val:['Valorant',0.07,3,''],
 cs2:['CS2',0.022,2,''],
 apex:['Apex Legends',0.022,2,''],
 ow2:['Overwatch 2',0.0066,2,''],
 cod:['Call of Duty (MW, Warzone, BO)',0.0066,2,''],
 fn:['Fortnite',0.005555,1,'%'],
 mr:['Marvel Rivals',0.0175,2,''],
 dl:['Deadlock',0.044,2,'']};
const yaw=(g,m)=>g==='siege'?m*SIEGE_K:G[g][1];
const num=id=>parseFloat($(id).value);
['g1','g2'].forEach(id=>{for(const k in G){const o=document.createElement('option');o.value=k;o.textContent=G[k][0];$(id).appendChild(o)}});
let st={g1:'val',s1:0.4,d1:800,m1:0.02,g2:'siege',d2:800,m2:0.02};
try{const l=JSON.parse(localStorage.getItem('sensLab')||'null');if(l&&l.dpi>0){st.d1=st.d2=l.dpi;if(l.unit>0)st.m1=st.m2=l.unit}}catch(e){} // your DPI from the calculator
try{Object.assign(st,JSON.parse(localStorage.getItem('sslConv')||'{}'))}catch(e){}
if(!G[st.g1])st.g1='val';if(!G[st.g2])st.g2='siege';
['g1','s1','d1','m1','g2','d2','m2'].forEach(k=>{$(k).value=st[k]});
const fmtN=(v,d)=>{const r=Number(v.toFixed(d));return r.toLocaleString(undefined,{maximumFractionDigits:d})};
let last='',lastSet=null;
function go(){
  ['g1','g2'].forEach(k=>st[k]=$(k).value);['s1','d1','m1','d2','m2'].forEach(k=>{const v=num(k);if(Number.isFinite(v))st[k]=v});
  $('m1w').hidden=st.g1!=='siege';$('m2w').hidden=st.g2!=='siege';
  $('s1h').textContent=st.g1==='fn'?'· percent, e.g. 6.5':st.g1==='siege'?'· horizontal sens':'';
  $('g2n').textContent=G[st.g2][0];
  const s1=num('s1'),d1=num('d1'),d2=num('d2'),m1=st.g1==='siege'?num('m1'):1,m2=st.g2==='siege'?num('m2'):1;
  const okv=[s1,d1,d2,m1,m2].every(x=>Number.isFinite(x)&&x>0);
  if(!okv){lastSet=null;$('out').textContent='–';$('note').textContent='Fill in every box with a number above 0.';$('tab').innerHTML='';last='';return}
  try{localStorage.setItem('sslConv',JSON.stringify(st))}catch(e){}
  const degIn=s1*yaw(st.g1,m1)*d1; // degrees per inch of mouse movement
  const cm=360/degIn*2.54;
  const exact=degIn/(yaw(st.g2,m2)*d2),dec=G[st.g2][2],set=Number(exact.toFixed(dec)),u=G[st.g2][3];
  let note=`Both turn 360° in ${fmtN(U.v(cm),1)} ${U.unit}.`;
  if(st.g2==='siege'){
    if(set<1||set>100)note+=set<1?` That's below Siege's minimum of 1. Raise your DPI or lower the multiplier.`:` That's above Siege's max of 100. Lower your DPI or raise the multiplier.`;
    else{const off=Math.abs(set/exact-1);
      if(off>0.02){const fine=degIn/(0.002*SIEGE_K*d2);note+=` Rounding to ${set} is ${Math.round(off*100)}% off. For an exact match, set the multiplier to 0.002 and use ${Math.round(fine)}${Math.round(fine)>100?' (too high for Siege, so use a lower DPI)':''}.`}
      else if(off>0.001)note+=` Rounded to a whole number, about ${(off*100).toFixed(1)}% off, which you won't feel.`}
    note+=' Set vertical to match, or keep your usual vertical ratio.';
  }
  lastSet=dec===0?(set<1?Number(exact.toFixed(2)):Math.round(exact)):set;
  $('out').innerHTML=(dec===0?(set<1?fmtN(exact,2):Math.round(exact)):fmtN(set,dec))+u+(st.g2==='siege'&&m2!==0.02?`<small>multiplier ${m2}</small>`:'');
  $('note').textContent=note;
  last=`${G[st.g1][0]} ${s1}${G[st.g1][3]} at ${d1} DPI = ${G[st.g2][0]} ${$('out').textContent} at ${d2} DPI (${fmtN(cm,1)} cm/360, ${fmtN(cm/2.54,1)} in/360)`;
  // every game at the target DPI
  $('tabhint').textContent=`Your ${fmtN(U.v(cm),1)} ${U.per} at ${d2} DPI in every game${st.g2==='siege'||st.g1==='siege'?`, Siege at multiplier ${st.g2==='siege'?m2:0.02}`:''}.`;
  const sm=st.g2==='siege'?m2:0.02;
  $('tab').innerHTML=Object.keys(G).map(k=>{const y=yaw(k,sm),d=G[k][2],s=Number((degIn/(y*d2)).toFixed(d));
    return `<tr class="${k===st.g2?'me':''}"><td>${G[k][0]}</td><td class="n"><b>${d===0?(s<1?'under 1':Math.round(s)):fmtN(s,d)}${G[k][3]}</b></td><td class="n">${k==='fn'?'–':Math.round(s*d2*(k==='siege'?sm/0.02:1)).toLocaleString()}</td></tr>`}).join('');
}
document.querySelectorAll('.tool input,.tool select').forEach(i=>i.addEventListener('input',go));
addEventListener('unitchange',go);
$('swap').onclick=()=>{const out=lastSet;const g=$('g1').value;$('g1').value=$('g2').value;$('g2').value=g;
  const d=$('d1').value;$('d1').value=$('d2').value;$('d2').value=d;const m=$('m1').value;$('m1').value=$('m2').value;$('m2').value=m;
  if(out)$('s1').value=out;go()};
$('copy').onclick=async()=>{if(!last)return;try{await navigator.clipboard.writeText(last);$('copied').textContent='Copied';setTimeout(()=>{$('copied').textContent=''},2500)}catch(e){$('copied').textContent=last}};
go();
""")
