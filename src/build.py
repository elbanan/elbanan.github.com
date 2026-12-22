#!/usr/bin/env python3
"""Static site builder for elbanan.github.com.

Reads src/ (templates, content, site.yaml) and emits plain HTML to the repo
root, ready for GitHub Pages. Zero deps beyond markdown + pyyaml.
"""
import hashlib
import html
import re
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


NAV = [("Home", "/"), ("Writing", "/blog/"), ("Research", "/research/"), ("About", "/about/")]


def page(title: str, description: str, content: str, root: str = "", section: str = "") -> str:
    nav = "\n    ".join(
        f'<a href="{root}{href}"{" aria-current=" + chr(34) + "page" + chr(34) if href == section else ""}>{name}</a>'
        for name, href in NAV
    )
    return tpl("base.html").safe_substitute(
        title=html.escape(title),
        description=html.escape(description),
        content=content,
        root=root,
        nav=nav,
        github=SITE["github"],
        orcid=SITE["orcid"],
        site_title=SITE["site_title"],
        style_query=f"?v={STYLE_REVISION}",
    )


def row(label: str, items: list[str]) -> str:
    """A headed list of entries."""
    return (
        f'<section class="group"><h2>{html.escape(label)}</h2>\n'
        f'<ul class="entries">\n{chr(10).join(items)}\n</ul></section>'
    )


def entry(title: str, meta: str = "", url: str = "", text: str = "", kind: str = "") -> str:
    """One list entry. `meta` is HTML; everything else is escaped here."""
    heading = html.escape(title)
    if url:
        heading = f'<a href="{html.escape(url)}">{heading}</a>'
    body = f"<p>{html.escape(text)}</p>" if text else ""
    note = f'<p class="meta">{meta}</p>' if meta else ""
    return f'<li class="entry{" " + kind if kind else ""}"><h3>{heading}</h3>{body}{note}</li>'


def byline(p: dict) -> str:
    return (
        f'<p class="meta"><time datetime="{p["date"]}">{p["date_human"]}</time>'
        f'<span>{p["minutes"]} min read</span></p>'
    )


def post_card(p: dict, kind: str = "card") -> str:
    """A post in a list: words on one side, its first image (if any) on the other."""
    url = f'/posts/{html.escape(p["slug"])}/'
    picture = (
        f'<a class="thumb" href="{url}" tabindex="-1" aria-hidden="true">'
        f'<img src="{html.escape(p["image"])}" alt=""{"" if kind == "feature" else " loading=" + chr(34) + "lazy" + chr(34)}></a>'
        if p["image"] else ""
    )
    summary = f'<p class="summary">{html.escape(p["description"])}</p>' if p["description"] else ""
    level = "h2" if kind == "feature" else "h3"
    return (
        f'<article class="{kind}{"" if picture else " no-thumb"}">{picture}<div>'
        f'<{level}><a href="{url}">{html.escape(p["title"])}</a></{level}>{summary}{byline(p)}</div></article>'
    )


def is_opening(description: str, body_html: str) -> bool:
    """True when the description just repeats how the post begins."""
    def plain(text: str) -> str:
        return re.sub(r"[^a-z0-9]", "", html.unescape(re.sub(r"<[^>]+>", "", text)).lower())
    return plain(body_html).startswith(plain(description))


def paper_entry(p: dict) -> str:
    meta = f'<cite>{html.escape(p["venue"])}</cite>, {p["year"]}'
    if p.get("role"):
        meta += f'. {html.escape(p["role"])}.'
    return entry(p["title"], meta, p.get("url", ""))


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
PAPERS = yaml.safe_load((SRC / "papers.yaml").read_text())
ABOUT = yaml.safe_load((SRC / "about.yaml").read_text())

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
            "date_human": datetime.strptime(date, "%Y-%m-%d").strftime("%B %-d, %Y"),
            "description": meta.get("description", ""),
            "slug": slug,
            "minutes": minutes,
            "html": body_html,
            "image": (re.search(r'<img[^>]*\ssrc="([^"]+)"', body_html) or [None, ""])[1],
        }
    )
