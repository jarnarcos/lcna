#!/usr/bin/env python3
"""Render data/items.json into index.html. Standard library only."""
import json, html, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DATA = json.loads((ROOT / "data" / "items.json").read_text())
TODAY = datetime.date.fromisoformat(DATA["updated"])
KEEP_DAYS = 120  # past items older than this are hidden

LINKS = [
    ("LCNA website", "https://www.loscerritosna.org/"),
    ("Board agendas & minutes", "https://drive.google.com/drive/folders/1Es3DFqQWYuoJ1RnMkHVKOwZnyl_Qxv-e?usp=sharing"),
    ("Email sign-up", "http://eepurl.com/gmthxL"),
    ("Facebook group", "https://www.facebook.com/groups/1729840095003942"),
    ("Instagram", "https://www.instagram.com/loscerritosna/"),
    ("Pay dues / donate", "https://www.loscerritosna.org/pages/502248"),
    ("Local resources & phone numbers", "https://www.loscerritosna.org/pages/474389"),
    ("Rancho Los Cerritos", "http://www.rancholoscerritos.org/"),
    ("Bixby Knolls events (BKBIA)", "http://bixbyknollsinfo.com/events/"),
]

e = html.escape

def d(s):
    try:
        return datetime.date.fromisoformat(s) if s else None
    except ValueError:
        return None

def fmt(item):
    start, end = d(item.get("date")), d(item.get("end_date"))
    if not start:
        return ""
    out = start.strftime("%b %-d, %Y")
    if end and end != start:
        out = start.strftime("%b %-d") + "–" + (end.strftime("%-d, %Y") if end.month == start.month else end.strftime("%b %-d, %Y"))
    return out

def card(item):
    date = fmt(item)
    new = d(item.get("found")) and (TODAY - d(item["found"])).days <= 1
    return f"""<article class="card">
  <div class="meta">{'<span class="new">New</span>' if new else ''}{e(date)}{' · ' if date else ''}<span class="src">{e(item.get('source',''))}</span></div>
  <h3><a href="{e(item['url'])}" rel="noopener">{e(item['title'])}</a></h3>
  <p>{e(item.get('summary',''))}</p>
</article>"""

def visible(item):
    last = d(item.get("end_date")) or d(item.get("date"))
    return last is None or (TODAY - last).days <= KEEP_DAYS

def sort_key(item):
    return d(item.get("date")) or datetime.date.min

items = [i for i in DATA["items"] if visible(i)]
upcoming = sorted([i for i in items if (d(i.get("end_date")) or d(i.get("date")) or datetime.date.min) >= TODAY and i.get("section") == "event"], key=sort_key)
lcna = sorted([i for i in items if i.get("section") == "lcna"], key=sort_key, reverse=True)
nearby = sorted([i for i in items if i.get("section") == "nearby"], key=sort_key, reverse=True)

def section(title, rows, empty):
    body = "\n".join(card(i) for i in rows) if rows else f'<p class="empty">{e(empty)}</p>'
    return f'<section><h2>{e(title)}</h2>\n{body}\n</section>'

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Los Cerritos Neighborhood News</title>
<style>
:root {{ --bg:#faf8f4; --fg:#1f2421; --muted:#6b6f69; --accent:#2f5d50; --line:#e4e0d8; --card:#fff; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#161917; --fg:#e8e6e1; --muted:#9a9d97; --accent:#8cc5b2; --line:#2c312e; --card:#1d211f; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:17px/1.55 Georgia, "Iowan Old Style", serif; }}
header, main, footer {{ max-width:760px; margin:0 auto; padding:0 20px; }}
header {{ padding-top:40px; border-bottom:2px solid var(--fg); padding-bottom:14px; }}
header h1 {{ margin:0; font-size:2.1rem; letter-spacing:-.01em; }}
header p {{ margin:6px 0 0; color:var(--muted); font:14px/1.4 system-ui, sans-serif; }}
h2 {{ font:600 13px/1 system-ui, sans-serif; text-transform:uppercase; letter-spacing:.08em; color:var(--accent); margin:36px 0 12px; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:6px; padding:14px 16px; margin-bottom:12px; }}
.card h3 {{ margin:4px 0 6px; font-size:1.15rem; }}
.card h3 a {{ color:var(--fg); text-decoration:none; }}
.card h3 a:hover {{ text-decoration:underline; }}
.card p {{ margin:0; }}
.meta {{ font:13px/1.3 system-ui, sans-serif; color:var(--muted); }}
.new {{ background:var(--accent); color:var(--bg); border-radius:3px; padding:1px 6px; margin-right:6px; font-weight:600; }}
.empty {{ color:var(--muted); font-style:italic; }}
ul.links {{ list-style:none; padding:0; columns:2; font:15px/1.8 system-ui, sans-serif; }}
ul.links a {{ color:var(--accent); }}
footer {{ margin-top:40px; padding-bottom:40px; color:var(--muted); font:13px/1.5 system-ui, sans-serif; border-top:1px solid var(--line); padding-top:14px; }}
@media (max-width:520px) {{ ul.links {{ columns:1; }} }}
</style>
</head>
<body>
<header>
  <h1>Los Cerritos Neighborhood News</h1>
  <p>Long Beach, CA 90807 · Updated {e(TODAY.strftime('%A, %B %-d, %Y'))}</p>
</header>
<main>
{section("Upcoming", upcoming, "No upcoming events found right now. Check the LCNA website and Facebook group.")}
{section("From the LCNA", lcna, "Nothing new from the association.")}
{section("Around the neighborhood", nearby, "No nearby news found.")}
<section><h2>Quick links</h2>
<ul class="links">
{''.join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in LINKS)}
</ul></section>
</main>
<footer>
  Compiled automatically each morning from the LCNA website, City of Long Beach and local news sources. Summaries are machine-written; follow the links for the original information. Not an official LCNA publication.
</footer>
</body>
</html>
"""
(ROOT / "index.html").write_text(page)
print(f"wrote index.html: {len(upcoming)} upcoming, {len(lcna)} lcna, {len(nearby)} nearby")
