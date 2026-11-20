import hashlib
import os
from contextlib import ExitStack

import requests

API = "https://neocities.org/api"


class Neocities:
    def __init__(self, api_key=None):
        key = api_key or os.environ["NEOCITIES_API_KEY"]
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {key}"

    def _call(self, method, ep, **kw):
        r = self.s.request(method, f"{API}/{ep}", timeout=60, **kw)
        data = r.json()
        if data.get("result") != "success":
            raise RuntimeError(f"Neocities {ep} failed: {data}")
        return data

    def sitename(self):
        return self._call("GET", "info")["info"]["sitename"]

    def list(self):
        """{path: sha1} for every remote file (directories excluded)."""
        files = self._call("GET", "list")["files"]
        return {f["path"]: f["sha1_hash"] for f in files if not f["is_directory"]}

    def upload(self, pairs):
        """pairs: [(remote_path, local_path)]"""
        with ExitStack() as stack:
            files = [
                (remote, stack.enter_context(open(local, "rb")))
                for remote, local in pairs
            ]
            self._call("POST", "upload", files=files)

    def delete(self, paths):
        self._call("POST", "delete", data={"filenames[]": paths})


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()
