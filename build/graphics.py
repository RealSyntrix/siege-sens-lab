from common import *

# Builds site/graphics.html: graphics settings by graphics card, with visibility settings held at a floor.
def page(fname, title, desc, body, script):
    h = HEAD.format(title=title, desc=desc).replace('<main>', '<main class="wide">')
    h = h.replace('</style>', '''.tag{display:inline-block;font-size:12px;font-weight:600;padding:1px 8px;border-radius:99px;margin-left:6px;vertical-align:2px;white-space:nowrap}
.tag.vis{background:var(--red);color:#fff}.tag.cl{background:light-dark(#dbe8f3,#22384b);color:var(--ink)}.tag.fps{background:light-dark(#e6e9ec,#1d2c38);color:var(--mute)}
td.val{font-weight:700;white-space:nowrap}td .why{display:block;font-size:14px;color:var(--mute);margin-top:2px}
tr.vis td.val{color:var(--red)}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}.presets button{font:600 15px Barlow,sans-serif;min-height:40px;padding:0 14px;border-radius:99px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.presets button.on{border-color:var(--red);color:var(--red)}
.note{border-left:3px solid var(--red);padding:2px 0 2px 12px;color:var(--mute);font-size:15px}
</style>''', 1)
    out = h + body + FOOT.replace('</body>', '<script>\n{\n' + script + '\n}\n</script>\n</body>')
    open(os.path.join(D, fname), 'w').write(canon(out, fname))

