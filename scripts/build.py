#!/usr/bin/env python3
"""Generate the static DeltaX Music site for GitHub Pages."""

from __future__ import annotations

import hashlib
import html
import json
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "data" / "catalog.json").read_text())
SITE = "https://www.deltaxmusic.com"
TODAY = date.today().isoformat()

def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def asset(path: str) -> str:
    version = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:10]
    return f"{path}?v={version}"


def spotify_search(title: str) -> str:
    return "https://open.spotify.com/search/" + quote(f"{title} DeltaX")


def nav(active: str, prefix: str = "") -> str:
    links = [
        ("index.html", "Music", "music"),
        ("about.html", "About", "about"),
        ("socials.html", "Socials", "socials"),
        ("champagne.html", "Champagne", "champagne"),
    ]
    items = []
    for href, label, key in links:
        cls = ' class="is-active" aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{prefix}{href}"{cls}>{label}</a></li>')
    return f"""
<header class="nav">
  <a class="brand" href="{prefix}index.html">DeltaX</a>
  <button class="nav-toggle" type="button" aria-label="Menu" aria-controls="nav-links" aria-expanded="false"><span></span></button>
  <ul class="nav-links" id="nav-links">
    {''.join(items)}
  </ul>
</header>"""


def foot(prefix: str = "") -> str:
    return f"""
<footer>
  <div>© {date.today().year} Logan Mackenzie Voss · DeltaX</div>
  <div>
    <a href="{prefix}about.html">About</a> ·
    <a href="{prefix}champagne.html">Champagne</a> ·
    <a href="{prefix}socials.html">Socials</a>
  </div>
</footer>"""


def head(
    title: str,
    desc: str,
    path: str,
    image: str,
    extra: str = "",
    prefix: str = "",
) -> str:
    canon = f"{SITE}/{path}" if path else SITE + "/"
    img = image if image.startswith("http") else f"{SITE}/{image.lstrip('/')}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="Logan Mackenzie Voss">
<meta name="theme-color" content="#ffffff">
<meta property="og:type" content="website">
<meta property="og:site_name" content="DeltaX">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}">
<meta property="og:image" content="{esc(img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(img)}">
<meta name="twitter:creator" content="@LoganxVoss">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{prefix}assets/favicon.svg">
<link rel="stylesheet" href="{prefix}{asset('assets/css/site.css')}">
{extra}
</head>"""


ARTIST_LD = {
    "@context": "https://schema.org",
    "@type": ["Person", "MusicGroup"],
    "@id": f"{SITE}/#deltax",
    "name": "DeltaX",
    "alternateName": ["Logan Voss", "Logan Mackenzie Voss", "LOVO"],
    "url": SITE,
    "image": f"{SITE}/assets/img/about/mural.jpg",
    "birthDate": "1995-12-25",
    "birthPlace": {"@type": "Place", "name": "San Francisco, California"},
    "homeLocation": {"@type": "Place", "name": "Los Angeles, California"},
    "jobTitle": "Recording artist, producer, and software designer",
    "description": (
        "DeltaX is the recording project of Logan Mackenzie Voss, a Los Angeles "
        "musician born in San Francisco in 1995 and raised partly in Chicago. "
        "He started out rapping as LOVO, then began producing as DeltaX. "
        "His catalog spans more than 15 years, 25+ albums, and hundreds of singles. "
        "His music appears in television shows, commercials, films, and creator content worldwide."
    ),
    "genre": [
        "Dance",
        "Electronic",
        "House",
        "Downtempo",
        "Dubstep",
        "Hip-Hop",
        "Meditation",
    ],
    "sameAs": [
        "https://music.apple.com/us/artist/deltax/1620112963",
        "https://open.spotify.com/artist/6aVIyHMzSIIhYNStHu8fBF",
        "https://www.youtube.com/@DeltaXMusic",
        "https://www.instagram.com/loganxvoss/",
        "https://www.threads.com/@loganxvoss",
        "https://x.com/LoganxVoss",
        "https://pixabay.com/users/deltax-music-34692063/",
        "https://deltaxxx.bandcamp.com/",
        "https://www.loganvoss.com",
    ],
}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_index() -> None:
    slim = [
        {
            "slug": r["slug"],
            "title": r["title"],
            "kind": r["kind"],
            "year": r["year"],
            "releaseDate": r["releaseDate"],
            "genre": r["genre"],
            "tracks": r["tracks"],
            "cover": r["cover"],
            "appleUrl": r["appleUrl"],
            "spotifyUrl": r.get("spotifyUrl") or spotify_search(r["title"]),
            **{key: r[key] for key in ("youtubeUrl", "amazonUrl") if r.get(key)},
        }
        for r in CATALOG
    ]
    write(
        ROOT / "assets" / "js" / "catalog.js",
        "window.DELTAX_CATALOG = " + json.dumps(slim, separators=(",", ":")) + ";",
    )

    latest = max(slim, key=lambda r: r["releaseDate"])
    released = date.fromisoformat(latest["releaseDate"])
    release_date = f"{released:%B} {released.day}, {released.year}"
    kind = "EP" if latest["kind"] == "ep" else latest["kind"].title()
    tracks = f"{latest['tracks']} track{'s' if latest['tracks'] != 1 else ''}"
    services = [("apple", "Apple Music"), ("spotify", "Spotify"), ("youtube", "YouTube"), ("amazon", "Amazon Music")]
    links = []
    for key, label in services:
        url = latest.get(key + "Url")
        attrs = f'href="{esc(url)}"' if url else "hidden"
        if key == "spotify" and url == spotify_search(latest["title"]):
            label = "Search Spotify"
        style = "btn" if key == "apple" else "btn ghost"
        links.append(f'<a class="{style}" id="flow-{key}" {attrs} target="_blank" rel="noopener">{label}</a>')

    ld = json.dumps(ARTIST_LD)
    extra = f'<script type="application/ld+json">{ld}</script>'
    page = f"""{head(
        "DeltaX | Logan Voss | The Discography",
        "Browse 25+ albums and hundreds of singles by DeltaX, the recording project of Los Angeles musician Logan Voss. His music appears in TV, film, and creator content worldwide.",
        "",
        "assets/img/" + latest["cover"],
        extra,
    )}
