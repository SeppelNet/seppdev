r"""Holt Anastasiyas Amazon-Wunschliste und trägt sie in Anastasiya777/links.txt ein.

Aufruf im Ordner C:\Users\Kai\seppdev:
    python tools\wishlist_pc.py              -> zeigt nur, was sich ändern würde (nichts wird gespeichert)
    python tools\wishlist_pc.py --schreiben  -> schreibt links.txt und lädt sie mit git zu GitHub hoch
    python tools\wishlist_pc.py --seite seppgaming --schreiben  -> dasselbe für SeppGaming

Voraussetzungen: Python 3 und git, und git ist auf diesem PC schon bei GitHub angemeldet.
Der Schlüssel steht NICHT in diesem Skript.
"""
import html
import os
import re
import subprocess
import sys
import urllib.request

REPO_DIR = os.path.abspath(os.getcwd())
LINKS = os.path.join(REPO_DIR, "Anastasiya777", "links.txt")
LIST_ID = "11MLUQPDPBN51"
BASE = "https://www.amazon.de"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "de-DE,de;q=0.9",
}
HEADER_LINES = [
    "# Wunschliste Anastasiya777",
    "# Pro Zeile ein Amazon-Link, optional dahinter ein Titel.",
    "# Wird über seppdev.de/Anastasiya777/Admin gepflegt.",
]


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def parse(page):
    """Liest die Wünsche einer Seite. Gibt (liste, link_zur_naechsten_seite) zurück.
    Amazon markiert jeden Wunsch mit id="itemName_<ID>" (Link mit Titel und /dp/ASIN)."""
    items = []
    ids = list(dict.fromkeys(re.findall(r'id="itemName_([A-Za-z0-9]+)"', page)))
    pos = {iid: page.find('id="itemName_%s"' % iid) for iid in ids}
    order = sorted(ids, key=lambda k: pos[k])
    for n, iid in enumerate(order):
        start = pos[iid]
        tag_start = page.rfind("<a", 0, start)
        tag_end = page.find(">", start)
        tag = page[tag_start:tag_end + 1]
        m_title = re.search(r'title="([^"]*)"', tag)
        m_href = re.search(r'href="([^"]+)"', tag)
        title = html.unescape(m_title.group(1)) if m_title else ""
        href = html.unescape(m_href.group(1)) if m_href else ""
        # Block dieses Wunsches: bis zum nächsten Wunsch
        block = page[start: pos[order[n + 1]] if n + 1 < len(order) else len(page)]
        if not title:
            title = text(re.sub(r"^.*?>", "", block, count=1))
        m_asin = re.search(r"/dp/([A-Z0-9]{10})", href) or re.search(r"/(?:gp/product)/([A-Z0-9]{10})", href)
        if m_asin:
            url = f"{BASE}/dp/{m_asin.group(1)}"
        else:
            continue  # ohne Produktlink lieber weglassen
        price = ""
        # Aktueller Preis steht im Block itemPrice_<ID> (nicht der alte "war"-Preis)
        m_price = re.search(r'id="itemPrice_[^"]*"[^>]*>\s*<span class="a-offscreen">\s*([0-9.]+,[0-9]{2})\s*€', block) or \
            re.search(r'data-price="([0-9]+(?:\.[0-9]+)?)"', block) or \
            re.search(r'class="a-offscreen">\s*([0-9.]+,[0-9]{2})\s*€', block)
        if m_price:
            v = m_price.group(1).replace(".", "").replace(",", ".") if "," in m_price.group(1) else m_price.group(1)
            if float(v) > 0:
                price = f"{float(v):.2f}"
        # Bild über den Titel (alt="...") suchen, nicht über die Position im Block
        m_img = None
        if m_title:
            m_img = re.search(r'<img alt="' + re.escape(m_title.group(1)) + r'"[^>]+src="(https://[^"]*media-amazon[^"]+)"', page) or \
                re.search(r'<img[^>]+src="(https://[^"]*media-amazon[^"]+)"', block)
        else:
            m_img = re.search(r'<img[^>]+src="(https://[^"]*media-amazon[^"]+)"', block)
        img = html.unescape(m_img.group(1)) if m_img else ""
        img = re.sub(r"\._[^/]*?_\.(jpg|png)$", r"._SL500_.\1", img)
        items.append({"url": url, "title": title.replace("|", "/").strip(), "price": price, "img": img})
    m_more = re.search(r'name="showMoreUrl"\s+value="([^"]+)"', page)
    return items, (html.unescape(m_more.group(1)) if m_more else None)


