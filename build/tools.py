from common import *

def page(fname, title, desc, body, script, wide=False):
    h = HEAD.format(title=title, desc=desc)
    if wide:
        h = h.replace('<main>', '<main class="wide">')
    out = h + body + FOOT.replace('</body>', '<script>\n{\n' + script + '\n}\n</script>\n</body>')
    open(os.path.join(D, fname), 'w').write(canon(out, fname))

COMMON_JS = r"""
const $=id=>document.getElementById(id);
const K=0.28647889757;
const cm360=(sens,dpi,unit=0.02)=>360/(sens*unit*K)/dpi*2.54;
const fmt=(n,d=1)=>Number.isFinite(n)?n.toFixed(d):'–';
const num=id=>{const v=parseFloat($(id).value);return v>0?v:NaN}; // blank, zero and negative all count as empty
const saved=()=>{try{const s=JSON.parse(localStorage.getItem('sensLab')||'null');return s&&typeof s==='object'?s:null}catch(e){return null}};
"""

# ---------------- eDPI ----------------
page('edpi.html', 'Siege eDPI calculator',
'Free Rainbow Six Siege eDPI calculator. Work out your eDPI and cm/360, compare with a friend, and keep the same feel when you change DPI.',
'''<h1>Siege eDPI calculator</h1>
<p>Enter your mouse DPI and in-game sensitivity to get your eDPI and <span data-u="per">in/360</span>. Use the second tool to keep the exact same feel when you switch DPI.</p>

<div class="tool">
  <div class="g3">
    <div><label for="dpi">Mouse DPI</label><input type="number" id="dpi" value="800" min="50" step="50"></div>
    <div><label for="sens">Horizontal sens</label><input type="number" id="sens" value="10" min="1" step="1"></div>
    <div><label for="mult">Multiplier <span class="hint">· default 0.02</span></label><input type="number" id="mult" value="0.02" min="0.001" step="0.001"></div>
  </div>
  <div class="reads" style="margin-top:18px">
    <div><div class="lab">eDPI</div><div class="big r" id="o-edpi">–</div></div>
    <div><div class="lab">cm per 360°</div><div class="big" id="o-cm">–</div></div>
    <div><div class="lab">Inches per 360°</div><div class="big" id="o-in">–</div></div>
    <div><div class="lab">Speed</div><div class="big" id="o-band" style="font-size:32px">–</div></div>
  </div>
  <p class="lab" id="o-norm" style="margin-top:10px"></p>
</div>

<div class="tool">
  <h2 style="margin-top:0">Changing DPI? Keep the same feel</h2>
  <div class="g3">
    <div><label for="newdpi">New DPI</label><input type="number" id="newdpi" value="1600" min="50" step="50"></div>
  </div>
  <div class="reads" style="margin-top:18px">
    <div><div class="lab">New sens to set</div><div class="big r" id="o-new">–</div></div>
    <div><div class="lab"><span data-u="per">in/360</span> after rounding</div><div class="big" id="o-newcm">–</div></div>
  </div>
  <p class="lab" id="o-newnote"></p>
</div>

<div class="tool">
  <h2 style="margin-top:0">Compare with a friend or a pro</h2>
  <div class="g3">
    <div><label for="dpi2">Their DPI</label><input type="number" id="dpi2" value="400" min="50" step="50"></div>
    <div><label for="sens2">Their sens</label><input type="number" id="sens2" value="9" min="1" step="1"></div>
    <div><label for="mult2">Their multiplier</label><input type="number" id="mult2" value="0.02" min="0.001" step="0.001"></div>
  </div>
  <p style="margin:16px 0 0;font-size:19px" id="o-cmp"></p>
</div>

<h2>What is eDPI?</h2>
<p>eDPI (effective DPI) is your mouse DPI multiplied by your in-game sensitivity. It lets you compare two setups that use different DPI. 400 DPI at 12 sens and 800 DPI at 6 sens are both 4,800 eDPI, and they feel exactly the same in game.</p>
<h2>Why <span data-u="per">in/360</span> is better than eDPI</h2>
<p>eDPI only works when both players use the same game and the same multiplier. <span data-u="per">in/360</span> is the physical distance you move your mouse to turn all the way around, so it means the same thing for everyone. It also tells you whether your sens fits your mousepad. For a full breakdown, see the <a href="/guide.html">sens guide</a>.</p>
<h2>What about the multiplier?</h2>
<p>Siege has a hidden setting called MouseSensitivityMultiplierUnit in GameSettings.ini. The default is 0.02. Some pros lower it to 0.002 so they can use bigger sens numbers for finer control, for example 90 at 0.002 feels the same as 9 at 0.02. This calculator converts everything back to the default so you can compare fairly.</p>
<h2>Which DPI should I use?</h2>
<p>400 and 800 are the most common in Siege, and 1600 is growing. Higher DPI with a lower in-game sens gives slightly smoother tracking, but the difference is small. What matters most is your <span data-u="per">in/360</span>. When you switch DPI, use the tool above so your aim doesn't change.</p>
<h2>Typical Siege ranges</h2>
<div class="scroll"><table><thead><tr><th><span data-u="per">in/360</span></th><th>eDPI at 0.02</th><th>Feel</th></tr></thead><tbody>
<tr><td>Under <span data-cm="25" data-d="0">10</span> <span data-u>in</span></td><td>Over about 6,400</td><td>Fast, wrist aim, aggressive entry</td></tr>
<tr><td><span data-cm="25" data-d="0">10</span> to <span data-cm="40" data-d="0">16</span> <span data-u>in</span></td><td>About 4,000 to 6,400</td><td>Medium, where most competitive players sit</td></tr>
<tr><td>Over <span data-cm="40" data-d="0">16</span> <span data-u>in</span></td><td>Under about 4,000</td><td>Slow, arm aim, precise holds</td></tr>
</tbody></table></div>
''',
COMMON_JS + r"""
const band=c=>c<25?'Fast':c<=40?'Medium':'Slow';
function go(){
  const dpi=num('dpi'),s=num('sens'),m=num('mult')||0.02;
  const eq=s*m/0.02, edpi=dpi*eq, c=cm360(s,dpi,m);
  $('o-edpi').textContent=Number.isFinite(edpi)?Math.round(edpi).toLocaleString():'–';
  $('o-cm').innerHTML=fmt(c)+'<small>cm</small>';
  $('o-in').innerHTML=fmt(c/2.54)+'<small>in</small>';
  $('o-band').textContent=Number.isFinite(c)?band(c):'–';
  $('o-norm').textContent=Math.abs(m-0.02)>1e-9?`Same as ${fmt(eq,2)} sens at the default 0.02 multiplier.`:'';
  const nd=num('newdpi'), exact=s*dpi/nd, r=Math.max(1,Math.round(exact));
  $('o-new').textContent=Number.isFinite(exact)?r:'–';
  $('o-newcm').innerHTML=fmt(U.v(cm360(r,nd,m)))+'<small>'+U.unit+'</small>';
  $('o-newnote').textContent=!Number.isFinite(exact)?'Fill in your DPI, sens and new DPI to get the matching sens.':r>100?`Siege only goes up to 100, so ${Math.round(nd)} DPI is too low to keep this feel.`:Math.abs(exact-r)>0.05?`The exact match is ${fmt(exact,2)}, but Siege only takes whole numbers. Your feel changes by about ${fmt(Math.abs(r-exact)/exact*100,0)}%.`:'This is an exact match.';
  const c2=cm360(num('sens2'),num('dpi2'),num('mult2')||0.02);
  if(!Number.isFinite(c)||!Number.isFinite(c2))$('o-cmp').textContent='Fill in both setups with numbers above 0 to compare them.';
  if(Number.isFinite(c)&&Number.isFinite(c2)){
    const diff=(c2-c)/c*100;
    const r=c2/c;
    $('o-cmp').textContent=Math.abs(diff)<2?`You're basically identical: ${fmt(U.v(c))} ${U.unit} vs ${fmt(U.v(c2))} ${U.unit} per 360.`:
      `They turn at ${fmt(U.v(c2))} ${U.per} and you turn at ${fmt(U.v(c))} ${U.unit}. Their sens is ${r>1?'slower':'faster'}: they move the mouse ${r>1?fmt(r,2)+'× as far as you':'only '+fmt(r*100,0)+'% as far as you'} for the same turn.`;
  }
}
{const s=saved();if(s){if(s.dpi>0)$('dpi').value=s.dpi;if(s.hori>0)$('sens').value=s.hori;if(s.unit>0)$('mult').value=s.unit;if(s.dpi===1600)$('newdpi').value=800}} // start from the calculator's settings
document.querySelectorAll('input').forEach(i=>i.addEventListener('input',go));addEventListener('unitchange',go);go();
""")

