# Siege Sens Lab

Free Rainbow Six Siege sensitivity tools at [siegesenslab.com](https://siegesenslab.com).

- `site/` is the live website. Netlify publishes this folder on every push to `main`.
- `build/` holds the scripts that generate the guide, tool and pro settings pages.
  - `python3 build/pages.py` rebuilds About, Contact, Privacy and the Guide.
  - `python3 build/tools.py` rebuilds the eDPI, FOV and Share code pages.
  - `python3 build/graphics.py` rebuilds the Graphics settings page.
  - `python3 build/convert.py` rebuilds the Sens converter page.
  - `python3 build/brand_assets.py` remakes favicon.svg, apple-touch-icon.png and og.png (needs cairocffi and the Barlow fonts).
  - Aim practice drills (tracking, peek) live in `site/index.html` (`practiceOpen`, `spawnPractice`). Best scores are kept in the browser only.
  - `netlify/functions/leaderboard.mjs` is the daily aim challenge leaderboard. Players are a random browser token, networks a daily-salted hash; both are unlinkable once the day's secret is deleted. Set an `LB_ADMIN` environment variable in Netlify to enable removing entries.
  - `netlify/functions/helped.mjs` is the "players helped" counter (Netlify Blobs). `START` in it is the starting number.
  - Lengths: every page shows inches by default with an in/cm toggle in the nav. Values stay in cm in code; mark static ones with data-cm (see L() in pros_build.py) and use U.f()/U.unit/U.per in scripts.
  - ADS math: `FM`/`adsScale` in `site/index.html` follow Ubisoft's Y5S3 formula. If a season changes sight magnifications, update `SCOPES` and `FM` there and the scope lists in `build/tools.py`.
  - `site/theme.css` is the shared dark theme and `site/site.js` the phone menu; every page loads both.
  - `python3 build/pros_build.py` rebuilds the pro settings page, every player page and the sitemap from `build/pros.txt`.
- `site/index.html` (the main calculator) is edited directly.

`build/pros.txt` has one player per line:
`name|region|team|id|dpi|hsens|vsens|multiplier|ADS (1X=..;2.5X=..)|fov|aspect ratio|mouse|last updated`
