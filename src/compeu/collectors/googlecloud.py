"""Google Cloud: GPU machine prices from the Cloud Billing Catalog API.

GET https://cloudbilling.googleapis.com/v1/services/6F81-5844-456A/skus?key=<API key>
(Compute Engine, paged with `pageToken`, prices in USD like AWS and Azure, so that the
ECB rate converts them). The key is a free API key restricted to the Cloud Billing API,
read from the environment variable GOOGLE_API_KEY (a GitHub secret).

Google bills each GPU, each vCPU and each GB of memory of a machine separately, on
predefined machine types ("Each vCPU and each GB of memory on Compute Engine is billed
separately rather than as part of a single machine type",
https://cloud.google.com/compute/gpus-pricing). The price of a machine is therefore
GPUs x GPU price + vCPUs x core price + GB x memory price, with the shape of each
machine type taken from https://cloud.google.com/compute/docs/accelerator-optimized-machines
(a3-highgpu-1g: 1 H100, 26 vCPUs, 234 GB). A4 (B200) is sold per "gpu slice" with the
vCPUs and memory included: there are no separate A4 core or memory SKUs.

A SKU is matched on its description, "<name> running in <place>", and its region
(`serviceRegions`). A machine is priced only in the regions where the official GPU
availability page lists its family
(https://cloud.google.com/compute/docs/gpus/gpu-regions-zones, checked 19 Dec 2026),
and only when all its parts have an on-demand price there.
"""

from __future__ import annotations

import os
import re
from decimal import Decimal

import requests

from .. import registry
from ..http import TIMEOUT
from .base import Fetched, Offer

URL = "https://cloudbilling.googleapis.com/v1/services/6F81-5844-456A/skus"
SOURCE = "https://cloud.google.com/compute/gpus-pricing"
KEY_ENV = "GOOGLE_API_KEY"
MAX_PAGES = 40

# machine type -> (family, GPU SKU name, core SKU name, memory SKU name, vCPUs, GB, GPUs,
# GPU name). Core and memory None: the GPU SKU is a slice that includes them.
H100, A100_40, A100_80 = (
    "Nvidia H100 80GB GPU",
    "Nvidia Tesla A100 GPU",
    "Nvidia Tesla A100 80GB GPU",
)
MACHINES: dict[str, tuple] = {
    "a3-highgpu-1g": (
        "A3 High",
        H100,
        "A3 Instance Core",
        "A3 Instance Ram",
        26,
        234,
        1,
        "NVIDIA H100 80GB",
    ),
    "a3-highgpu-2g": (
        "A3 High",
        H100,
        "A3 Instance Core",
        "A3 Instance Ram",
        52,
        468,
        2,
        "NVIDIA H100 80GB",
    ),
    "a3-highgpu-4g": (
        "A3 High",
        H100,
        "A3 Instance Core",
        "A3 Instance Ram",
        104,
        936,
        4,
        "NVIDIA H100 80GB",
    ),
    "a3-highgpu-8g": (
        "A3 High",
        H100,
        "A3 Instance Core",
        "A3 Instance Ram",
        208,
        1872,
        8,
        "NVIDIA H100 80GB",
    ),
    "a3-ultragpu-8g": (
        "A3 Ultra",
        "H200 141GB GPU",
        "A3Ultra Instance Core",
        "A3Ultra Instance Ram",
        224,
        2952,
        8,
        "NVIDIA H200 141GB",
    ),
    "a2-highgpu-1g": (
        "A2",
        A100_40,
        "A2 Instance Core",
        "A2 Instance Ram",
        12,
        85,
        1,
        "NVIDIA A100 40GB",
    ),
    "a2-highgpu-2g": (
        "A2",
        A100_40,
        "A2 Instance Core",
        "A2 Instance Ram",
        24,
        170,
        2,
        "NVIDIA A100 40GB",
    ),
    "a2-highgpu-4g": (
        "A2",
        A100_40,
        "A2 Instance Core",
        "A2 Instance Ram",
        48,
        340,
        4,
        "NVIDIA A100 40GB",
    ),
    "a2-highgpu-8g": (
        "A2",
        A100_40,
        "A2 Instance Core",
        "A2 Instance Ram",
        96,
        680,
        8,
        "NVIDIA A100 40GB",
    ),
    "a2-megagpu-16g": (
        "A2",
        A100_40,
        "A2 Instance Core",
        "A2 Instance Ram",
        96,
        1360,
        16,
        "NVIDIA A100 40GB",
    ),
    "a2-ultragpu-1g": (
        "A2",
        A100_80,
        "A2 Instance Core",
        "A2 Instance Ram",
        12,
        170,
        1,
        "NVIDIA A100 80GB",
    ),
    "a2-ultragpu-2g": (
        "A2",
        A100_80,
        "A2 Instance Core",
        "A2 Instance Ram",
        24,
        340,
        2,
        "NVIDIA A100 80GB",
    ),
    "a2-ultragpu-4g": (
        "A2",
        A100_80,
        "A2 Instance Core",
        "A2 Instance Ram",
        48,
        680,
        4,
        "NVIDIA A100 80GB",
    ),
    "a2-ultragpu-8g": (
        "A2",
        A100_80,
        "A2 Instance Core",
        "A2 Instance Ram",
        96,
        1360,
        8,
        "NVIDIA A100 80GB",
    ),
    "g2-standard-4": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        4,
        16,
        1,
        "NVIDIA L4",
    ),
    "g2-standard-8": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        8,
        32,
        1,
        "NVIDIA L4",
    ),
    "g2-standard-12": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        12,
        48,
        1,
        "NVIDIA L4",
    ),
    "g2-standard-16": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        16,
        64,
        1,
        "NVIDIA L4",
    ),
    "g2-standard-24": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        24,
        96,
        2,
        "NVIDIA L4",
    ),
    "g2-standard-32": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        32,
        128,
        1,
        "NVIDIA L4",
    ),
    "g2-standard-48": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        48,
        192,
        4,
        "NVIDIA L4",
    ),
    "g2-standard-96": (
        "G2",
        "Nvidia L4 GPU",
        "G2 Instance Core",
        "G2 Instance Ram",
        96,
        384,
        8,
        "NVIDIA L4",
    ),
    "a4-highgpu-8g": (
        "A4",
        "A4 Nvidia B200 (1 gpu slice)",
        None,
        None,
        224,
        3968,
        8,
        "NVIDIA B200",
    ),
}
# family -> European regions where the availability page lists it (19 Dec 2026)
AVAILABLE = {
    "A3 High": {"europe-west1", "europe-west2", "europe-west3", "europe-west4", "europe-west9"},
    "A3 Ultra": {"europe-west1", "europe-west4"},
    "A2": {"europe-west4"},
    "G2": {"europe-west1", "europe-west2", "europe-west3", "europe-west4", "europe-west6"},
    "A4": {"europe-north1", "europe-west1", "europe-west4"},
}
NAMES = {n for m in MACHINES.values() for n in m[1:4] if n}
DESCRIPTION = re.compile(r"^(?P<name>.+?) running in (?P<place>.+)$")


