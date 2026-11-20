import argparse
import os

from neocities import Neocities, sha1

SITE_DIR, BATCH = "site", 20


def local_files():
    out = {}
    for root, _, names in os.walk(SITE_DIR):
        for n in names:
            if n.startswith("."):
                continue
            full = os.path.join(root, n)
            out[os.path.relpath(full, SITE_DIR).replace(os.sep, "/")] = full
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--delete", action="store_true", help="remove remote files missing locally"
    )
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    nc = Neocities()
    remote, local = nc.list(), local_files()
    changed = [(p, f) for p, f in local.items() if remote.get(p) != sha1(f)]
    stale = [p for p in remote if p not in local] if a.delete else []

    for p, _ in changed:
        print(f"  up    {p}")
    for p in stale:
        print(f"  del   {p}")
    if a.dry_run or not (changed or stale):
        print("nothing to do" if not (changed or stale) else "(dry run)")
        return

    for i in range(0, len(changed), BATCH):
        nc.upload(changed[i : i + BATCH])
    if stale:
        nc.delete(stale)


if __name__ == "__main__":
    main()
