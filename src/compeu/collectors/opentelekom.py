"""Open Telekom Cloud (T Cloud Public): GPU flavour prices from its public price API.

GET https://calculator.otc-service.com/en/open-telekom-price-api/?serviceName=gpu
The API answers in JSON: `response.result.gpu` is a list of price entries, one per
flavour, operating system and region. An entry of the product category "GPU
accelerated" is the on-demand price of the whole VM per hour ("unit": "h"), with the
amount written as "5.220000 EUR". Its `additionalText` gives the GPUs ("1 x H100",
"4 x H100 NVL", "2 x A100 GPU"); a fraction of a card ("1/6 x A40 GPU") is left out.
Only the "Open Linux" entries are read: the other operating systems add a licence.
The answer is paged (500 entries a page); the collector follows the pages until it has
`stats.count` entries.

Regions: eu-de (Magdeburg and Biere, Germany) and eu-nl (Amsterdam, Netherlands).
"""

from __future__ import annotations

import json
import re

import requests

from ..http import TIMEOUT
from ..util import dec
from .base import Fetched, Offer

URL = "https://calculator.otc-service.com/en/open-telekom-price-api/"
PARAMS = {"serviceName": "gpu"}
MAX_PAGES = 10

CATEGORY = "GPU accelerated"
OS = "Open Linux"
REGIONS = {"eu-de": "DE", "eu-nl": "NL"}
GPUS = re.compile(r"^(?P<n>\d+) x (?P<gpu>[A-Za-z0-9 ]+?)(?: GPU)?$")
PRICE = re.compile(r"^(?P<amount>\d+(?:\.\d+)?) (?P<currency>[A-Z]{3})$")


def extract_rows(entries: list[dict]) -> list[dict]:
    """The GPU VM entries for the base Linux image, with the fields that carry the price."""
    return [
        {
            "id": e.get("id", ""),
            "flavor": e.get("opiFlavour", ""),
            "region": e.get("region", ""),
            "gpus": e.get("additionalText", ""),
            "price": e.get("priceAmount", ""),
            "currency": e.get("currency", ""),
            "unit": e.get("unit", ""),
        }
        for e in entries
        if e.get("productCategory") == CATEGORY and e.get("osUnit") == OS
    ]


class OpenTelekomCloud:
    provider = "open-telekom-cloud"
    version = 1
    method = "api"

    def fetch(self, http: requests.Session) -> Fetched:
        entries: list[dict] = []
        total = None
        for _ in range(MAX_PAGES):
            r = http.get(URL, params={**PARAMS, "limitFrom": len(entries)}, timeout=TIMEOUT)
            r.raise_for_status()
            resp = json.loads(r.text)["response"]
            page = (resp.get("result") or {}).get("gpu") or []
            total = (resp.get("stats") or {}).get("count", 0)
            entries += page
            if not page or len(entries) >= total:
                break
        problems = []
        if total is not None and len(entries) < total:
            problems.append(f"read {len(entries)} of {total} price entries")
        return Fetched(
            source_url=URL + "?serviceName=gpu", records=extract_rows(entries), problems=problems
        )

    def parse(self, fetched: Fetched) -> list[Offer]:
        offers = []
        for rec in fetched.records:
            where = f"{rec['region']} {rec['flavor']}"
            if "/" in rec["gpus"].split(" x ")[0]:
                continue  # a fraction of a card
            gpus = GPUS.match(rec["gpus"])
            price = PRICE.match(rec["price"])
            if not gpus:
                fetched.problems.append(f"{where}: GPUs {rec['gpus']!r} not read")
                continue
            if rec["region"] not in REGIONS:
                fetched.problems.append(f"{where}: region not placed")
                continue
            if not price or price.group("currency") != rec["currency"] or rec["unit"] != "h":
                fetched.problems.append(f"{where}: price {rec['price']!r} per {rec['unit']!r}")
                continue
            amount = dec(price.group("amount"))
            if amount <= 0 or int(gpus.group("n")) <= 0:
                fetched.problems.append(f"{where}: price {rec['price']!r} not read")
                continue
            offers.append(
                Offer(
                    sku=rec["flavor"],
                    gpu_raw=f"NVIDIA {gpus.group('gpu')}",
                    gpu_count=int(gpus.group("n")),
                    price=amount,
                    currency=price.group("currency"),
                    unit="hour",
                    region=rec["region"],
                    country=REGIONS[rec["region"]],
                )
            )
        return offers
