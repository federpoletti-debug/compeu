"""evroc: GPU virtual machine prices from its public pricing API.

GET https://api.billing.evroc.com/api/v1/public/pricing
The price calculator on https://evroc.com/ai-services/vms-with-gpus/ reads this list
and prints each value with a euro sign; the API itself names no currency. A GPU size is
a row of the family "GPU Instance Types" with the unit "compute_vm_hours": its
`price_per_unit` is the on-demand price of the whole VM per hour ("gn-b200.m" costs 16,
the "gn-b200.s" 8).

The API does not say how many GPUs a size has, so the collector also reads the table of
GPU resource profiles in the documentation:
GET https://docs.evroc.com/products/compute/concepts/vm-resource-profiles.md
("| gn-b200.m | 52 | 512 GB | amd64 | NVIDIA B200 | 2 | 8 TB |"). A priced size that
the table does not list is reported and left out (gn-rtx6000.s on 16 Dec 2026).

Until 30 Oct 2026 the collector read "From €8 / hour / GPU" on the campaign page
https://evroc.com/campaigns/gpu-vm/, which now redirects to the GPU VM page without a
price in its text. The GPUs run in evroc's European data centres; neither source says
which one, so the prices are recorded as one catalogue price.
"""

from __future__ import annotations

import json
import re

import requests

from ..http import TIMEOUT
from ..util import dec
from .base import Fetched, Offer

PRICES_URL = "https://api.billing.evroc.com/api/v1/public/pricing"
PROFILES_URL = "https://docs.evroc.com/products/compute/concepts/vm-resource-profiles.md"
PAGE_URL = "https://evroc.com/ai-services/vms-with-gpus/"

GPU_FAMILY = "GPU Instance Types"
VM_HOURS = "compute_vm_hours"
PROFILE_ROW = re.compile(
    r"^\|\s*(?P<sku>gn-[\w.-]+)\s*\|(?:[^|]*\|){3}\s*(?P<gpu>[^|]+?)\s*\|\s*(?P<n>\d+)\s*\|",
    re.M,
)
AMOUNT = re.compile(r"^\d+(?:\.\d+)?$")


def gpu_profiles(markdown: str) -> dict[str, dict]:
    """GPU model and number of GPUs of each GPU profile in the documentation's table."""
    return {
        m.group("sku"): {"gpu": m.group("gpu"), "gpus": int(m.group("n"))}
        for m in PROFILE_ROW.finditer(markdown)
    }


def extract_rows(prices: list[dict], profiles: dict[str, dict]) -> tuple[list[dict], list[str]]:
    """One record per priced GPU size whose GPUs the documentation gives."""
    rows, problems = [], []
    for item in prices:
        if item.get("family") != GPU_FAMILY:
            continue
        sku = str(item.get("sku", ""))
        if item.get("unit") != VM_HOURS:
            problems.append(f"{sku}: unit {item.get('unit')!r} is not VM hours")
            continue
        profile = profiles.get(sku)
        if profile is None:
            problems.append(f"{sku}: not in the documented GPU profiles, GPU count unknown")
            continue
        rows.append(
            {
                "sku": sku,
                "name": item.get("name", ""),
                "price": str(item.get("price_per_unit", "")),
                "gpu": profile["gpu"],
                "gpus": profile["gpus"],
            }
        )
    return rows, problems


class Evroc:
    provider = "evroc"
    version = 2
    method = "api"

    def fetch(self, http: requests.Session) -> Fetched:
        r = http.get(PRICES_URL, timeout=TIMEOUT)
        r.raise_for_status()
        prices = json.loads(r.text, parse_float=str)  # keep the decimals as written
        d = http.get(PROFILES_URL, timeout=TIMEOUT)
        d.raise_for_status()
        profiles = gpu_profiles(d.content.decode("utf-8", errors="replace"))
        rows, problems = extract_rows(prices, profiles)
        if not profiles:
            problems.append("no GPU profile table found in the documentation")
        return Fetched(source_url=PRICES_URL, records=rows, problems=problems)

    def parse(self, fetched: Fetched) -> list[Offer]:
        offers = []
        for rec in fetched.records:
            if not AMOUNT.match(rec["price"]) or dec(rec["price"]) <= 0 or rec["gpus"] <= 0:
                fetched.problems.append(f"{rec['sku']}: price {rec['price']!r} not read")
                continue
            offers.append(
                Offer(
                    sku=rec["sku"],
                    gpu_raw=rec["gpu"],
                    gpu_count=rec["gpus"],
                    price=dec(rec["price"]),
                    currency="EUR",  # the calculator on evroc.com prints these values in euro
                    unit="hour",
                    region="catalogue",
                )
            )
        return offers
