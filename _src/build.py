#!/usr/bin/env python3
"""Build index.html (English), de/index.html (German) and sitemap.xml from _src/page.html.

Text in both languages is written in page.html as
  <span data-l="en" class="on">English</span><span data-l="de">Deutsch</span>
Run: python3 _src/build.py
"""
import datetime
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://sommer-lukas.github.io"
URLS = {"en": f"{SITE}/", "de": f"{SITE}/de/"}
IMAGE = f"{SITE}/assets/img/lukas-sommer.jpg"

META = {
    "en": {
        "title": "Lukas Sommer | Machine Learning & Autonomous Driving, Nuremberg",
        "description": "Computer science student at TH Nuremberg and Nokia. Machine learning for test selection, autonomous driving in Formula Student, and projects like Stateflow.",
        "locale": "en_US",
        "job": "Dual Student, ML & Software Engineering",
        "th": "TH Nuremberg",
        "city": "Nuremberg",
    },
    "de": {
        "title": "Lukas Sommer | Machine Learning & autonomes Fahren, Nürnberg",
        "description": "Dualer Informatikstudent an der TH Nürnberg und bei Nokia. Machine Learning für Testauswahl, autonomes Fahren in der Formula Student und Projekte wie Stateflow.",
        "locale": "de_DE",
        "job": "Dualer Student, ML & Software Engineering",
        "th": "TH Nürnberg",
        "city": "Nürnberg",
    },
}


def head(lang):
    m, other = META[lang], "de" if lang == "en" else "en"
    title, desc = html.escape(m["title"]), html.escape(m["description"])
    return f"""<meta name="google-site-verification" content="5viT_o3Lq5PNJRWXzaWIwfYXOw2Q0kTwsqNvJO0sNbQ">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{URLS[lang]}">
<link rel="alternate" hreflang="en" href="{URLS['en']}">
<link rel="alternate" hreflang="de" href="{URLS['de']}">
<link rel="alternate" hreflang="x-default" href="{URLS['en']}">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Lukas Sommer">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URLS[lang]}">
<meta property="og:locale" content="{m['locale']}">
<meta property="og:locale:alternate" content="{META[other]['locale']}">
<meta property="og:image" content="{IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="1200">
<meta property="og:image:alt" content="Lukas Sommer">
<meta name="twitter:card" content="summary">"""


def jsonld(lang):
    """Structured data. Only state what the visible page states."""
    m = META[lang]
    me = {"@id": f"{SITE}/#person"}

    def code(name, repo, role, url=None):
        item = {"@type": "SoftwareSourceCode", "name": name, "codeRepository": repo, role: me}
        return {**item, "url": url} if url else item

    graph = [
        {
            "@type": "ProfilePage",
            "@id": f"{URLS[lang]}#page",
            "url": URLS[lang],
            "name": m["title"],
            "description": m["description"],
            "inLanguage": lang,
            "dateModified": datetime.date.today().isoformat(),
            "mainEntity": me,
        },
        {
            "@type": "Person",
            **me,
            "name": "Lukas Sommer",
            "givenName": "Lukas",
            "familyName": "Sommer",
            "url": f"{SITE}/",
            "image": IMAGE,
            "email": "mailto:lukassommer810@gmail.com",
            "description": m["description"],
            "jobTitle": m["job"],
            "worksFor": {"@type": "Organization", "name": "Nokia", "url": "https://www.nokia.com/"},
            "memberOf": {"@type": "Organization", "name": "Strohm & Söhne", "url": "https://strohmundsoehne.de/"},
            "affiliation": {"@type": "CollegeOrUniversity", "name": m["th"], "url": "https://www.th-nuernberg.de/"},
            "address": {"@type": "PostalAddress", "addressLocality": m["city"], "addressCountry": "DE"},
            "knowsLanguage": ["de", "en"],
            "knowsAbout": [
                "Machine Learning", "Autonomous Driving", "Anomaly Detection", "Embedded Systems",
                "Observability", "Sensor Fusion", "SLAM", "ROS 2", "Speech Recognition", "Python", "C++",
            ],
            "award": [
                "2nd place, Speech-to-Speech Hackathon (Arduino, 2026)",
                "Deutschlandstipendium (2026)",
                "e-fellows.net scholarship (2025)",
            ],
            "sameAs": ["https://github.com/Sommer-Lukas", "https://www.linkedin.com/in/sommer-lukas/"],
        },
        code("Stateflow", "https://github.com/Sommer-Lukas/ti-tutor", "creator", "https://www.stateflow.top"),
        code("ColonySearch", "https://github.com/Sommer-Lukas/ColonySearch", "creator"),
        code("OncoBoard.ai", "https://github.com/RaneemK-commits/OncoBoard.ai", "contributor", "https://onco-board-ai.vercel.app"),
        code("Sonara", "https://github.com/RaneemK-commits/sonara", "contributor"),
    ]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1, ensure_ascii=False)
    return f'<script type="application/ld+json">\n{data}\n</script>'


def render(source, lang):
    other = "de" if lang == "en" else "en"
    out = re.sub(rf'<span data-l="{other}"[^>]*>.*?</span>', "", source, flags=re.S)
    out = re.sub(rf'<span data-l="{lang}"[^>]*>(.*?)</span>', r"\1", out, flags=re.S)
    for attr, name in (("aria", "aria-label"), ("alt", "alt")):
        pattern = rf'data-{attr}-de="([^"]*)" {name}="([^"]*)"'
        out = re.sub(pattern, lambda x: f'{name}="{x[1 if lang == "de" else 2]}"', out)
    out = out.replace(f'hreflang="{lang}" lang="{lang}"', f'hreflang="{lang}" lang="{lang}" aria-current="page"')
    out = out.replace("{{LANG}}", lang).replace("{{HEAD}}", head(lang)).replace("{{JSONLD}}", jsonld(lang))
    for leftover in ("data-l=", "data-aria-de", "data-alt-de", "{{"):
        assert leftover not in out, f"unresolved {leftover} in {lang}"
    return out


def sitemap():
    alternates = "".join(
        f'    <xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>\n'
        for h, u in (*URLS.items(), ("x-default", URLS["en"]))
    )
    today = datetime.date.today().isoformat()
    entries = "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{today}</lastmod>\n{alternates}  </url>\n" for u in URLS.values())
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{entries}</urlset>\n"
    )


if __name__ == "__main__":
    page = (ROOT / "_src/page.html").read_text(encoding="utf-8")
    (ROOT / "de").mkdir(exist_ok=True)
    (ROOT / "index.html").write_text(render(page, "en"), encoding="utf-8")
    (ROOT / "de/index.html").write_text(render(page, "de"), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print("built index.html, de/index.html, sitemap.xml")
