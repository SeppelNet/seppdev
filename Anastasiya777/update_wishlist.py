"""Liest die öffentliche Amazon-Wunschliste von Anastasiya777 und schreibt wishlist.json.

Läuft per GitHub-Automatik (.github/workflows/wishlist.yml). Blockt Amazon den Abruf
(Captcha) oder kommt keine Liste zurück, bleibt die alte wishlist.json unverändert und
der Lauf endet mit Fehler, damit GitHub eine Mail schickt.
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

LIST_ID = "11MLUQPDPBN51"
LIST_NAME = "Wunschliste"
BASE = "https://www.amazon.de"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wishlist.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "de-DE,de;q=0.9",
}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def parse(page):
    items = []
    # Jeder Wunsch ist ein <li ... data-itemid="..."> bis zum nächsten.
    blocks = re.split(r'(?=<li[^>]+data-itemid=")', page)
    for b in blocks:
        m_id = re.match(r'<li[^>]+data-itemid="([^"]+)"', b)
        if not m_id:
            continue
        iid = m_id.group(1)
        m_name = re.search(r'id="itemName_%s"[^>]*?(?:title="([^"]*)")?[^>]*>(.*?)</a>' % re.escape(iid), b, re.S)
        if not m_name:
            continue
        title = html.unescape(m_name.group(1) or "") or text(m_name.group(2))
        m_href = re.search(r'id="itemName_%s"[^>]*href="([^"]+)"' % re.escape(iid), b) or \
            re.search(r'href="([^"]+)"[^>]*id="itemName_%s"' % re.escape(iid), b)
        href = html.unescape(m_href.group(1)) if m_href else ""
        m_asin = re.search(r"/dp/([A-Z0-9]{10})", href) or re.search(r'ASIN:([A-Z0-9]{10})', b)
        url = f"{BASE}/dp/{m_asin.group(1)}" if m_asin else (BASE + href.split("?")[0] if href.startswith("/") else f"{BASE}/hz/wishlist/ls/{LIST_ID}")
        price = None
        m_price = re.search(r'data-price="([0-9.]+)"', b)
        if m_price:
            try:
                v = float(m_price.group(1))
                price = v if v > 0 else None
            except ValueError:
                pass
        m_img = re.search(r'id="itemImage_%s".*?<img[^>]+src="([^"]+)"' % re.escape(iid), b, re.S)
        img = html.unescape(m_img.group(1)) if m_img else ""
        if img and not img.startswith("https://"):
            img = ""
        img = re.sub(r"\._[^/]*?_\.(jpg|png)$", r"._SL500_.\1", img)
        m_note = re.search(r'id="itemComment_%s"[^>]*>(.*?)</span>' % re.escape(iid), b, re.S)
        note = text(m_note.group(1)) if m_note else ""
        item = {"list": LIST_NAME, "title": title, "url": url}
        if price is not None:
            item["price"] = price
        if img:
            item["img"] = img
        if note:
            item["note"] = note
        items.append(item)
    # Weitere Seiten (Amazon lädt große Listen nach)
    m_more = re.search(r'name="showMoreUrl"\s+value="([^"]+)"', page)
    return items, (html.unescape(m_more.group(1)) if m_more else None)


def main():
    url = f"{BASE}/hz/wishlist/ls/{LIST_ID}?viewType=list&sort=default"
    items, seen = [], set()
    for _ in range(10):
        page = fetch(url)
        if "captcha" in page.lower() and "data-itemid" not in page:
            print("Amazon hat den Abruf blockiert (Captcha). wishlist.json bleibt unverändert.")
            sys.exit(1)
        new, more = parse(page)
        for it in new:
            if it["url"] not in seen:
                seen.add(it["url"])
                items.append(it)
        if not more:
            break
        url = BASE + more if more.startswith("/") else more
    if not items:
        print("Keine Wünsche gefunden (Liste leer, privat oder Seite verändert). wishlist.json bleibt unverändert.")
        sys.exit(1)

    old = None
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    if old and old.get("items") == items:
        print(f"Keine Änderung ({len(items)} Wünsche).")
        return
    data = {"updated": datetime.date.today().isoformat(), "items": items}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"wishlist.json geschrieben: {len(items)} Wünsche.")


if __name__ == "__main__":
    main()