<body>
{nav("music")}
<main>
  <section class="hero" aria-label="Cover Flow">
    <p class="hero-kicker">The Discography</p>
    <div class="filters" role="group" aria-label="Filter releases" hidden>
      <button class="filter is-on" data-filter="all" aria-pressed="true">All</button>
      <button class="filter" data-filter="album" aria-pressed="false">Albums</button>
      <button class="filter" data-filter="ep" aria-pressed="false">EPs</button>
      <button class="filter" data-filter="single" aria-pressed="false">Singles</button>
    </div>
    <div class="flow-wrap" id="flow-wrap">
      <div class="flow-stage" id="flow-stage">
        <div class="flow-item"><img class="cover" src="assets/img/{esc(latest['cover'])}" alt="{esc(latest['title'])} cover art" width="1000" height="1000" fetchpriority="high"></div>
      </div>
    </div>
    <div class="flow-meta">
      <h1 class="flow-title" id="flow-title" aria-live="polite">{esc(latest['title'])}</h1>
      <p class="flow-sub" id="flow-sub">{kind} · {release_date} · {esc(latest['genre'])} · {tracks}</p>
      <div class="flow-controls" hidden>
        <button type="button" id="flow-prev" aria-label="Previous release">Previous</button>
        <span class="flow-count" id="flow-count"></span>
        <button type="button" id="flow-next" aria-label="Next release">Next</button>
      </div>
      <div class="flow-links">
        {''.join(links)}
      </div>
    </div>
  </section>
</main>
<script src="{asset('assets/js/catalog.js')}"></script>
<script src="{asset('assets/js/coverflow.js')}"></script>
<script src="{asset('assets/js/site.js')}"></script>
</body>
</html>"""
    write(ROOT / "index.html", page)


SOCIALS = [
    ("Apple Music", "https://music.apple.com/us/artist/deltax/1620112963"),
    ("Spotify", "https://open.spotify.com/artist/6aVIyHMzSIIhYNStHu8fBF"),
    ("YouTube", "https://www.youtube.com/@DeltaXMusic"),
    ("Instagram", "https://www.instagram.com/loganxvoss/"),
    ("Threads", "https://www.threads.com/@loganxvoss"),
    ("X", "https://x.com/LoganxVoss"),
    ("Pixabay", "https://pixabay.com/users/deltax-music-34692063/"),
    ("Bandcamp", "https://deltaxxx.bandcamp.com/"),
    ("loganvoss.com", "https://www.loganvoss.com"),
]


def build_socials() -> None:
    cards = "".join(
        f'<a href="{esc(url)}" target="_blank" rel="noopener"><strong>{esc(name)}</strong></a>'
        for name, url in SOCIALS
    )
    page = f"""{head(
        "DeltaX Socials",
        "Official links for DeltaX: Apple Music, Spotify, YouTube, Instagram, Threads, X, Pixabay, Bandcamp, and loganvoss.com.",
        "socials.html",
        "assets/img/about/mural.jpg",
    )}
