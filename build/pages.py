from common import *
pages={
'about.html':('About','What Siege Sens Lab is and who made it.','''<h1>About Siege Sens Lab</h1>
<p>Siege Sens Lab is a free tool for Rainbow Six Siege players who want to dial in their sensitivity without guessing. It turns your DPI and in-game settings into real numbers you can compare, like eDPI and how far your mouse travels to turn 360°, and it walks you through finding a sens that fits your aim.</p>
<h2>What you can do here</h2>
<p><b>Calculator.</b> See your hipfire <span data-u="per">in/360</span>, eDPI and vertical ratio, and set your ADS values for every zoom level currently in the game: 1.0x, 2.5x, 3.5x and 8.0x.</p>
<p><b>Sens finder and aim test.</b> Flick to targets right in your browser at your exact settings. The test measures whether you go past them or stop short, and narrows your sens down step by step. It tunes hipfire first, then ADS on top of it. No mouse handy? Play a few minutes of T-Hunt and answer by feel instead.</p>
<p><b>Daily challenge and drills.</b> 20 targets a day, the same for everyone, with a leaderboard, plus tracking and peek drills.</p>
<p><b>More tools.</b> A <a href="/convert.html">sens converter</a> from other games, <a href="/pros.html">pro settings</a>, <a href="/graphics.html">graphics settings</a> by graphics card, an <a href="/edpi.html">eDPI</a> and <a href="/fov.html">FOV</a> calculator, and <a href="/share.html">share codes</a> for your team.</p>
<p><b>Guide.</b> A plain-English explanation of how Siege sensitivity works, in the <a href="/guide.html">sens guide</a>.</p>
<h2>Who made it</h2>
<p>Siege Sens Lab is made by Syntrix, a longtime competitive Siege player and the founder of Tempest Esports, a Rainbow Six Siege organization competing in NA. It was built to answer the sens questions that come up constantly in scrims, ranked and Discord.</p>
<h2>Free to use</h2>
<p>The site is free. It may show ads to help cover hosting and keep it running. Your settings are saved only in your own browser.</p>
<p class="mute">Siege Sens Lab is a fan-made tool and is not affiliated with or endorsed by Ubisoft.</p>
'''),
'contact.html':('Contact','How to get in touch about Siege Sens Lab.','''<h1>Contact</h1>
<p>Found a bug, have a feature idea, or noticed a setting changed after a Siege update? Reach out and it'll get looked at.</p>
<div class="box"><p><b>X (Twitter):</b> <a href="https://x.com/realsyntrix">@realsyntrix</a></p>
<p style="margin:0"><b>Discord:</b> Syntrix</p></div>
<p>When reporting a problem, it helps to include your device, your browser, and what you entered in the calculator.</p>
'''),
'privacy.html':('Privacy policy','Privacy policy for Siege Sens Lab, including cookies and advertising.','''<h1>Privacy policy</h1>
<p class="mute">Effective December 24, 2026</p>
<p>This policy explains what information Siege Sens Lab (siegesenslab.com) collects and how it's used.</p>
<h2>Information you enter</h2>
<p>The settings you type into the calculator and sens finder (such as DPI and sensitivity values) are stored only in your own browser using local storage, so they're remembered next time you visit. They are not sent to us, and you can clear them anytime by clearing your browser's site data.</p>
<h2>Players helped counter</h2>
<p>When you finish the sens finder, the site adds one to a public "players helped" count. Nothing you entered is sent. To stop one person from inflating the count, the server keeps a scrambled code made from your IP address and a random secret that changes every day. When a new day starts, the old codes and the secret are deleted, so they can't be traced back to you.</p>
<h2>Daily challenge leaderboard</h2>
<p>If you submit a score, the name you type, your score, hits and average time are shown publicly on that day's leaderboard, so don't use your real name if you don't want it seen. Scores are deleted after about 30 days. Your browser keeps a random ID so your best score stays yours, and the server stores only a scrambled version of it. To limit fake entries, it also keeps a scrambled code made from your IP address for that day, the same way as the counter above. If you never submit a score, nothing is sent.</p>
<p>Want a score removed? Ask on the <a href="/contact.html">contact page</a>. Your bests in the practice drills stay in your browser.</p>
<h2>Hosting and server logs</h2>
<p>The site is hosted by Netlify. Like most web hosts, Netlify may automatically log basic technical information such as your IP address, browser type and the pages you request, to deliver and secure the site.</p>
<h2>Cookies and advertising</h2>
<p>This site may use Google AdSense to show ads. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this website or other websites. Google's use of advertising cookies enables it and its partners to serve ads to you based on your visits to this site and/or other sites on the internet.</p>
<p>You can opt out of personalized advertising by visiting Google's <a href="https://adssettings.google.com">Ads Settings</a>. You can also opt out of some third-party vendors' use of cookies for personalized advertising at <a href="https://www.aboutads.info">aboutads.info</a>.</p>
<p>To learn more about how Google uses information from sites that use its services, see <a href="https://policies.google.com/technologies/partner-sites">How Google uses information from sites or apps that use our services</a>.</p>
<h2>Fonts</h2>
<p>The site loads fonts from Google Fonts, which means your browser connects to Google's servers to download them.</p>
<h2>Children</h2>
<p>This site is not directed at children under 13, and we do not knowingly collect personal information from them.</p>
<h2>Changes</h2>
<p>If this policy changes, the updated version will be posted on this page with a new effective date.</p>
<h2>Contact</h2>
<p>Questions about this policy? See the <a href="/contact.html">contact page</a>.</p>
'''),
'guide.html':('How to find your Siege sens','A plain-English guide to Rainbow Six Siege sensitivity: cm/360, eDPI, vertical sens and ADS.','''<h1>How to find your perfect Siege sens</h1>
<p>Most players set their sens once, copy a pro, and never think about it again. But the right sens depends on your mouse, your mousepad and how you aim. This guide explains what each setting actually does so you can make your own call.</p>
<h2>Compare sens with <span data-u="per">in/360</span>, not the number</h2>
<p>The number in your settings means nothing on its own. 10 sens at 400 DPI and 5 sens at 800 DPI feel identical. The best way to compare is <b><span data-u="per">in/360</span></b>: how far you move your mouse to spin all the way around. The <a href="/">calculator</a> works it out for you.</p>
<p>Roughly: under <span data-cm="25" data-d="0">10</span> <span data-u>in</span> is fast, <span data-cm="25" data-d="0">10</span> to <span data-cm="40" data-d="0">16</span> <span data-u>in</span> is medium, and over <span data-cm="40" data-d="0">16</span> <span data-u>in</span> is slow. Siege rewards holding angles and precise head-level aim more than huge flicks, so most competitive players sit in the medium to slow range.</p>
<h2>What eDPI means</h2>
<p>eDPI is your DPI multiplied by your in-game sens. It's a quick way to compare two players' settings, but <span data-u="per">in/360</span> is more useful because it tells you the physical distance.</p>
<h2>Your mousepad matters</h2>
<p>If a 180° turn takes more space than your mousepad has, you'll be lifting your mouse mid-fight. The calculator shows how much of your pad a 180° turn uses so you can tell if your sens fits your setup.</p>
<h2>Vertical sensitivity</h2>
<p>Siege lets you set vertical sens separately. 1:1 (the same as horizontal) is the easiest to build muscle memory with. Some players lower vertical slightly, around 80 to 90%, so pulling down against recoil takes more mouse movement and feels smoother. Go too low and aiming at stairs, hatches and vertical angles starts to feel sluggish.</p>
<h2>How ADS works</h2>
<p>Your ADS speed is your hipfire sens multiplied by your ADS value. That means if you change hipfire, your ADS changes too. Always lock in hipfire first, then tune ADS.</p>
<p>Siege has two ADS modes. <b>Standard</b> uses one value for every zoom level. <b>Advanced</b> lets you set 1.0x, 2.5x, 3.5x and 8.0x separately. The same value moves your view at the same speed on screen at every zoom, but almost every pro runs magnified sights higher, usually with the 2.5x around 1.6 to 1.8 times their 1.0x. The calculator's <b>Set scopes from 1.0x like the pros</b> button fills that in, then fine-tune in T-Hunt or with the sens finder.</p>
<h2>Overflicking or underflicking?</h2>
<p>The fastest way to tune is to watch your flicks. If you keep going past the target, your sens is too high. If you keep stopping short, it's too low. The <a href="/#finder">sens finder</a> uses exactly this: its aim test measures your flicks (or you report what you feel in game), and it adjusts in smaller and smaller steps until it lands on your sweet spot.</p>
<h2>Give it time</h2>
<p>Any new sens feels weird for the first few sessions. Once you've found a sens that tests well, stick with it for at least a week before changing again. Consistency beats a "perfect" number you keep switching.</p>
<h2>More tools</h2>
<p><a href="/edpi.html">eDPI calculator</a>: get your eDPI and <span data-u="per">in/360</span>, and keep the same feel when you change DPI.<br>
<a href="/fov.html">FOV converter</a>: see your Siege FOV in horizontal degrees and match the FOV from other games.<br>
<a href="/convert.html">Sens converter</a>: bring your aim over from Valorant, CS2, Apex and more.<br>
<a href="/pros.html">Pro settings</a>: compare your sens with pro players and find whose setup is closest to yours.<br>
<a href="/graphics.html">Graphics settings</a>: what to run on your graphics card so you can see enemies.<br>
<a href="/share.html">Share code</a>: turn your whole setup into one code or link for your team.</p>
'''),
}
for f,(t,d,b) in pages.items():
    open(os.path.join(D,f),'w').write(canon(HEAD.format(title=t,desc=d)+b+FOOT,f))
