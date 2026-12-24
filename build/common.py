import os
def canon(html,path):
    # fills in the page's own address (canonical link and og:url)
    return html.replace('https://siegesenslab.com/CANON','https://siegesenslab.com/'+path)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
HEAD='''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Siege Sens Lab</title>
<link rel="canonical" href="https://siegesenslab.com/CANON">
<meta property="og:url" content="https://siegesenslab.com/CANON">
<meta name="description" content="{desc}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon-96.png" type="image/png" sizes="96x96">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#0B1117">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Siege Sens Lab">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://siegesenslab.com/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://siegesenslab.com/og.png">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700&family=Barlow:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f3f5f7,#0d1720);--panel:light-dark(#fff,#15232f);--line:light-dark(#d4dbe1,#26394a);--ink:light-dark(#0d1720,#eef3f7);--mute:light-dark(#53636f,#9fb1bf);--red:#e8352a}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Barlow,system-ui,sans-serif}}
nav.site{{display:flex;gap:10px 18px;flex-wrap:wrap;align-items:center;padding:14px max(5vw,16px);border-bottom:1px solid var(--line)}}
nav.site a{{color:var(--ink);text-decoration:none;font-weight:600;white-space:nowrap}}nav.site .brand{{font:700 24px "Barlow Condensed",sans-serif;margin-right:auto}}
nav.site .links{{display:flex;gap:18px;overflow-x:auto;scrollbar-width:none}}nav.site .links::-webkit-scrollbar{{display:none}}
nav.site a:hover{{color:var(--red)}}
@media(max-width:640px){{nav.site{{padding:12px 16px}}nav.site .links{{width:100%;gap:16px;padding-bottom:2px}}nav.site .links a{{font-size:15px}}}}
main{{max-width:760px;margin:0 auto;padding:clamp(24px,4vw,56px) max(5vw,16px)}}
h1,h2{{font-family:"Barlow Condensed",sans-serif;line-height:1.1}}h1{{font-size:clamp(32px,5vw,46px);margin:0 0 12px}}h2{{font-size:26px;margin:32px 0 8px}}
a{{color:var(--red)}}.mute{{color:var(--mute)}}
.box{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:16px 0}}
label{{display:block;font-weight:600;margin:14px 0 4px}}.hint{{font-weight:400;color:var(--mute);font-size:14px}}
input,select{{font:16px Barlow,sans-serif;width:100%;min-height:44px;padding:0 10px;border-radius:6px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}}
input[type=number]{{text-align:right}}
input:focus-visible,select:focus-visible,button:focus-visible{{outline:3px solid var(--red);outline-offset:2px}}
.g2{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.g3{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}
@media(max-width:560px){{.g2,.g3{{grid-template-columns:minmax(0,1fr)}}}}
.btn{{font:600 16px Barlow,sans-serif;min-height:44px;padding:0 18px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}}.btn.p{{background:var(--red);border-color:var(--red);color:#fff}}
.reads{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}}.lab{{font-size:14px;color:var(--mute)}}
.big{{font:700 clamp(32px,6vw,48px)/1.05 "Barlow Condensed",sans-serif;white-space:nowrap}}.big.r{{color:var(--red)}}.big small{{font-size:18px;color:var(--mute);margin-left:4px}}
.tool{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:20px;margin:18px 0 8px}}
table{{width:100%;border-collapse:collapse;font-size:15px}}td,th{{padding:8px 6px;border-bottom:1px solid var(--line);text-align:left}}td.n,th.n{{text-align:right;white-space:nowrap}}
.scroll{{overflow-x:auto}}.actions{{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}}
code{{overflow-wrap:anywhere;font-size:15px;background:var(--bg);padding:2px 6px;border-radius:4px}}
main.wide{{max-width:1000px}}
footer{{border-top:1px solid var(--line);padding:20px max(5vw,16px);font-size:14px;color:var(--mute);display:flex;gap:16px;flex-wrap:wrap}}footer a{{color:var(--mute)}}
</style>
<script>/* length units: inches by default, cm if chosen; stored values stay in cm */window.U=(()=>{{let u='in';try{{const s=localStorage.getItem('sslUnit');if(s==='cm'||s==='in')u=s}}catch(e){{}}return{{get unit(){{return u}},set(v){{if(v!==u&&(v==='in'||v==='cm')){{u=v;try{{localStorage.setItem('sslUnit',v)}}catch(e){{}}dispatchEvent(new Event('unitchange'))}}}},v:cm=>u==='in'?cm/2.54:cm,toCm:x=>u==='in'?x*2.54:x,f(cm,d=1){{const x=u==='in'?cm/2.54:cm;return Number.isFinite(x)?x.toFixed(d):'–'}},get per(){{return u+'/360'}}}}}})();</script>
<link rel="stylesheet" href="/theme.css">
<script src="/site.js" defer></script>
</head>
<body>
<nav class="site" aria-label="Main"><a class="brand" href="/"><svg width="30" height="30" viewBox="0 0 34 34" aria-hidden="true"><path d="M17 2 30 9.5v15L17 32 4 24.5v-15Z" fill="none" stroke="#E8352A" stroke-width="2.4"/><circle cx="17" cy="17" r="5" fill="none" stroke="#E8EEF2" stroke-width="2.2"/><path d="M17 7v5M17 22v5M7 17h5M22 17h5" stroke="#E8EEF2" stroke-width="2.2"/></svg><span>Siege Sens Lab</span></a><div class="links" id="navlinks"><a href="/">Calculator</a><a href="/#finder">Aim test</a><a href="/convert.html">Convert</a><a href="/pros.html">Pro settings</a><a href="/graphics.html">Graphics</a><a href="/edpi.html">eDPI</a><a href="/fov.html">FOV</a><a href="/share.html">Share code</a><a href="/guide.html">Guide</a><div class="unit" role="group" aria-label="Length units"><button type="button" data-unit="in">in</button><button type="button" data-unit="cm">cm</button></div></div><a class="cta" href="/#finder">Start aim test</a><button class="menu" type="button" aria-expanded="false" aria-controls="navlinks" aria-label="Menu"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button></nav>
<main>
'''
FOOT='''</main>
<footer><span>© 2026 Siege Sens Lab</span><span class="by">Made by <a href="https://x.com/realsyntrix" rel="noopener">Syn</a></span><a class="tipl" href="https://ko-fi.com/realsyntrix" target="_blank" rel="noopener"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" style="vertical-align:-2px;margin-right:5px"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>Support the site</a><a href="/about.html">About</a><a href="/guide.html">Sens guide</a><a href="/edpi.html">eDPI calculator</a><a href="/fov.html">FOV converter</a><a href="/convert.html">Sens converter</a><a href="/graphics.html">Graphics settings</a><a href="/pros.html">Pro settings</a><a href="/share.html">Share code</a><a href="/contact.html">Contact</a><a href="/privacy.html">Privacy policy</a><span>Not affiliated with Ubisoft. Rainbow Six Siege is a trademark of Ubisoft Entertainment.</span></footer>
</body>
</html>
'''
