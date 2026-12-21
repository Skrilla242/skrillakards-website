#!/usr/bin/env python3
"""Build self-contained index.html with all featured card images embedded."""
import base64
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent

CARDS_META = [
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
    },
]


def main() -> None:
    cards = []
    for item in CARDS_META:
        img_bytes = (ROOT / "images" / item["file"]).read_bytes()
        data_uri = "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode("ascii")
        card = {k: v for k, v in item.items() if k != "file"}
        card["src"] = data_uri
        cards.append(card)

    html = (ROOT / "src" / "index.html").read_text(encoding="utf-8")
    out = html.replace("/*__CARDS__*/[]", json.dumps(cards, ensure_ascii=False))
    (ROOT / "index.html").write_text(out, encoding="utf-8")
    print(f"Built index.html with {len(cards)} embedded card images ({len(out):,} bytes)")


if __name__ == "__main__":
    main()
