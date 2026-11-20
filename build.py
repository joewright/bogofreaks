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
    for store, filename in STORES.items():
        src = ROOT / "data" / f"deals-{store}.json"
        if not src.exists():
            print(f"skip {filename}: {src.relative_to(ROOT)} missing (run scrape.py)")
            continue
        data = json.loads(src.read_text())
        html = env.get_template("index.html.j2").render(
            **data, pages=pages, current=filename
        )
        out = ROOT / "site" / filename
        out.write_text(html, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