# ---------------- FOV ----------------
page('fov.html', 'Siege FOV converter',
'Convert Rainbow Six Siege FOV between vertical and horizontal for any aspect ratio, and match the FOV you use in other games.',
'''<h1>Siege FOV converter</h1>
<p>Siege's FOV slider is <b>vertical</b> FOV, while most other shooters use horizontal. Use this to see what your Siege FOV really looks like across the screen, or to match the FOV from another game.</p>

<div class="tool" id="monitor">
  <h2 style="margin-top:0">What's my monitor?</h2>
  <p class="mute" style="margin:0 0 4px">Pick the monitor you have. Size doesn't change the resolution: a 24 inch and a 27 inch 1440p monitor both have 2560×1440 pixels, they're just bigger.</p>
  <label for="mon">Your monitor</label>
  <select id="mon">
    <option value="">Choose your monitor…</option>
    <optgroup label="Regular (16:9)">
      <option value="1920x1080|24 or 27 inch 1080p|Full HD, also called FHD">24" or 27" 1080p (Full HD)</option>
      <option value="2560x1440|24, 27 or 32 inch 1440p|QHD, usually sold as “2K”">24", 27" or 32" 1440p (“2K”)</option>
      <option value="3840x2160|27 or 32 inch 4K|UHD, sold as “4K”">27" or 32" 4K</option>
      <option value="1920x1080|Laptop 1080p|Full HD">Laptop 1080p (15 to 17 inch)</option>
    </optgroup>
    <optgroup label="Taller (16:10)">
      <option value="1920x1200|24 inch 1920×1200|WUXGA">24" 1920×1200</option>
      <option value="2560x1600|16 inch laptop 2560×1600|QHD+, common on gaming laptops">Laptop 2560×1600 (16 inch)</option>
    </optgroup>
    <optgroup label="Ultrawide">
      <option value="2560x1080|29 or 34 inch ultrawide 1080p|UW-FHD">29" or 34" ultrawide 1080p</option>
      <option value="3440x1440|34 inch ultrawide 1440p|UWQHD">34" ultrawide 1440p</option>
      <option value="5120x1440|49 inch super ultrawide|Dual QHD, 32:9">49" super ultrawide</option>
    </optgroup>
  </select>
  <div id="monout" hidden>
    <p style="margin:14px 0 4px"><b id="mon-res"></b> <span class="mute" id="mon-name"></span></p>
    <p class="lab" style="margin:0 0 10px">In Siege, pick one of these under Display. Tap one to see its FOV below.</p>
    <div class="scroll"><table><thead><tr><th>Aspect ratio</th><th class="n">Full sharpness</th><th class="n">Lighter on FPS</th></tr></thead><tbody id="mon-rows"></tbody></table></div>
    <p class="lab" style="margin-top:10px">Not sure what you have? On Windows, go to Settings › System › Display and look at Display resolution.</p>
  </div>
</div>

<div class="tool">
  <h2 style="margin-top:0">Siege FOV to horizontal</h2>
  <div class="g2">
    <div><label for="vfov">Siege FOV <span class="hint">· 60 to 90</span></label><input type="number" id="vfov" value="90" min="60" max="90" step="1"></div>
    <div><label for="ar">Aspect ratio</label><select id="ar">
      <option value="16/9">16:9 · most monitors</option><option value="16/10">16:10</option><option value="3/2">3:2</option><option value="4/3">4:3</option><option value="5/4">5:4</option><option value="21/9">21:9 ultrawide</option><option value="32/9">32:9 super ultrawide</option></select></div>
  </div>
  <div class="reads" style="margin-top:18px">
    <div><div class="lab">Horizontal FOV</div><div class="big r" id="o-h">–</div></div>
    <div><div class="lab">Vertical FOV</div><div class="big" id="o-v">–</div></div>
  </div>
  <svg id="fan" viewBox="0 0 400 210" style="width:100%;max-width:520px;display:block;margin:12px auto 0" aria-label="Field of view diagram"></svg>
</div>

<div class="tool">
  <h2 style="margin-top:0">Match another game</h2>
  <div class="g2">
    <div><label for="hfov">Horizontal FOV you want</label><input type="number" id="hfov" value="103" min="40" max="170" step="0.1"></div>
    <div><label for="ar2">Your aspect ratio</label><select id="ar2">
      <option value="16/9">16:9</option><option value="16/10">16:10</option><option value="3/2">3:2</option><option value="4/3">4:3</option><option value="5/4">5:4</option><option value="21/9">21:9</option><option value="32/9">32:9</option></select></div>
  </div>
  <div class="actions" id="presets"><button class="btn" data-h="103" data-a="16/9">Valorant (103°)</button><button class="btn" data-h="106.26" data-a="16/9">CS2 at 16:9 (106°)</button><button class="btn" data-h="90" data-a="4/3">CS2 stretched 4:3 (90°)</button></div>
  <div class="reads" style="margin-top:18px">
    <div><div class="lab">Siege FOV to set</div><div class="big r" id="o-set">–</div></div>
    <div><div class="lab">Exact vertical</div><div class="big" id="o-exact">–</div></div>
  </div>
  <p class="lab" id="o-note"></p>
</div>

<h2>Is Siege FOV vertical or horizontal?</h2>
<p>Siege's FOV setting is vertical. The default is 60 and the max is 90. On a 16:9 monitor, 90 vertical works out to about 121° horizontal, which is why Siege at max FOV looks wider than other shooters at "90". The converter above shows the exact numbers for your screen.</p>
<h2>What FOV should I use in Siege?</h2>
<p>Most competitive players run 85 to 90. A wider FOV lets you see more of the screen edges, which helps you spot rotations and flanks. The tradeoff is that everything looks a little smaller and further away, so heads at long range are slightly harder to see. If you mostly play long angles, try a few points lower.</p>
<h2>Does aspect ratio change FOV?</h2>
<p>Yes. Siege keeps the vertical FOV the same and adds or removes horizontal view as the screen gets wider or narrower. Stretched 4:3 shows less horizontally but makes models wider. 16:10 is a popular middle ground. Switch the aspect ratio above to see how much horizontal view you gain or lose.</p>
<h2>Does FOV change my sensitivity?</h2>
<p>Your hipfire <span data-u="per">in/360</span> stays the same at any FOV, because it measures a full turn. But a wider FOV makes on-screen movement feel slower, since more of the world fits on screen. If you change FOV, give it a few sessions before deciding to adjust your sens in the <a href="/">calculator</a>.</p>
''',
COMMON_JS + r"""
const rad=d=>d*Math.PI/180,deg=r=>r*180/Math.PI;
const v2h=(v,a)=>deg(2*Math.atan(Math.tan(rad(v)/2)*a));
const h2v=(h,a)=>deg(2*Math.atan(Math.tan(rad(h)/2)/a));
const ar=id=>{const[a,b]=$(id).value.split('/').map(Number);return a/b};
function fan(h){
  if(!Number.isFinite(h)){$('fan').innerHTML='';return}
  const cx=200,cy=200,r=180,a=Math.min(h,179)/2;
  const p=s=>[cx+r*Math.sin(rad(s)),cy-r*Math.cos(rad(s))];
  const [x1,y1]=p(-a),[x2,y2]=p(a),large=h>180?1:0;
  $('fan').innerHTML=`<path d="M${cx} ${cy} L${x1.toFixed(1)} ${y1.toFixed(1)} A${r} ${r} 0 ${large} 1 ${x2.toFixed(1)} ${y2.toFixed(1)} Z" fill="rgba(232,53,42,.22)" stroke="#e8352a" stroke-width="2"/>
  <circle cx="${cx}" cy="${cy}" r="7" fill="currentColor"/><text x="${cx}" y="${cy-r/2}" text-anchor="middle" font-size="22" font-weight="700" fill="currentColor">${h.toFixed(1)}°</text>`;
}
function go(){
  const v=Math.min(90,Math.max(60,num('vfov'))),h=v2h(v,ar('ar'));
  $('o-h').innerHTML=fmt(h)+'<small>°</small>';$('o-v').innerHTML=fmt(v,0)+'<small>°</small>';fan(h);
  const hv=num('hfov'),ev=h2v(hv,ar('ar2')),set=Math.round(ev);
  $('o-exact').innerHTML=fmt(ev)+'<small>°</small>';
  $('o-set').textContent=Number.isFinite(ev)?Math.min(90,Math.max(60,set)):'–';
  $('o-note').textContent=!Number.isFinite(ev)?'Enter a horizontal FOV above to see the closest Siege setting.':ev>90.5?`That's wider than Siege allows. 90 is the max, which gives ${fmt(v2h(90,ar('ar2')))}° horizontal on your screen.`:ev<59.5?"That's narrower than Siege allows. 60 is the minimum.":`At ${Math.min(90,Math.max(60,set))} you'll get ${fmt(v2h(Math.min(90,Math.max(60,set)),ar('ar2')))}° horizontal.`;
}
document.querySelectorAll('input,select').forEach(i=>i.addEventListener('input',go));
// monitor picker: what the resolution means, and which Siege resolutions fit it
const RATIOS=[['16:9','16/9'],['16:10','16/10'],['3:2','3/2'],['4:3','4/3'],['5:4','5/4']];
const even=n=>Math.round(n);
function monitor(){
  const v=$('mon').value;$('monout').hidden=!v;if(!v)return;
  const [res,name,alias]=v.split('|'),[W,H]=res.split('x').map(Number),native=W/H;
  const gcd=(a,b)=>b?gcd(b,a%b):a,g=gcd(W,H);let nat=`${W/g}:${H/g}`;if(nat==='64:27'||nat==='43:18')nat='21:9';if(nat==='8:5')nat='16:10';
  $('mon-res').textContent=`${W}×${H} · ${nat}`;
  $('mon-name').textContent=`(${name}. ${alias})`;
  const rows=[];
  if(native>1.9)rows.push({lab:`${nat} native`,a:nat==='32:9'?'32/9':'21/9',full:`${W}×${H}`,lite:H>1080?`${even(1080*native)}×1080`:'–',look:'Native, widest view'});
  RATIOS.forEach(([lab,a])=>{const [x,y]=a.split('/').map(Number),r=x/y;if(r>native+0.01)return;
    const isNat=Math.abs(r-native)<0.01;
    rows.push({lab:lab+(isNat?' native':''),a,full:`${even(H*r)}×${H}`,lite:H>1080?`${even(1080*r)}×1080`:'–',look:isNat?'Native, nothing stretched':native/r>1.25?'Stretched, models look wider':'Slightly stretched'})});
  $('mon-rows').innerHTML=rows.map(r=>`<tr><td><button class="btn" type="button" data-a="${r.a}" style="min-height:36px;padding:0 12px">${r.lab}</button><div class="mute" style="font-size:14px;margin-top:4px">${r.look}</div></td><td class="n">${r.full}</td><td class="n">${r.lite}</td></tr>`).join('');
  $('mon-rows').querySelectorAll('button').forEach(b=>b.onclick=()=>{$('ar').value=b.dataset.a;$('ar2').value=[...$('ar2').options].some(o=>o.value===b.dataset.a)?b.dataset.a:$('ar2').value;go()});
  const best=RATIOS.find(([,a])=>{const [x,y]=a.split('/').map(Number);return Math.abs(x/y-native)<0.01});
  $('ar').value=best?best[1]:nat==='32:9'?'32/9':'21/9';go();
}
$('mon').addEventListener('change',monitor);
document.querySelectorAll('#presets button').forEach(b=>b.onclick=()=>{$('hfov').value=b.dataset.h;$('ar2').value=b.dataset.a;go()});
go();
""")

