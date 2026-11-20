import os
import sys
from urllib.parse import quote

import requests

from neocities import Neocities, sha1

SITE_DIR = "site"


def main():
    nc = Neocities()
    base = f"https://{nc.sitename()}.neocities.org"
    for path, remote_hash in sorted(nc.list().items()):
        local = os.path.join(SITE_DIR, path)
        if os.path.exists(local) and sha1(local) == remote_hash:
            print(f"  same  {path}")
            continue
        r = requests.get(f"{base}/{quote(path)}", timeout=60)
        r.raise_for_status()
        os.makedirs(os.path.dirname(local) or ".", exist_ok=True)
        with open(local, "wb") as f:
            f.write(r.content)
        print(f"  pull  {path}")


if __name__ == "__main__":
    sys.exit(main())