<body class="page-fill">
{nav("socials")}
<main class="section">
  <p class="eyebrow">Socials</p>
  <h1>Listen, follow, or get in touch.</h1>
  <div class="social-list">{cards}</div>
</main>
{foot()}
<script src="{asset('assets/js/site.js')}"></script>
</body>
</html>"""
    write(ROOT / "socials.html", page)


def build_about() -> None:
    extra = f'<script type="application/ld+json">{json.dumps(ARTIST_LD)}</script>'
    page = f"""{head(
        "About DeltaX | Logan Voss",
        "Logan Voss tells the story of his early LOVO mixtapes, his dance records as DeltaX, and the mastering studio he built.",
        "about.html",
        "assets/img/about/mural.jpg",
        extra,
    )}
<body>
{nav("about")}
<main>
  <section class="about-hero">
    <p class="eyebrow">About</p>
    <h1>Logan Voss is DeltaX.</h1>
    <p class="lede">A wizard of sound. 15+ years of dope records.</p>
    <figure class="story-image story-image-wide">
      <img src="assets/img/about/mural.jpg" alt="Logan Voss standing in front of a mural in Los Angeles" width="2400" height="1800">
      <figcaption>Los Angeles</figcaption>
    </figure>
  </section>

  <section class="section">
    <p class="eyebrow">Work</p>
    <h2>DatPiff to dance music.</h2>
    <div class="story-split">
      <div class="prose">
        <p>I started making music because of DatPiff.</p>
        <p>In high school, I was obsessed with finding new hip-hop records and mixtapes. I spent hours digging through DatPiff.com for the latest releases. Eventually, listening wasn't enough. I wanted to make something of my own.</p>
        <p>I had no idea what I was doing, so I taught myself. I found beats, wrote lyrics, recorded songs, figured out how to release them, and slowly learned how the entire process worked. I started making music under the name <strong>LOVO</strong>, and those early mixtapes became my introduction to being an artist. You can still find them on <a class="yt-link" href="https://www.youtube.com/watch?v=KkypqGfXnGc&amp;list=PLi2J15BKiAqzJ5OYQhubeDC_LaXn4KllS" target="_blank" rel="noopener">YouTube</a>.</p>
        <p>Then my taste started changing.</p>
        <p>Throughout college, I became increasingly obsessed with electronic music. I loved the scale of it, the energy, and especially what could happen when production itself became the centerpiece of a song. Eventually, the beats took over completely.</p>
        <p>That evolution became <strong>DeltaX</strong>.</p>
        <p>Once again, I was starting from zero. I taught myself electronic music production the same way I had taught myself everything else: by experimenting, breaking things, studying what worked, and making a lot of music.</p>
        <p>Sampling became a huge part of that process. A lot of my favorite work starts with pieces of existing sound that I cut apart, reshape, layer, and combine until they become something completely new. That process of transformation is still at the center of how I make music today.</p>
        <p>You can see how I build songs as DeltaX on <a class="yt-link" href="https://www.youtube.com/watch?v=hF_60YaPTkM&amp;list=PL5lvwEBe-mTsi4fvG8kdIRIKpDYHBAwJn" target="_blank" rel="noopener">YouTube</a>.</p>
      </div>
      <figure class="story-image story-image-portrait">
        <img src="assets/img/about/yosemite.jpg" alt="Logan Voss standing on a mountain in Yosemite" width="2400" height="3600">
        <figcaption>Yosemite</figcaption>
      </figure>
    </div>
    <div class="stats">
      <div><span class="stat-n">25+</span><span class="stat-l">Studio albums</span></div>
      <div><span class="stat-n">{len(CATALOG)}</span><span class="stat-l">Releases</span></div>
      <div><span class="stat-n">100K+</span><span class="stat-l">Pixabay downloads</span></div>
      <div><span class="stat-n">1M+</span><span class="stat-l">Streams</span></div>
    </div>
  </section>

  <section class="section">
    <p class="eyebrow">Background</p>
    <h2>Two states. One love.</h2>
    <div class="story-split story-split-reverse">
      <figure class="story-image story-image-portrait">
        <img src="assets/img/about/mm7-artwork.jpg" alt="Meditation Music 7 artwork photographed by Logan Voss" width="2000" height="2667">
        <figcaption>Meditation Music 7</figcaption>
      </figure>
      <div class="prose">
        <p>I was born in San Francisco on Christmas Day, 1995.</p>
        <p>I moved to Chicago at ten and fell in love with hip-hop there. When I moved back to California for college in San Luis Obispo, I got into electronic dance music. Whatever the genre, music is still part of my everyday flow.</p>
      </div>
    </div>
  </section>

  <section class="section">
    <p class="eyebrow">Reach</p>
    <h2>Music is created to be heard.</h2>
    <div class="prose">
      <p>After years of releasing tracks and hearing almost nothing back, I started to rethink what success in music looked like for me. I put my entire DeltaX discography on <a href="https://pixabay.com/users/deltax-music-34692063/">Pixabay</a> so people could download and use it for free.</p>
      <p>Giving the music away helped it spread. The tracks picked up millions of streams and hundreds of thousands of downloads. I was nervous about giving away a collection I'd worked so hard on, but it was time. And wow, did it pay off.</p>
    </div>
  </section>

  <section class="about-hero about-visual-break">
    <figure class="story-image story-image-wide">
      <img src="assets/img/about/ocean-jump.jpg" alt="Logan Voss mid-jump on a rocky ledge overlooking the sea" width="2400" height="1800">
      <figcaption>Rock of Gibraltar</figcaption>
    </figure>
  </section>

  <section class="section">
    <p class="eyebrow">Now</p>
    <h2>Still cooking.</h2>
    <div class="prose">
      <p>Things have gotten a lot busier lately. With music taking off, I've been spending more of my time exploring other artistic disciplines.</p>
      <p>I've been looking into AI music production. At first, the idea of clicking a button to make a song turned me off. Since then, I've warmed up to what the technology can do.</p>
      <p>That research led me to create <a href="champagne.html">Champagne</a>, a mastering app that helps thin mixes sound fuller.</p>
      <p>I'm still figuring out whether generative AI fits into my own music, but I'm happy I could build a tool for other artists.</p>
    </div>
  </section>