# ---------------- SHARE ----------------
page('share.html', 'Siege settings share code',
'Turn your Rainbow Six Siege sensitivity, ADS, FOV and aspect ratio into one short code or link you can share with teammates, or load someone else\'s.',
'''<h1>Siege settings share code</h1>
<p>Siege doesn't have built-in share codes, so here's one. Turn your whole aim setup into a single code or link, drop it in Discord, and your teammates can load it into the calculator in one tap.</p>

<div class="tool" id="maker">
  <h2 style="margin-top:0">Make your code</h2>
  <div class="g3">
    <div><label for="dpi">DPI</label><input type="number" id="dpi" value="800" min="50" step="50"></div>
    <div><label for="h">Horizontal sens</label><input type="number" id="h" value="10" min="1"></div>
    <div><label for="v">Vertical sens</label><input type="number" id="v" value="10" min="1"></div>
    <div><label for="m">Multiplier</label><input type="number" id="m" value="0.02" min="0.0001" step="0.001"></div>
    <div><label for="fov">FOV</label><input type="number" id="fov" value="90" min="60" max="90"></div>
    <div><label for="ar">Aspect ratio</label><select id="ar"><option>16:9</option><option>16:10</option><option>3:2</option><option>4:3</option><option>5:4</option><option>21:9</option><option>32:9</option></select></div>
  </div>
  <label for="mode">ADS mode</label>
  <select id="mode" style="max-width:280px"><option value="S">Standard (one value)</option><option value="A">Advanced (per zoom)</option></select>
  <div class="g3" id="adsStd"><div><label for="ads">Standard ADS</label><input type="number" id="ads" value="50" min="1" max="200"></div></div>
  <div class="g3" id="adsAdv" hidden>
    <div><label for="a1">1.0x</label><input type="number" id="a1" value="50" min="1" max="200"></div>
    <div><label for="a25">2.5x</label><input type="number" id="a25" value="50" min="1" max="200"></div>
    <div><label for="a35">3.5x</label><input type="number" id="a35" value="50" min="1" max="200"></div>
    <div><label for="a8">8.0x</label><input type="number" id="a8" value="50" min="1" max="200"></div>
  </div>
  <label for="name">Name or tag <span class="hint">· optional</span></label><input type="text" id="name" maxlength="24" placeholder="e.g. your IGN">
  <div class="box" style="margin-top:18px">
    <div class="lab">Your code</div>
    <p style="margin:4px 0 0"><code id="code">–</code></p>
    <div class="actions"><button class="btn p" id="copyCode">Copy code</button><button class="btn" id="copyLink">Copy link</button><button class="btn" id="copyText">Copy for Discord</button><span class="lab" id="msg" aria-live="polite"></span></div>
  </div>
</div>

<div class="tool">
  <h2 style="margin-top:0">Load a code</h2>
  <label for="paste">Paste a code</label><input type="text" id="paste" placeholder="SSL1-…">
  <div id="view" style="margin-top:14px"></div>
</div>

<h2>How share codes work</h2>
<p>The code stores your DPI, sensitivity, multiplier, FOV, aspect ratio and ADS values in one short line. Nothing is uploaded or saved on a server, so the code itself is the whole setup. Anyone who opens your link sees your settings and can load them into the <a href="/">calculator</a> to compare <span data-u="per">in/360</span> with their own.</p>
<h2>Does Siege have crosshair codes?</h2>
<p>Not like Valorant or CS2. Siege only lets you change the crosshair color and opacity in the settings, so there's nothing to export. A settings code is the closest thing, and it covers the part that matters most for aim: your sens.</p>
<h2>Good ways to use it</h2>
<p>Pin your team's codes in your Discord so new players can see what everyone runs. Post yours when someone asks "what's your sens?" instead of typing out eight numbers. Or save your own code somewhere safe so you can get your setup back after a reinstall.</p>
''',
COMMON_JS + r"""
const F=['dpi','h','v','m','fov'];
const enc=s=>s.replace(/[^A-Za-z0-9_]/g,'');
// limits for a valid code; anything outside them (or blank) means no code yet
const LIM={dpi:[50,32000],h:[1,100],v:[1,100],m:[0.0001,1],fov:[60,90]},ok=(x,[a,b])=>Number.isFinite(x)&&x>=a&&x<=b;
function bad(){
  const mode=$('mode').value,ids=[...F,...(mode==='S'?['ads']:['a1','a25','a35','a8'])];
  return ids.filter(k=>!ok(num(k),LIM[k]||[1,200]));
}
function build(){
  if(bad().length)return null;
  const mode=$('mode').value;
  const ads=mode==='S'?[num('ads')]:['a1','a25','a35','a8'].map(num);
  const ar=$('ar').value.replace(':','x');
  const parts=['SSL1',...F.map(k=>String(+$(k).value)),ar,mode+ads.map(x=>Math.round(x)).join('_')];
  const nm=enc($('name').value);if(nm)parts.push(nm);
  return parts.join('-');
}
function parse(c){
  const p=String(c).trim().split('-');if(p[0]!=='SSL1'||p.length<8)return null;
  const [dpi,h,v,m,fov]=p.slice(1,6).map(Number);const ar=p[6].replace('x',':');
  const mode=p[7][0],ads=p[7].slice(1).split('_').map(Number);
  if(!ok(dpi,LIM.dpi)||!ok(h,LIM.h)||!ok(v,LIM.v)||!ok(m,LIM.m)||!ok(fov,LIM.fov)||!/^[SA]$/.test(mode)||!ads.length||ads.length>4||!ads.every(x=>ok(x,[1,200])))return null;
  if(![...$('ar').options].some(o=>o.value===ar))return null;
  return{dpi,h,v,m,fov,ar,mode,ads,name:p[8]||''};
}
function show(){
  const c=build(),b=bad();
  document.querySelectorAll('#maker input').forEach(i=>i.style.borderColor=b.includes(i.id)?'var(--red)':'');
  $('code').textContent=c||'Fix the boxes outlined in red to get your code (DPI 50 to 32000, sens 1 to 100, FOV 60 to 90, ADS 1 to 200).';
  ['copyCode','copyLink','copyText'].forEach(id=>$(id).disabled=!c);
  $('adsStd').hidden=$('mode').value!=='S';$('adsAdv').hidden=$('mode').value!=='A';
}
function view(c){
  const s=parse(c),el=$('view');
  if(!c){el.textContent='';return}
  if(!s){el.innerHTML='<p class="mute">That code doesn\'t look right. Codes start with SSL1-.</p>';return}
  const scopes=s.mode==='S'?[['Standard ADS',s.ads[0]]]:['1.0x','2.5x','3.5x','8.0x'].slice(0,s.ads.length).map((z,i)=>['ADS '+z,s.ads[i]]);
  const rows=[['DPI',s.dpi],['Sens H/V',s.h+'/'+s.v],['Multiplier',s.m],['eDPI',Math.round(s.dpi*s.h*s.m/0.02).toLocaleString()],[U.per,fmt(U.v(cm360(s.h,s.dpi,s.m)))+' '+U.unit],['FOV',s.fov],['Aspect ratio',s.ar],...scopes];
  el.innerHTML=(s.name?`<h3 style="margin:0 0 6px"></h3>`:'')+'<table><tbody>'+rows.map(r=>`<tr><td></td><td class="n"></td></tr>`).join('')+'</tbody></table><div class="actions"><a class="btn p" style="display:inline-flex;align-items:center;text-decoration:none" id="loadLink">Load into calculator</a></div>';
  if(s.name)el.querySelector('h3').textContent=s.name+"'s settings";
  el.querySelectorAll('tbody tr').forEach((tr,i)=>{tr.cells[0].textContent=rows[i][0];tr.cells[1].textContent=rows[i][1]});
  $('loadLink').href='/?c='+encodeURIComponent(c.trim());
}
const msg=t=>{$('msg').textContent=t;setTimeout(()=>$('msg').textContent='',2500)};
const copy=async t=>{try{await navigator.clipboard.writeText(t);msg('Copied')}catch(e){msg('Copy failed, select and copy it manually')}};
$('copyCode').onclick=()=>{const c=build();if(c)copy(c)};
$('copyLink').onclick=()=>{const c=build();if(c)copy(location.origin+'/share.html?c='+encodeURIComponent(c))};
$('copyText').onclick=()=>{const c=build();if(!c)return;const s=parse(c);const ads=s.mode==='S'?'ADS '+s.ads[0]:'ADS '+['1.0x','2.5x','3.5x','8.0x'].slice(0,s.ads.length).map((z,i)=>z+' '+s.ads[i]).join(' / ');
  copy(`${s.name?s.name+"'s ":''}Siege settings: ${s.dpi} DPI | ${s.h}/${s.v} sens | ${ads} | FOV ${s.fov} | ${s.ar} | ${fmt(cm360(s.h,s.dpi,s.m))} cm/360 (${fmt(cm360(s.h,s.dpi,s.m)/2.54)} in/360)\nLoad it: ${location.origin}/share.html?c=${encodeURIComponent(build())}`)};
document.querySelectorAll('#maker input,#maker select').forEach(i=>i.addEventListener('input',show));
$('paste').addEventListener('input',e=>view(e.target.value));addEventListener('unitchange',()=>view($('paste').value));
const q=new URLSearchParams(location.search).get('c');if(q){$('paste').value=q;view(q)}
// start from the calculator's settings, so your own code is ready right away
{const s=saved();if(s){const put=(id,v)=>{if(v>0)$(id).value=v};put('dpi',s.dpi);put('h',s.hori);put('v',s.vert);put('m',s.unit);put('fov',s.fov);if([...$('ar').options].some(o=>o.value===s.ar))$('ar').value=s.ar;
  put('ads',s.base);const sc=s.sc&&typeof s.sc==='object'?s.sc:{};[['a1','1.0x'],['a25','2.5x'],['a35','3.5x'],['a8','8.0x']].forEach(([id,z])=>put(id,sc[z]??s.base));if(Object.keys(sc).length)$('mode').value='A'}}
show();
""")
print('ok')