page('graphics.html', 'Best Siege graphics settings for your graphics card',
'Rainbow Six Siege graphics settings for your graphics card, resolution and refresh rate, with shadows and the other settings that help you spot enemies kept where they need to be.',
'''<h1>Siege graphics settings for your PC</h1>
<p>Pick your graphics card, resolution and monitor refresh rate. You'll get every setting to use, and why. Settings that help you <b>see enemies</b>, like shadows and LOD, stay at a minimum even on weaker cards. The FPS savings come from settings that only make the game look prettier.</p>

<div class="tool">
  <label for="gpu">Graphics card</label>
  <select id="gpu"></select>
  <div class="g2">
    <div><p class="flabel">Resolution</p><div class="presets" id="res" role="group" aria-label="Resolution"><button data-v="0">1080p</button><button data-v="1">1440p</button><button data-v="2">4K</button></div></div>
    <div><p class="flabel">Monitor refresh rate</p><div class="presets" id="hz" role="group" aria-label="Monitor refresh rate"><button data-v="60">60 Hz</button><button data-v="144">144 Hz</button><button data-v="165">165 Hz</button><button data-v="240">240 Hz</button><button data-v="360">360 Hz+</button></div></div>
  </div>
  <p class="note" id="summary" style="margin-top:16px"></p>
  <p style="font-size:14px"><span class="tag vis">Visibility</span> helps you spot enemies, so don't lower it to gain FPS. <span class="tag cl">Clarity</span> removes blur and clutter. <span class="tag fps">FPS</span> mostly costs performance and looks.</p>
  <h2 style="margin-top:20px">Graphics</h2>
  <div class="scroll" tabindex="0" role="region" aria-label="Graphics settings"><table><tbody id="gfx"></tbody></table></div>
  <h2>Display</h2>
  <div class="scroll" tabindex="0" role="region" aria-label="Display settings"><table><tbody id="disp"></tbody></table></div>
  <div class="actions"><button class="btn p" id="copy">Copy these settings</button><span class="hint" id="copied" aria-live="polite"></span></div>
</div>
<p class="mute" style="font-size:14px">Siege's menus change between seasons. If an option is named a little differently in your game, use the closest match.</p>

<h2>Why shadows should never be on Low</h2>
<p>Shadows are information. An enemy walking past a doorway, holding an angle near a light or coming down stairs often throws a shadow before you can see them. Lower shadow settings cut back how much shadow detail gets drawn, so you can miss those cues completely. Keep Shadow Quality on <b>Medium at the very least</b>, and on <b>High</b> if your card can handle it. It's worth losing a few frames to see a player before they see you.</p>

<h2>Other settings that help you see enemies</h2>
<p><b>LOD Quality: High or Ultra.</b> LOD controls how much detail objects and models keep at a distance. Lower it and things further away get simplified, which makes players blend into the map more easily. It's light on performance for what it gives you.</p>
<p><b>Texture Filtering: Anisotropic.</b> This keeps floors and walls sharp when you look at them at an angle, which is most of the time in Siege. It costs almost nothing on modern cards.</p>
<p><b>Field of view.</b> A wider FOV shows more of the edges of your screen, which helps you catch rotations and flanks. Most competitive players run 85 to 90. See the <a href="/fov.html">FOV converter</a> for what that looks like on your screen.</p>

<h2>Settings to turn down or off for a clearer picture</h2>
<p><b>Ambient Occlusion: Off.</b> It darkens corners and edges, which is exactly where players like to hold.</p>
<p><b>Lens Effects and Zoom-In Depth of Field: Off.</b> Lens effects add glare and flares. Depth of field blurs the edges of the screen when you aim down sights.</p>
<p><b>VFX and Reflections: Low.</b> Fewer particles and shiny surfaces means less clutter competing with player models, plus more FPS.</p>

<h2>Still not getting enough FPS?</h2>
<p>Lower things in this order: Texture Quality, then Shading Quality, then turn on DLSS or FSR at Quality. Keep Shadows at Medium or higher and LOD at High the whole time. Avoid FSR 1.0, which looks noticeably blurrier than the newer upscalers.</p>
<p>Siege also leans hard on your CPU at high frame rates. If lowering graphics settings barely changes your FPS, your CPU is likely the limit, not your graphics card, and the visibility settings above cost you almost nothing.</p>

<h2>Stretched or native?</h2>
<p>Lots of Siege players run 4:3 or 16:10 stretched because it makes models wider on screen. It doesn't change your graphics settings or your <span data-u="per">in/360</span>, but it does change how fast your aim looks left and right. Check your setup under <b>Display</b> in the <a href="/">calculator</a>.</p>
''',
r"""
const $=id=>document.getElementById(id);
// tiers: 0 entry (4 GB), 1 budget, 2 mid, 3 high, 4 top
const GPUS=[
 ['Entry level (about 4 GB VRAM)',0,['GTX 1050 Ti','GTX 1650 / 1650 Super','GTX 970 / 980','RX 570 / 580 (4 GB)','RX 6400 / 6500 XT','Laptop or integrated graphics']],
 ['Budget',1,['GTX 1060 6 GB','GTX 1660 / Super / Ti','RTX 2060','RTX 3050','RX 580 / 590 (8 GB)','RX 5500 XT / 5600 XT / 5700','Arc A580 / A750']],
 ['Mid range',2,['GTX 1070 / 1080 / 1080 Ti','RTX 2070 / 2080','RTX 3060 / 3060 Ti','RTX 4060 / 4060 Ti','RTX 5060 / 5060 Ti','RX 6600 / 6650 XT / 7600','Arc A770 / B570 / B580']],
 ['High end',3,['RTX 2080 Ti','RTX 3070 / 3070 Ti / 3080','RTX 4070 / 4070 Super / 4070 Ti','RTX 5070','RX 6700 XT / 6800','RX 7700 XT / 7800 XT','RX 9060 XT']],
 ['Top end',4,['RTX 3080 Ti / 3090','RTX 4080 / 4090','RTX 5070 Ti / 5080 / 5090','RX 6800 XT / 6900 XT','RX 7900 XT / XTX','RX 9070 / 9070 XT']]];
const sel=$('gpu');
GPUS.forEach(([g,t,list])=>{const og=document.createElement('optgroup');og.label=g;list.forEach(n=>{const o=document.createElement('option');o.value=t+'|'+n;o.textContent=n;og.appendChild(o)});sel.appendChild(og)});
let st={gpu:'2|RTX 3060 / 3060 Ti',res:0,hz:144};
try{Object.assign(st,JSON.parse(localStorage.getItem('sslGfx')||'{}'))}catch(e){}
if([...sel.options].some(o=>o.value===st.gpu))sel.value=st.gpu;else{st.gpu='2|RTX 3060 / 3060 Ti';sel.value=st.gpu}if(![0,1,2].includes(st.res))st.res=0;if(![60,144,165,240,360].includes(st.hz))st.hz=144;
const pick=(id,key)=>document.querySelectorAll('#'+id+' button').forEach(b=>b.onclick=()=>{st[key]=+b.dataset.v;go()});
pick('res','res');pick('hz','hz');sel.onchange=()=>{st.gpu=sel.value;go()};
const row=(name,val,tag,why)=>`<tr class="${tag}"><td>${name}<span class="tag ${tag==='vis'?'vis':tag==='cl'?'cl':'fps'}">${tag==='vis'?'Visibility':tag==='cl'?'Clarity':'FPS'}</span><span class="why">${why}</span></td><td class="n val">${val}</td></tr>`;
let rows=[];
function go(){
  document.querySelectorAll('#res button').forEach(b=>{const o=+b.dataset.v===st.res;b.classList.toggle('on',o);b.setAttribute('aria-pressed',o)});
  document.querySelectorAll('#hz button').forEach(b=>{const o=+b.dataset.v===st.hz;b.classList.toggle('on',o);b.setAttribute('aria-pressed',o)});
  const tier=+st.gpu.split('|')[0],card=st.gpu.split('|')[1];
  // looks settings scale with how much the card has to spare; visibility settings only drop on 4 GB entry cards
  const raw=tier-st.res-(st.hz>=360?1:0),e=Math.max(0,Math.min(4,raw));
  const short=st.res-tier,up=short>=2?'Balanced':short>=1?'Quality':'';
  const nv=/RTX|GTX/.test(card),rtx=/RTX/.test(card),intel=/Arc/.test(card);
  const upName=rtx?'DLSS':intel?'XeSS':'FSR (2.0 or newer)';
  const pickv=a=>a[e];
  const g=[
    ['Texture Quality',pickv(['Low','Medium','Medium','High','High']),'fps','Mostly looks. Drop it first if you need FPS.'],
    ['Texture VRAM Limit',tier===0?'Low':'Normal','fps',tier===0?'Keeps a 4 GB card from running out of VRAM, which causes stutters.':'Normal is fine with 6 GB or more.'],
    ['Texture Filtering',tier===0?'Anisotropic 4x':tier===1?'Anisotropic 8x':'Anisotropic 16x','vis','Keeps floors and walls sharp at an angle. Very cheap.'],
    ['LOD Quality',tier>=3?'Ultra':'High','vis','Keeps models and objects detailed at a distance so players don\'t blend in. Never below High.'],
    ['Shading Quality',pickv(['Low','Low','Low','Medium','Medium']),'fps','Lighting detail on surfaces. Looks nicer, doesn\'t help you spot anyone.'],
    ['Shadow Quality',tier===0?'Medium':'High','vis','Enemy shadows give away pushes and angles before you see the player. Never below Medium.'],
    ['Reflection Quality','Low','cl','Shiny surfaces add clutter and cost FPS.'],
    ['VFX Quality','Low','cl','Fewer particles competing with player models.'],
    ['Ambient Occlusion','Off','cl','Darkens corners and edges, right where players hold.'],
    ['Lens Effects','Off','cl','Removes glare and flares.'],
    ['Zoom-In Depth of Field','Off','cl','Stops the screen edges blurring when you aim down sights.'],
    ['Upscaling',up?`${upName} · ${up}`:'Off','fps',up?`Your card needs help at this resolution and refresh rate. ${up} keeps it sharp enough. Avoid FSR 1.0.`:'Not needed. Native resolution is the sharpest.'],
    ['Anti-Aliasing',up?'Set by the upscaler':'T-AA, or Off for the sharpest image','cl',up?'Greyed out while upscaling is on.':'Off is sharpest but jaggier. T-AA smooths edges with a little blur.'],
    ['Render Scaling',up?'Set by the upscaler':'100','cl',up?'The upscaler handles this.':'Full resolution. Lower values blur the whole picture.'],
    ['Adaptive Render Scaling Target FPS','0 (off)','cl','Stops your resolution dropping in the middle of a fight.'],
    ['T-AA Sharpness','About 50','cl','Only matters with T-AA or upscaling on. Raise it if things look soft.']];
  const d=[
    ['Display Mode','Full Screen','fps','Lowest input lag.'],
    ['Refresh Rate',st.hz>=360?'Your monitor\'s max':st.hz+' Hz','fps','Match your monitor.'],
    ['VSync','Off','fps','Adds input lag.'],
    [nv?'NVIDIA Reflex':'Low latency mode',nv?'On + Boost':'On (AMD Anti-Lag if available)','fps','Cuts input lag.'],
    ['FPS Limit','Off, or a few under your refresh rate with G-Sync/FreeSync','fps','Uncapped feels most responsive. A small cap keeps adaptive sync working.'],
    ['Field of View','85 to 90','vis','More of the screen edges, so you catch flanks and rotations.'],
    ['Aspect Ratio','Your choice','vis','Stretched 4:3 or 16:10 makes models wider. Check it under Display in the calculator.']];
  $('gfx').innerHTML=g.map(r=>row(...r)).join('');
  $('disp').innerHTML=d.map(r=>row(...r)).join('');
  rows=[...g,...d];
  const resN=['1080p','1440p','4K'][st.res];
  $('summary').textContent=`${card} at ${resN}, ${st.hz>=360?'360 Hz or more':st.hz+' Hz'}. `+(up?`That's a lot to ask of this card, so upscaling is on. Visibility settings still stay at their minimum, and the FPS comes from everything else.`:raw>=2?`Plenty of headroom. Visibility settings are covered and the rest stays low for a clean picture and high FPS.`:`Visibility settings are where they need to be, and the FPS comes from the settings that only affect looks.`);
  try{localStorage.setItem('sslGfx',JSON.stringify(st))}catch(e){}
}
$('copy').onclick=async()=>{const t='Siege graphics settings ('+st.gpu.split('|')[1]+', '+['1080p','1440p','4K'][st.res]+', '+st.hz+' Hz): '+rows.map(r=>r[0]+' '+r[1]).join(' | ');
  try{await navigator.clipboard.writeText(t);$('copied').textContent='Copied';setTimeout(()=>{$('copied').textContent=''},2500)}catch(e){$('copied').textContent=t}};
go();
""")
