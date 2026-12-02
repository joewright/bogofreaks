import asyncio
import datetime
import json
import os
import random
import re

import requests

from config import STORES

PUBLIX_API = "https://services.publix.com/api/v4/savings"
UA_API = "https://www.useragents.me/api"
FALLBACK_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def random_user_agent():
    """Pick a common desktop UA from useragents.me, weighted by real-world frequency."""
    try:
        r = requests.get(UA_API, timeout=10)
        r.raise_for_status()
        data = r.json()["response"]["common"]["desktop"]["data"]
        pool = [d for d in data if d.get("browser") and d.get("useragent")]
        return random.choices(
            [d["useragent"] for d in pool],
            weights=[d.get("frequency") or 1 for d in pool],
        )[0]
    except (requests.RequestException, KeyError, TypeError, ValueError, IndexError):
        return FALLBACK_UA


def fetch(store, user_agent):
    params = {
        "page": 1,
        "pageSize": 0,
        "languageID": 1,
        "isWeb": "true",
        "getSavingType": "WeeklyAd",
        "includePersonalizedDeals": "false",
    }
    headers = {
        "publixstore": str(store),
        "User-Agent": user_agent,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.publix.com/",
    }
    r = requests.get(PUBLIX_API, params=params, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json().get("Savings", [])


BOGO_RE = re.compile(r"\b(buy\s*1\s*get\s*1|bogo)\b", re.IGNORECASE)


def is_bogo(item):
    return any(
        BOGO_RE.search(str(item.get(k) or ""))
        for k in ("savings", "additionalDealInfo", "title")
    )


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(s or ""))).strip()


def normalize(item):
    return {
        "id": str(item.get("id") or item.get("dcId") or ""),
        "name": clean(item.get("title")),
        "brand": clean(item.get("brand")),
        "description": clean(item.get("description")),
        "deal": clean(item.get("savings")),
        "details": clean(item.get("additionalDealInfo")),
        "category": clean((item.get("categories") or ["Other"])[0]),
        "valid_from": item.get("wa_startDateFormatted"),
        "valid_to": item.get("wa_endDateFormatted"),
        "image_url": item.get("imageUrl"),
    }


def scrape_store(store, user_agent):
    deals = sorted(
        (normalize(i) for i in fetch(store, user_agent) if is_bogo(i)),
        key=lambda d: (d["category"].lower(), d["name"].lower()),
    )
    out = f"data/deals-{store}.json"
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(
            {
                "store": store,
                "scraped_at": datetime.datetime.now().isoformat(timespec="seconds"),
                "count": len(deals),
                "deals": deals,
            },
            f,
            indent=2,
        )
    os.replace(tmp, out)
    print(f"store {store}: {len(deals)} BOGO deals -> {out}")


async def scrape_store_delayed(store, user_agent):
    await asyncio.sleep(random.uniform(2, 5))
    await asyncio.to_thread(scrape_store, store, user_agent)


async def main():
    os.makedirs("data", exist_ok=True)
    user_agent = await asyncio.to_thread(random_user_agent)

    async with asyncio.TaskGroup() as tasks:
        for store in STORES:
            tasks.create_task(scrape_store_delayed(store, user_agent))


if __name__ == "__main__":
    asyncio.run(main())
