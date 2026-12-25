#!/usr/bin/env python3
"""Build self-contained index.html with featured card images embedded.

Run with `--sync-collx` to pull the latest listings from https://collx.app/Skrilla242
before building (falls back to the local curated cards if offline or unavailable).
"""
import argparse
import base64
import datetime
import html as html_lib
import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
COLLX_URL = "https://collx.app/Skrilla242"

FALLBACK_CARDS = [
    {
        "id": "topps-brady",
        "file": "topps-brady.jpg",
        "brand": "Topps",
        "sport": "Football",
        "set": "2026 Topps Flagship — Greats of the Game Crackle",
        "number": "#GOTG-1",
        "player": "Tom Brady",
        "grade": "Mint",
        "era": "Modern",
        "price": "$4.00",
        "url": COLLX_URL,
    },
    {
        "id": "bowman-wood",
        "file": "bowman-wood.jpg",
        "brand": "Bowman",
        "sport": "Baseball",
        "set": "2024 Bowman Mega Box Chrome Prospects",
        "number": "#91",
        "player": "James Wood",
        "grade": "PSA 10",
        "era": "Modern",
        "price": "$80.00",
        "url": COLLX_URL,
    },
    {
        "id": "upperdeck-jordan",
        "file": "upperdeck-jordan.jpg",
        "brand": "Upper Deck",
        "sport": "Basketball",
        "set": "1992-93 Upper Deck",
        "number": "#506",
        "player": "Michael Jordan",
        "grade": "PSA 7",
        "era": "Early '90s",
        "price": "$55.00",
        "url": COLLX_URL,
    },
    {
        "id": "topps-jagr",
        "file": "topps-jagr.jpg",
        "brand": "Topps",
        "sport": "Hockey",
        "set": "1991-92 Topps",
        "number": "#40",
        "player": "Jaromir Jagr",
        "grade": "PSA 9",
        "era": "Early '90s",
        "price": "$30.00",
        "url": COLLX_URL,
    },
    {
        "id": "topps-teixeira",
        "file": "topps-teixeira.jpg",
        "brand": "Topps",
        "sport": "Baseball",
        "set": "2025 Topps Allen & Ginter — Relics",
        "number": "#AGR-MTE",
        "player": "Mark Teixeira",
        "grade": "Mint",
        "era": "Modern",
        "price": "$7.00",
        "url": COLLX_URL,
    },
    {
        "id": "bowman-knueppel",
        "file": "bowman-knueppel.jpg",
        "brand": "Bowman",
        "sport": "Basketball",
        "set": "2025 Bowman Chrome Rockstar Rookies Refractor",
        "number": "#RR-4",
        "player": "Kon Knueppel",
        "grade": "PSA 8",
        "era": "Modern",
        "price": "$80.00",
        "url": COLLX_URL,
    },
    {
        "id": "upperdeck-bobrovsky",
        "file": "upperdeck-bobrovsky.jpg",
        "brand": "Upper Deck",
        "sport": "Hockey",
        "set": "2024-25 Upper Deck — Young Guns Renewed Exclusives",
        "number": "#YGR-37",
        "player": "Sergei Bobrovsky",
        "grade": "Mint",
        "era": "Modern",
        "price": "$34.00",
        "url": COLLX_URL,
    },
    {
        "id": "topps-luka",
        "file": "topps-luka.jpg",
        "brand": "Topps",
        "sport": "Basketball",
        "set": "Topps — Scan & Slam",
        "number": "#SLAM-18",
        "player": "Luka Dončić",
        "grade": "Raw",
        "era": "Modern",
        "price": "$7.00",
        "url": COLLX_URL,
    },
]

PLAYER_SPORTS = {
    "tom brady": "Football",
    "patrick mahomes": "Football",
    "ladd mcconkey": "Football",
    "mark teixeira": "Baseball",
    "nick kurtz": "Baseball",
    "james wood": "Baseball",
    "jac caglianone": "Baseball",
    "yoshinobu yamamoto": "Baseball",
    "shohei ohtani": "Baseball",
    "aaron judge": "Baseball",
    "randy johnson": "Baseball",
    "michael jordan": "Basketball",
    "kareem abdul-jabbar": "Basketball",
    "luka dončić": "Basketball",
    "luka doncic": "Basketball",
    "kon knueppel": "Basketball",
    "santi aldama": "Basketball",
    "cameron carr": "Basketball",
    "darryn peterson": "Basketball",
    "darius acuff": "Basketball",
    "christian anderson": "Basketball",
    "jaromir jagr": "Hockey",
    "sergei bobrovsky": "Hockey",
    "devin kaplan": "Hockey",
    "michael misa": "Hockey",
}


def detect_brand(set_name: str) -> str:
    low = set_name.lower()
    if "bowman" in low:
        return "Bowman"
    if "upper deck" in low or low.startswith("2025-26 sp") or " sp " in f" {low} " or "young guns" in low:
        return "Upper Deck"
    if "topps" in low:
        return "Topps"
    return "Other"


