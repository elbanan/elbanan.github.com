#!/usr/bin/env python3
"""Static site builder for elbanan.github.com.

Reads src/ (templates, content, site.yaml) and emits plain HTML to the repo
root, ready for GitHub Pages. Zero deps beyond markdown + pyyaml.
"""
import hashlib
import html
import shutil
import string
from datetime import datetime, timezone
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT
STYLE_REVISION = hashlib.sha256((SRC / "style.css").read_bytes()).hexdigest()[:12]

MD = markdown.Markdown(
    extensions=["fenced_code", "tables", "sane_lists", "smarty"],
    output_format="html5",
)


def tpl(name: str) -> string.Template:
    return string.Template((SRC / "templates" / name).read_text())


def page(title: str, description: str, content: str, root: str = "", *, writing: bool = False) -> str:
    return tpl("base.html").safe_substitute(
        title=title,
        description=description,
        content=content,
        root=root,
        site_title=SITE["site_title"],
        style_query=f"?v={STYLE_REVISION}" if writing else "",
    )


def render_markdown(path: Path) -> tuple[dict, str]:
    text = path.read_text()
    front = {}
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        front = yaml.safe_load(fm) or {}
        text = body.lstrip()
    MD.reset()
    return front, MD.convert(text)


with open(SRC / "site.yaml") as f:
    SITE = yaml.safe_load(f)

# ---- posts -----------------------------------------------------------------
posts = []
for p in sorted((SRC / "content" / "posts").glob("*.md")):
    date_str, _, rest = p.stem.partition("-")
    # stem like 2026-12-17-new-coordinates
    parts = p.stem.split("-", 3)
    date = f"{parts[0]}-{parts[1]}-{parts[2]}"
    slug = parts[3] if len(parts) > 3 else parts[-1]
    meta, body_html = render_markdown(p)
    minutes = max(1, round(len(body_html.split()) / 200))
    posts.append(
        {
            "title": meta.get("title", slug.replace("-", " ").title()),
            "date": date,
            "date_human": datetime.strptime(date, "%Y-%m-%d").strftime("%b %d, %Y"),
            "description": meta.get("description", ""),
            "slug": slug,
            "minutes": minutes,
            "html": body_html,
        }
    )
posts.sort(key=lambda x: x["date"], reverse=True)

for post in posts:
    d = ROOT / "posts" / post["slug"]
    d.mkdir(parents=True, exist_ok=True)
    body = tpl("post.html").safe_substitute(
        post_title=html.escape(post["title"]),
        date=post["date_human"], iso_date=post["date"], minutes=post["minutes"],
        author=html.escape(SITE["site_title"]), content=post["html"], root="",
    )
    full_title = f"{post['title']} — {SITE['site_title']}"
    desc = post["description"] or SITE["description"]
    (d / "index.html").write_text(page(full_title, desc, body, writing=True))

# ---- blog index ------------------------------------------------------------
by_year: dict[str, list] = {}
for p in posts:
    by_year.setdefault(p["date"][:4], []).append(p)

blog_sections = []
for year in sorted(by_year, reverse=True):
    items = []
    for p in by_year[year]:
        excerpt = f'<p>{html.escape(p["description"])}</p>' if p["description"] else ""
        items.append(
            f'<li><a class="writing-entry" href="/posts/{html.escape(p["slug"])}/">'
            f'<div><h3>{html.escape(p["title"])}</h3>{excerpt}</div>'
            f'<span class="writing-meta"><time datetime="{p["date"]}">{p["date_human"]}</time>'
            f'<span aria-hidden="true">↗</span></span></a></li>'
        )
    blog_sections.append(
        f'<section class="writing-year" aria-labelledby="writing-{year}">'
        f'<h2 id="writing-{year}">{year}</h2><ol>{"".join(items)}</ol></section>'
    )
blog_body = tpl("blog.html").substitute(
    author=html.escape(SITE["site_title"]), archive="\n".join(blog_sections),
)
(ROOT / "blog").mkdir(exist_ok=True)
(ROOT / "blog" / "index.html").write_text(
    page("Writing — " + SITE["site_title"], "Posts by " + SITE["site_title"], blog_body, writing=True)
)

# ---- home ------------------------------------------------------------------
home_rows = []
for p in posts[:5]:
    home_rows.append(
        f'<li><a href="/posts/{p["slug"]}/">'
        f'<span class="pl-title">{html.escape(p["title"])}</span>'
        f'<span class="pl-date">{p["date_human"]}</span></a></li>'
    )

cards = []
for pr in SITE["projects"]:
    cards.append(
        f'<a class="card" href="{pr["url"]}">'
        f'<h3>{pr["name"]} <span class="arr">&nearr;</span></h3>'
        f"<p>{pr['desc']}</p></a>"
    )

home_body = tpl("home.html").safe_substitute(
    posts_home="\n".join(home_rows), projects_home="\n".join(cards), root=""
)
(ROOT / "index.html").write_text(
    page(SITE["site_title"], SITE["description"], home_body)
)

# ---- about -----------------------------------------------------------------
_, about_html = render_markdown(SRC / "content" / "about.md")
about_body = tpl("page.html").safe_substitute(page_title="About", content=about_html)
(ROOT / "about").mkdir(exist_ok=True)
(ROOT / "about" / "index.html").write_text(
    page("About — " + SITE["site_title"], "About " + SITE["site_title"], about_body)
)

# ---- atom feed -------------------------------------------------------------
entries = []
for p in posts:
    entries.append(
        f"""<entry>
  <title>{html.escape(p['title'])}</title>
  <link href="{SITE['url']}/posts/{p['slug']}/"/>
  <id>{SITE['url']}/posts/{p['slug']}/</id>
  <updated>{p['date']}T12:00:00Z</updated>
  <summary>{html.escape(p['description'])}</summary>
</entry>"""
    )
atom = f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{html.escape(SITE['site_title'])}</title>
  <link href="{SITE['url']}"/>
  <updated>{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}</updated>
  <id>{SITE['url']}/</id>
  {chr(10).join(entries)}
</feed>"""
(ROOT / "atom.xml").write_text(atom)

# ---- static assets ---------------------------------------------------------
(ROOT / "assets").mkdir(exist_ok=True)
shutil.copy(SRC / "style.css", ROOT / "assets" / "style.css")
(ROOT / "favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    '<rect width="32" height="32" rx="7" fill="#0a0c10"/>'
    '<path d="M8 22V10l8 8 8-8v12" stroke="#5eead4" stroke-width="2.5"'
    ' fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

print(f"built {len(posts)} posts -> {ROOT}")
