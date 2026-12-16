"""STACKIT: GPU server prices from the public price API behind its price calculator.

GET https://pim.api.stackit.cloud/v1/skus
The calculator on https://calculator.stackit.cloud/computing reads this list; the same
prices are printed in the PDF price list linked from https://stackit.com/en/prices/cloud
("GPU Server-n3.14d.g1-EU01 ... per hour 8.04134722222 €"). A GPU server is an entry of
the category "Compute Engine GPU" with the unit "Hours"; `price` is the hourly price of
the whole VM, net of VAT, `currency` is "€", and `attributes.flavor` names the flavour.

The flavour name gives the number of GPUs (n3.28d.g2: two GPUs) and its generation
gives the model. STACKIT's documentation of machine types,
https://docs.stackit.cloud/products/compute-engine/server/basics/machine-types/, says
the first generation of NVIDIA types (n1) uses NVIDIA A100 80 GB, the second (n2) NVIDIA
L40S 48 GB and the third (n3) NVIDIA H100. It lists n3.104d.g8 as eight H100 HGX; the
GPU comparison page lists n3.14d.g1 to n3.56d.g4 as H100 NVL, so the variant is not
recorded. A flavour of another generation is reported and left out until its GPU is
documented. Region eu01 is in Germany.
"""

from __future__ import annotations

import json
import re

import requests

from ..http import TIMEOUT
from ..util import dec
from .base import Fetched, Offer

URL = "https://pim.api.stackit.cloud/v1/skus"
CATEGORY = "Compute Engine GPU"

# flavour generation -> GPU, from STACKIT's documentation of machine types
GENERATIONS = {"n1": "NVIDIA A100 80GB", "n2": "NVIDIA L40S", "n3": "NVIDIA H100"}
REGIONS = {"eu01": "DE"}
FLAVOR = re.compile(r"^(?P<gen>n\d+)\.\d+d\.g(?P<n>\d+)$")
AMOUNT = re.compile(r"^\d+(?:\.\d+)?$")


def extract_rows(services: list[dict]) -> list[dict]:
    """The GPU server entries, with the fields that carry the price, as written."""
    rows = []
    for s in services:
        if s.get("category") != CATEGORY:
            continue
        attrs = s.get("attributes") or {}
        rows.append(
            {
                "name": s.get("name", ""),
                "flavor": attrs.get("flavor") or "",
                "region": s.get("region", ""),
                "price": str(s.get("price", "")),
                "currency": s.get("currency", ""),
                "unit": s.get("unit", ""),
                "deprecated": s.get("deprecated", ""),
                "state": s.get("maturityModelState", ""),
            }
        )
    return rows


class Stackit:
    provider = "stackit"
    version = 1
    method = "api"

    def fetch(self, http: requests.Session) -> Fetched:
        r = http.get(URL, timeout=TIMEOUT)
        r.raise_for_status()
        data = json.loads(r.text, parse_float=str)
        return Fetched(
            source_url=URL,
            records=extract_rows(data.get("services") or []),
            source_version=data.get("lastUpdatedAt"),
        )

    def parse(self, fetched: Fetched) -> list[Offer]:
        offers = []
        for rec in fetched.records:
            where = rec["name"] or rec["flavor"]
            if rec["deprecated"] != "No" or rec["state"] != "ga":
                continue  # withdrawn or not yet generally available
            m = FLAVOR.match(rec["flavor"])
            if not m or m.group("gen") not in GENERATIONS:
                fetched.problems.append(f"{where}: GPU of flavour {rec['flavor']!r} not documented")
                continue
            if rec["region"] not in REGIONS:
                fetched.problems.append(f"{where}: region {rec['region']!r} not placed")
                continue
            if rec["currency"] != "€" or rec["unit"] != "Hours":
                fetched.problems.append(f"{where}: {rec['currency']!r} per {rec['unit']!r}")
                continue
            if not AMOUNT.match(rec["price"]) or dec(rec["price"]) <= 0:
                fetched.problems.append(f"{where}: price {rec['price']!r} not read")
                continue
            offers.append(
                Offer(
                    sku=rec["flavor"],
                    gpu_raw=GENERATIONS[m.group("gen")],
                    gpu_count=int(m.group("n")),
                    price=dec(rec["price"]),
                    currency="EUR",
                    unit="hour",
                    region=rec["region"],
                    country=REGIONS[rec["region"]],
                )
            )
        return offers