</main>
{foot()}
<script src="{asset('assets/js/site.js')}"></script>
</body>
</html>"""
    write(ROOT / "about.html", page)


def build_champagne() -> None:
    software_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Champagne",
        "applicationCategory": "MultimediaApplication",
        "description": "A one-click mastering studio for AI music with four mastering styles and unlimited local exports.",
        "offers": {
            "@type": "Offer",
            "price": "49.99",
            "priceCurrency": "USD",
        },
        "author": {"@id": f"{SITE}/#deltax"},
    })
    extra = f'<script type="application/ld+json">{software_ld}</script>'
    page = f"""{head(
        "Champagne | AI Music Mastering",
        "Try Champagne in your browser, or get the Mac app for $49.99. Choose from four mastering styles and export your track as a 24-bit WAV.",
        "champagne.html",
        "assets/img/champagne-icon.png",
        extra,
    )}
<body>
{nav("champagne")}
<main>
  <section class="section champagne-hero">
    <div>
      <p class="eyebrow">Champagne</p>
      <h1>Master AI music.</h1>
      <p class="lede">Drop in a track, pick a style, and export your finished master.</p>
      <div class="champagne-buy">
        <span class="price">$49.99</span>
        <span class="price-note">One price. Unlimited masters.</span>
      </div>
      <div class="links">
        <a class="btn" href="studio/">Try in your browser</a>
        <a class="btn" href="https://apps.apple.com/us/app/champagne-mastering-studio/id6758863788?mt=12" target="_blank" rel="noopener">Mac App Store</a>
      </div>
    </div>
    <img class="champagne-icon" src="assets/img/champagne-icon.png" alt="Champagne app icon" width="1024" height="1024">
  </section>

  <section class="section champagne-origin">
    <p class="eyebrow">Created through experience</p>
    <h2>Filling the gap</h2>
    <div class="prose">
      <p>I started exploring AI music tools because I wanted to understand how they worked. I made most of my catalog without AI, and I'm very proud of that. As an artist, I want to know what's available to me from every angle.</p>
      <p>The tools can write a song. They do not make it sound finished. That's where Champagne comes in.</p>
    </div>
  </section>

  <section class="section champagne-process">
    <p class="eyebrow">Easy peasy</p>
    <h2>Four steps</h2>
    <div class="steps">
      <div class="step"><span>01</span><b>Import</b><p>WAV, AIFF, MP3, M4A, or FLAC</p></div>
      <div class="step"><span>02</span><b>Pick a style</b><p>Choose one of four mastering styles for your track.</p></div>
      <div class="step"><span>03</span><b>Preview</b><p>Compare the master with your original. Trim the track or adjust the fades.</p></div>
      <div class="step"><span>04</span><b>Export</b><p>Save your master as a 24-bit, 48 kHz WAV file.</p></div>
    </div>
  </section>

  <section class="section">
    <div class="champagne-detail">
      <div>
        <p class="eyebrow">Teardown</p>
        <h2>Under the hood</h2>
      </div>
      <div class="prose">
        <p>Champagne analyzes your track, adjusts its level and EQ, applies compression, and controls peaks. Processing runs on your device.</p>
        <p>I drew on more than 15 years of sound design experience to tune Champagne's mastering engine.</p>
      </div>
    </div>
  </section>

  <section class="section champagne-styles">
    <p class="eyebrow">Mastering</p>
    <h2>Four styles</h2>
    <div class="styles">
      <div class="style"><b>Full Power</b><span>Loud and punchy.</span></div>
      <div class="style"><b>Warm Presence</b><span>Warm and close.</span></div>
      <div class="style"><b>Modern Crisp</b><span>Clear and open.</span></div>
      <div class="style"><b>Dominant</b><span>Heavy and club-loud.</span></div>
    </div>
  </section>

  <section class="section champagne-close">
    <h2>Pay once. No subscription.</h2>
    <div class="champagne-buy">
      <span class="price">$49.99</span>
      <span class="price-note">Unlimited masters. Forever.</span>
    </div>
    <div class="links">
      <a class="btn" href="studio/">Try in your browser</a>
      <a class="btn" href="https://apps.apple.com/us/app/champagne-mastering-studio/id6758863788?mt=12" target="_blank" rel="noopener">Mac App Store</a>
    </div>
  </section>
