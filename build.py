import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from config import STORES

ROOT = Path(__file__).parent
env = Environment(
    loader=FileSystemLoader(ROOT / "templates"),
    autoescape=select_autoescape(["html", "j2"]),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)


def main():
    pages = [{"store": s, "file": f} for s, f in STORES.items()]
    (ROOT / "site").mkdir(exist_ok=True)
    # there's a store with 215 deals, one with 217, and another with 221.
    # list which stores have deals that others do not
    known_deals_by_store = {}
    for store, filename in STORES.items():
        if store not in ["1825", "1647"]:
            continue
        src = ROOT / "data" / f"deals-{store}.json"
        if not src.exists():
            continue
        data = json.loads(src.read_text())
        known_deals_by_store[store] = [
            item.get("name") for item in data.get("deals", [])
        ]

    unique_deals_by_store = {}
    for store, deals in known_deals_by_store.items():
        other_deals = [
            d for s, ds in known_deals_by_store.items() if s != store for d in ds
        ]
        unique_deals_by_store[store] = [d for d in deals if d not in other_deals]

    for store, filename in STORES.items():
        src = ROOT / "data" / f"deals-{store}.json"
        if not src.exists():
            print(f"skip {filename}: {src.relative_to(ROOT)} missing (run scrape.py)")
            continue
        data = json.loads(src.read_text())
        html = env.get_template("index.html.j2").render(
            **data,
            pages=pages,
            current=filename,
            unique_deals=unique_deals_by_store.get(store, []),
        )
        out = ROOT / "site" / filename
        out.write_text(html, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