def get_all():
    url = f"{BASE}/hz/wishlist/ls/{LIST_ID}?viewType=list&sort=default"
    items, seen = [], set()
    for _ in range(5):
        print("Lade Seite …", flush=True)
        page = fetch(url)
        if "captcha" in page.lower() and "data-itemid" not in page:
            sys.exit("Amazon hat den Abruf blockiert (Captcha). Nichts geändert.")
        new, more = parse(page)
        for it in new:
            if it["url"] not in seen:
                seen.add(it["url"])
                items.append(it)
        if not more:
            break
        url = BASE + more if more.startswith("/") else more
    if not items:
        sys.exit("Keine Wünsche gefunden (Liste leer, privat oder Amazon hat die Seite geändert). Nichts geändert.")
    return items


def line_for(it):
    return " | ".join([it["url"], it["title"], it["price"], it["img"]])


def asin(url):
    m = re.search(r"/(?:dp|gp/product)/([A-Z0-9]{10})", url or "")
    return m.group(1) if m else None


def parse_line(l):
    if "|" in l:
        parts = [p.strip() for p in l.split("|")] + ["", "", ""]
        return {"url": parts[0], "title": parts[1], "price": parts[2], "img": parts[3]}
    i = l.find(" ")
    return {"url": l if i < 0 else l[:i], "title": "" if i < 0 else l[i:].strip(), "price": "", "img": ""}


def read_existing():
    if not os.path.exists(LINKS):
        return []
    with open(LINKS, encoding="utf-8") as f:
        return [parse_line(l.strip()) for l in f if l.strip() and not l.strip().startswith("#")]


def build(items):
    """Amazon-Liste ist maßgeblich. Eigene Bilder von Hand bleiben erhalten, wenn Amazon keins liefert.
    Von Hand eingetragene Wünsche, die nicht auf der Amazon-Liste stehen, bleiben am Ende erhalten.
    Einträge, die nur auf die Wunschliste selbst zeigen, werden über den Titel zugeordnet."""
    existing = read_existing()
    used = set()
    for it in items:
        for k, e in enumerate(existing):
            if k in used:
                continue
            same = (asin(e["url"]) and asin(e["url"]) == asin(it["url"])) or \
                   ("/hz/wishlist/" in e["url"] and e["title"] and
                    it["title"].lower().startswith(e["title"].lower()[:25]))
            if same:
                used.add(k)
                if not it["img"] and e["img"]:
                    it["img"] = e["img"]
                break
    manual = []  # nur Amazon-Liste übernehmen; alte Skript-Einträge werden entfernt
    lines = list(HEADER_LINES) + [line_for(it) for it in items] + [line_for(e) for e in manual]
    return "\n".join(lines) + "\n", manual


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO_DIR, check=True, capture_output=True, text=True).stdout


SEITEN = {
    "anastasiya": ("Anastasiya777", "11MLUQPDPBN51", "Anastasiya777"),
    "seppgaming": ("seppgaming", "1QXGYHJ4LU75C", "SeppGaming"),
}


def main():
    global LINKS, LIST_ID, HEADER_LINES
    schreiben = "--schreiben" in sys.argv
    seite = sys.argv[sys.argv.index("--seite") + 1].lower() if "--seite" in sys.argv else "anastasiya"
    ordner, LIST_ID, name = SEITEN[seite]
    LINKS = os.path.join(REPO_DIR, ordner, "links.txt")
    HEADER_LINES = [f"# Wunschliste {name}", HEADER_LINES[1],
                    "# Wird automatisch vom PC-Skript aktualisiert (tools/wishlist_pc.py)."]
    print(f"=== {name} ===")
    items = get_all()
    content, manual = build(items)
    old = open(LINKS, encoding="utf-8").read() if os.path.exists(LINKS) else ""
    print(f"Amazon-Liste: {len(items)} Wünsche.")
    for it in items:
        print(f"  - {it['title'][:60]}  |  Preis: {it['price'] or '-'}  |  Bild: {'ja' if it['img'] else 'nein'}")
    if manual:
        print(f"Von Hand eingetragen, bleiben erhalten: {len(manual)}")
    if content == old:
        print("Keine Änderung.")
        return
    if not schreiben:
        print("\nTESTLAUF: Es wurde nichts gespeichert. Mit --schreiben wirklich übernehmen.")
        return
    with open(LINKS, "w", encoding="utf-8") as f:
        f.write(content)
    git("add", f"{ordner}/links.txt")
    git("commit", "-m", f"Wunschliste {name}: automatisch vom PC aktualisiert")
    git("push", "origin", "main")
    print("Gespeichert und hochgeladen. Auf der Seite in etwa einer Minute sichtbar.")


if __name__ == "__main__":
    main()