posts.sort(key=lambda x: x["date"], reverse=True)

# Drop pages whose post no longer exists, so unpublishing takes them offline.
live = {post["slug"] for post in posts}
for old in (ROOT / "posts").glob("*/"):
    if old.name not in live:
        shutil.rmtree(old)

for post in posts:
    d = ROOT / "posts" / post["slug"]
    d.mkdir(parents=True, exist_ok=True)
    subtitle = "" if is_opening(post["description"], post["html"]) else post["description"]
    others = [p for p in posts if p is not post][:3]
    body = tpl("post.html").safe_substitute(
        post_title=html.escape(post["title"]),
        subtitle=f'<p class="subtitle">{html.escape(subtitle)}</p>' if subtitle else "",
        byline=byline(post), content=post["html"], root="",
        more="\n".join(post_card(p) for p in others),
    )
    full_title = f"{post['title']} — {SITE['site_title']}"
    desc = post["description"] or SITE["description"]
    (d / "index.html").write_text(page(full_title, desc, body, section="/blog/"))

# ---- blog index ------------------------------------------------------------
by_year: dict[str, list] = {}
for p in posts:
    by_year.setdefault(p["date"][:4], []).append(p)

blog_sections = [
    f'<section class="group"><h2>{year}</h2>\n{chr(10).join(post_card(p) for p in by_year[year])}\n</section>'
    for year in sorted(by_year, reverse=True)
]
blog_body = tpl("blog.html").substitute(archive="\n".join(blog_sections))
(ROOT / "blog").mkdir(exist_ok=True)
(ROOT / "blog" / "index.html").write_text(
    page("Writing — " + SITE["site_title"], "Posts by " + SITE["site_title"], blog_body, section="/blog/")
)

# ---- home ------------------------------------------------------------------
home_body = tpl("home.html").safe_substitute(
    feature="\n".join(post_card(p, "feature") for p in posts[:1]),
    posts_home="\n".join(post_card(p) for p in posts[1:8]),
    papers_home="\n".join(
        entry(p["title"], f'<cite>{html.escape(p["venue"])}</cite>, {p["year"]}', p.get("url", ""))
        for group in PAPERS for p in group["papers"] if p.get("selected")
    ),
    root="",
)
(ROOT / "index.html").write_text(
    page(SITE["site_title"], SITE["description"], home_body, section="/")
)

# ---- research --------------------------------------------------------------
software = [entry(p["name"], url=p["url"], text=p["desc"]) for p in SITE["projects"]]
research_body = tpl("research.html").substitute(sections="\n".join(
    [row("Software", software)]
    + [row(group["topic"], [paper_entry(p) for p in group["papers"]]) for group in PAPERS]
))
(ROOT / "research").mkdir(exist_ok=True)
(ROOT / "research" / "index.html").write_text(
    page("Research — " + SITE["site_title"], "Publications and open-source software by " + SITE["site_title"], research_body, section="/research/")
)

# ---- about -----------------------------------------------------------------
_, about_html = render_markdown(SRC / "content" / "about.md")
about_body = tpl("about.html").safe_substitute(
    root="",
    content=about_html,
    sections="\n".join(
        row(group["heading"], [entry(name, html.escape(note)) for name, note in group["items"]])
        for group in ABOUT
    ),
)
(ROOT / "about").mkdir(exist_ok=True)
(ROOT / "about" / "index.html").write_text(
    page("About — " + SITE["site_title"], "About " + SITE["site_title"], about_body, section="/about/")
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
shutil.copy(SRC / "theme.js", ROOT / "assets" / "theme.js")
shutil.copy(SRC / "window-level.js", ROOT / "assets" / "window-level.js")
shutil.copy(SRC / "share.js", ROOT / "assets" / "share.js")

print(f"built {len(posts)} posts -> {ROOT}")
