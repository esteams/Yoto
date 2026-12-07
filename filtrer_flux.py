#!/usr/bin/env python3
"""Génère un flux RSS filtré d'« Une histoire et... Oli » pour une carte Yoto "en direct".

Retire : ce qui n'est pas une histoire (bandes-annonces, promos, autres podcasts),
les histoires en plusieurs parties et les séries, les doublons (garde la version la
plus récente) et toutes les histoires listées dans selection.json (la carte de 5 h).

Usage : python3 filtrer_flux.py   → écrit docs/oli.xml
"""
import json, os, re, sys, unicodedata, urllib.request
import xml.etree.ElementTree as ET

SOURCE = "https://radiofrance-podcast.net/podcast09/podcast_d555ed4e-dbe5-4908-912e-b3169f9ceede.xml"
MAX_ITEMS = 100   # limite de pistes d'une carte Yoto ; mettre 0 pour ne pas limiter
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "docs", "oli.xml")
SELECTION = os.path.join(HERE, "selection.json")

NS = {
    "itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd",
    "pa": "http://podcastaddict.com",
    "podcastRF": "http://radiofrance.fr/Lancelot/Podcast#",
    "googleplay": "http://www.google.com/schemas/play-podcasts/1.0",
}
for p, u in NS.items():
    ET.register_namespace(p, u)
IT = "{%s}" % NS["itunes"]

NOT_STORY = re.compile(r"bande[- ]annonce|retrouvez tous|trapenard|mon petit france inter|odyss[ée]es"
                       r"|partie\s*\d|part\s*\d", re.I)


def seconds(d):
    s = 0
    for p in (d or "0").split(":"):
        s = s * 60 + int(p or 0)
    return s


def core(title):
    s = title.strip()
    m = re.search(r"[“\"«]\s*([^”\"»]+?)\s*[”\"»]", s)
    if m:
        s = m.group(1)
    else:
        s = re.sub(r"^.*?:\s*", "", s)
        s = re.sub(r",?\s+(par|de)\s+[A-ZÉ].*$", "", s)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"^(l'|l’|le |la |les )", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def main():
    if os.path.exists(SELECTION):
        with open(SELECTION, encoding="utf-8") as f:
            on_card = {s["core"] for s in json.load(f)["stories"]}
    else:
        print("Attention : selection.json absent, aucune histoire de la carte 5 h n'est exclue.", file=sys.stderr)
        on_card = set()

    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0 oli-yoto/1.0"})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=60).read())
    channel = root.find("channel")

    # Ne pas laisser les applis suivre la redirection vers le flux d'origine.
    for tag in (IT + "new-feed-url", "{%s}new-feed-url" % NS["pa"]):
        for el in channel.findall(tag):
            channel.remove(el)
    channel.find("title").text = "Oli – en direct (filtré)"
    sub = channel.find(IT + "subtitle")
    if sub is not None:
        sub.text = "Oli – en direct (filtré)"

    items = channel.findall("item")
    stories = []
    for it in items:
        t = it.findtext("title") or ""
        if it.find("enclosure") is None or NOT_STORY.search(t) or seconds(it.findtext(IT + "duration")) <= 180:
            continue
        stories.append((it, core(t)))

    cores = {c for _, c in stories}
    series = {a for a in cores for b in cores if a != b and (b.startswith(a) or a.startswith(b))}

    keep, seen = [], set()
    for it, c in stories:                 # le flux va du plus récent au plus ancien
        if c in series or c in seen or c in on_card:
            continue
        seen.add(c)
        keep.append(it)
    if MAX_ITEMS:
        keep = keep[:MAX_ITEMS]

    keep_ids = {id(it) for it in keep}
    for it in items:
        if id(it) not in keep_ids:
            channel.remove(it)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    print(f"{len(items)} épisodes dans la source → {len(keep)} gardés "
          f"({len(on_card)} déjà sur la carte 5 h exclus) → {os.path.relpath(OUT, HERE)}")


if __name__ == "__main__":
    main()