def detect_sport(set_name: str, player: str) -> str:
    low_set = set_name.lower()
    low_player = player.lower()
    if "football" in low_set or "nfl" in low_set:
        return "Football"
    if "basketball" in low_set or "nba" in low_set or "slam" in low_set or re.search(r"20\d{2}-\d{2}\s+topps\s+flagship", low_set):
        return "Basketball"
    if "hockey" in low_set or "nhl" in low_set or "young guns" in low_set or "future watch" in low_set or "sp authentic" in low_set:
        return "Hockey"
    if "baseball" in low_set or "mlb" in low_set or "allen & ginter" in low_set or "prospects" in low_set:
        return "Baseball"
    for name, sport in PLAYER_SPORTS.items():
        if name in low_player:
            return sport
    return "Baseball"


def detect_era(set_name: str) -> str:
    m = re.search(r"\b(19\d{2})\b", set_name)
    if m and int(m.group(1)) < 1996:
        return "Early '90s"
    return "Modern"


def fetch_url(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; SkrillaKardsBot/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def sync_collx_cards(max_cards: int = 16) -> list[dict]:
    page = fetch_url(COLLX_URL).decode("utf-8", "ignore")
    blocks = re.findall(
        r'<a\s+href="(/Skrilla242/[^"]+)"[^>]*class="block"[^>]*>(.*?)</a>',
        page,
        re.S,
    )
    parsed = []
    seen_ids = set()
    for href, body in blocks:
        img_m = re.search(r'<img[^>]+src="(https://media\.cdn\.collx\.app/pi/[^"]+)"', body)
        set_m = re.search(r"<h5[^>]*>(.*?)</h5>", body, re.S)
        title_m = re.search(r"<h4[^>]*>(.*?)</h4>", body, re.S)
        if not (img_m and set_m and title_m):
            continue
        img_url = html_lib.unescape(img_m.group(1)).strip()
        set_name = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", "", set_m.group(1)))).strip()
        raw_title = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", "", title_m.group(1)))).strip()

        num_m = re.match(r"^(#\S+)\s+(.+)$", raw_title)
        if num_m:
            number, player = num_m.group(1), num_m.group(2)
        else:
            number, player = "", raw_title
        if player.isupper():
            player = player.title()

        brand = detect_brand(set_name)
        if brand not in ("Topps", "Bowman", "Upper Deck"):
            continue

        prices = re.findall(r"\$\d+(?:\.\d{2})?", body)
        price = prices[-1] if prices else ""
        grade_m = re.search(r'<span[^>]*class="[^"]*tag-badge[^"]*"[^>]*>(.*?)</span>', body, re.S)
        grade = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", "", grade_m.group(1)))).strip() if grade_m else "Raw"
        if grade == "RAW":
            grade = "Raw"

        card_id = re.sub(r"[^a-z0-9]+", "-", f"{brand}-{player}-{number}".lower()).strip("-")
        if card_id in seen_ids:
            continue
        seen_ids.add(card_id)

        parsed.append({
            "id": card_id,
            "img_url": img_url,
            "brand": brand,
            "sport": detect_sport(set_name, player),
            "set": set_name.replace(" - ", " — "),
            "number": number,
            "player": player,
            "grade": grade,
            "era": detect_era(set_name),
            "price": price,
            "url": f"https://collx.app{href}",
        })
        if len(parsed) >= max_cards:
            break

    cards = []
    for item in parsed:
        try:
            img_bytes = fetch_url(item["img_url"], timeout=15)
            data_uri = "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode("ascii")
            card = {k: v for k, v in item.items() if k != "img_url"}
            card["src"] = data_uri
            cards.append(card)
        except Exception:
            continue
    return cards


def load_fallback_cards() -> list[dict]:
    cards = []
    for item in FALLBACK_CARDS:
        img_bytes = (ROOT / "images" / item["file"]).read_bytes()
        data_uri = "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode("ascii")
        card = {k: v for k, v in item.items() if k != "file"}
        card["src"] = data_uri
        cards.append(card)
    return cards


def format_modified_date() -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    return f"{now.strftime('%B')} {now.day}, {now.year}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync-collx", action="store_true", help="Pull live card listings from CollX before building")
    args = parser.parse_args()

    cards = []
    if args.sync_collx:
        try:
            cards = sync_collx_cards(max_cards=24)
            print(f"Synced {len(cards)} live cards from {COLLX_URL}")
        except Exception as exc:
            print(f"CollX sync skipped ({exc}); using local fallback cards")

    if len(cards) < 6:
        cards = load_fallback_cards()
        print(f"Loaded {len(cards)} local fallback cards")

    modified_date = format_modified_date()
    logo_bytes = (ROOT / "images" / "logo.png").read_bytes()
    logo_uri = "data:image/png;base64," + base64.b64encode(logo_bytes).decode("ascii")
    html = (ROOT / "src" / "index.html").read_text(encoding="utf-8")
    out = html.replace("/*__CARDS__*/[]", json.dumps(cards, ensure_ascii=False))
    out = out.replace("__LAST_MODIFIED__", modified_date)
    out = out.replace("__LOGO_SRC__", logo_uri)
    (ROOT / "index.html").write_text(out, encoding="utf-8")
    print(f"Built index.html with {len(cards)} embedded card images ({len(out):,} bytes), last modified {modified_date}")


if __name__ == "__main__":
    main()