# shown by Netlify for any address that doesn't exist
nf=canon(HEAD.format(title='Page not found',desc='That page does not exist.'),'404.html').replace('<link rel="canonical" href="https://siegesenslab.com/404.html">','<meta name="robots" content="noindex">')
open(os.path.join(D,'404.html'),'w').write(nf+'''<h1>Page not found</h1>
<p>That page doesn't exist or has moved. Here's where most people are headed:</p>
<p><a href="/">Sens calculator and aim test</a><br>
<a href="/pros.html">Pro settings</a><br>
<a href="/convert.html">Sens converter</a><br>
<a href="/graphics.html">Graphics settings</a></p>
'''+FOOT)
# add footer + meta description to index
p=os.path.join(D,'index.html');h=open(p).read()
if 'name="description"' not in h:
    h=h.replace('<title>Siege Sens Lab</title>','<title>Siege Sens Lab</title>\n<meta name="description" content="Free Rainbow Six Siege sensitivity calculator and sens finder. Get your cm/360, eDPI, vertical ratio and ADS values for every zoom level.">')
if '<footer class="sitefoot">' not in h:
    h=h.replace('</main>\n\n<script>','''</main>
<footer class="sitefoot" style="border-top:1px solid var(--line);padding:20px max(5vw,16px);font-size:14px;color:var(--mute);display:flex;gap:16px;flex-wrap:wrap"><span>© 2026 Siege Sens Lab</span><a style="color:var(--mute)" href="/about.html">About</a><a style="color:var(--mute)" href="/guide.html">Sens guide</a><a style="color:var(--mute)" href="/contact.html">Contact</a><a style="color:var(--mute)" href="/privacy.html">Privacy policy</a><span>Not affiliated with Ubisoft.</span></footer>

<script>''')
open(p,'w').write(h)