</main>
{foot()}
<script src="{asset('assets/js/site.js')}"></script>
</body>
</html>"""
    write(ROOT / "champagne.html", page)


def build_meta() -> None:
    write(ROOT / "CNAME", "www.deltaxmusic.com\n")
    write(ROOT / ".nojekyll", "")
    write(
        ROOT / "robots.txt",
        f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n",
    )
    urls = ["", "about.html", "socials.html", "champagne.html", "studio/"]
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        loc = f"{SITE}/{u}" if u else f"{SITE}/"
        pri = "1.0" if u == "" else "0.8"
        body.append(
            f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>{pri}</priority></url>"
        )
    body.append("</urlset>")
    write(ROOT / "sitemap.xml", "\n".join(body))
    write(
        ROOT / "assets" / "favicon.svg",
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<rect width="32" height="32" fill="#fff"/>
<text x="16" y="22" text-anchor="middle" font-family="Helvetica Neue, Arial, sans-serif" font-size="15" font-weight="500" letter-spacing="0.08em" fill="#1d1d1f">DX</text>
</svg>""",
    )
    write(
        ROOT / "404.html",
        f"""{head(
            "Page not found | DeltaX",
            "This page is not in the DeltaX catalog.",
            "404.html",
            "assets/img/about/mural.jpg",
            prefix="/",
        )}
<body>
{nav("", "/")}
<main class="section">
  <p class="eyebrow">404</p>
  <h1>Not in the library.</h1>
  <p class="lede"><a href="/">Back to the catalog.</a></p>
</main>
{foot("/")}
<script src="/{asset('assets/js/site.js')}"></script>
</body>
</html>""",
    )


def main() -> None:
    print(f"Building {len(CATALOG)} releases…")
    music_dir = ROOT / "music"
    if music_dir.exists():
        shutil.rmtree(music_dir)
    build_index()
    build_about()
    build_socials()
    build_champagne()
    build_meta()
    print("Done.")


if __name__ == "__main__":
    main()