def _price(sku: dict) -> tuple[str, str, str] | None:
    """(amount, currency, unit) of a single-tier price, as a decimal string."""
    info = sku.get("pricingInfo") or []
    if len(info) != 1:
        return None
    expr = info[0].get("pricingExpression") or {}
    rates = expr.get("tieredRates") or []
    if len(rates) != 1:
        return None
    unit = rates[0].get("unitPrice") or {}
    amount = Decimal(str(unit.get("units") or 0)) + Decimal(unit.get("nanos") or 0) / 10**9
    return str(amount), unit.get("currencyCode", ""), expr.get("usageUnit", "")


def extract_rows(skus: list[dict]) -> list[dict]:
    """One record per region of every on-demand SKU that prices a part of a GPU machine."""
    rows = []
    for s in skus:
        m = DESCRIPTION.match(s.get("description", ""))
        cat = s.get("category") or {}
        if not m or m.group("name") not in NAMES or cat.get("usageType") != "OnDemand":
            continue
        price = _price(s)
        for region in s.get("serviceRegions") or []:
            rows.append(
                {
                    "sku": s.get("skuId", ""),
                    "name": m.group("name"),
                    "region": region,
                    "price": price[0] if price else "",
                    "currency": price[1] if price else "",
                    "unit": price[2] if price else "",
                }
            )
    return rows


class GoogleCloud:
    provider = "google-cloud"
    version = 1
    method = "api"

    def fetch(self, http: requests.Session) -> Fetched:
        key = os.environ.get(KEY_ENV)
        if not key:
            raise RuntimeError(f"no API key: set the {KEY_ENV} secret")
        skus, token = [], None
        for _ in range(MAX_PAGES):
            params = {"key": key, "pageSize": 5000}
            if token:
                params["pageToken"] = token
            r = http.get(URL, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            data = r.json()
            skus += data.get("skus") or []
            token = data.get("nextPageToken")
            if not token:
                break
        problems = ["the SKU list has more pages than read"] if token else []
        return Fetched(source_url=SOURCE, records=extract_rows(skus), problems=problems)

    def parse(self, fetched: Fetched) -> list[Offer]:
        sites = {s["id"] for s in registry.providers()["google-cloud"]["sites"]}
        parts: dict[tuple[str, str], dict] = {}
        clashes: set[tuple[str, str]] = set()
        for rec in fetched.records:
            key = (rec["name"], rec["region"])
            if key in parts and parts[key]["price"] != rec["price"]:
                clashes.add(key)  # two prices for one part: neither is used
            parts[key] = rec
        for name, region in sorted(clashes):
            del parts[(name, region)]
            fetched.problems.append(f"{region}: two prices for {name}")
        offers = []
        for machine, (family, gpu, core, ram, vcpus, gb, n, gpu_raw) in MACHINES.items():
            for region in sorted(AVAILABLE[family] & sites):
                need = [(name, qty) for name, qty in ((gpu, n), (core, vcpus), (ram, gb)) if name]
                missing = [name for name, _ in need if (name, region) not in parts]
                if missing:
                    fetched.problems.append(f"{region} {machine}: no price for {missing[0]}")
                    continue
                recs = [(parts[(name, region)], qty) for name, qty in need]
                bad = [r for r, _ in recs if not r["price"] or r["currency"] != "USD"]
                bad += [r for r, _ in recs if r["unit"] not in ("h", "GiBy.h")]
                if bad:
                    fetched.problems.append(
                        f"{region} {machine}: price of {bad[0]['name']} not read"
                    )
                    continue
                total = sum(Decimal(r["price"]) * qty for r, qty in recs)
                if total <= 0:
                    fetched.problems.append(f"{region} {machine}: zero price")
                    continue
                offers.append(
                    Offer(
                        sku=machine,
                        gpu_raw=gpu_raw,
                        gpu_count=n,
                        price=total,
                        currency="USD",
                        unit="hour",
                        region=region,
                        country=registry.site_country("google-cloud", region),
                    )
                )
        return offers
