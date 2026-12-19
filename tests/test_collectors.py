"""Parsers tested on trimmed copies of real responses (October 2026)."""

import json
from decimal import Decimal

from compeu.collectors import (
    aws,
    azure,
    exoscale,
    hetzner,
    lyceum,
    nebius,
    ovhcloud,
    runpod,
    scaleway,
    seeweb,
    verda,
)
from compeu.collectors.base import Fetched


def test_scaleway_per_minute_price():
    rec = {
        "sku": "/instance/server/h100_sxm_8_80g/fr-par-2",
        "product_category": "Instance",
        "product": "H100-SXM-8-80G",
        "locality": {"zone": "fr-par-2"},
        "price": {"retail_price": {"currency_code": "EUR", "units": 0, "nanos": 422180000}},
        "properties": {"hardware": {"gpu": {"count": 8, "type": "H100-SXM"}}},
        "unit_of_measure": {"unit": "minute", "size": 1},
        "status": "general_availability",
    }
    beta = dict(rec, status="beta", product="X")
    f = Fetched("u", [rec, beta])
    [o] = scaleway.Scaleway().parse(f)
    assert o.price == Decimal("0.42218") and o.unit == "minute" and o.country == "FR"
    assert o.per_gpu_hour() == Decimal("3.166350")
    assert any("beta" in p for p in f.problems)


def test_ovhcloud_price_scale_and_ai_products_excluded():
    inst = {
        "planCode": "h100-760.consumption",
        "blobs": {"technical": {"gpu": {"model": "NVIDIA Hopper H100", "number": 2}}},
        "pricings": [{"intervalUnit": "hour", "price": 560000000}],
    }
    notebook = dict(inst, planCode="ai-notebook.h100-1-gpu.hour.consumption")
    assert ovhcloud._is_gpu_instance(inst) and not ovhcloud._is_gpu_instance(notebook)
    [o] = ovhcloud.OVHcloud().parse(Fetched("u", [{"currency": "EUR", "addon": inst}]))
    assert o.sku == "h100-760" and o.price == Decimal("5.6") and o.per_gpu_hour() == Decimal("2.8")


def test_verda_on_demand_and_spot():
    rec = {
        "instance_type": "1H100.80S.30V",
        "name": "H100 SXM5 80GB",
        "model": "H100",
        "gpu": {"number_of_gpus": 1},
        "price_per_hour": "4.382",
        "spot_price": "2.191",
        "dynamic_price": None,
        "currency": "usd",
    }
    offers = verda.Verda().parse(Fetched("u", [rec]))
    assert {(o.pricing_model, o.price, o.currency) for o in offers} == {
        ("on_demand", Decimal("4.382"), "USD"),
        ("spot", Decimal("2.191"), "USD"),
    }


def test_verda_missing_currency_is_skipped_not_guessed():
    rec = {"instance_type": "x", "gpu": {"number_of_gpus": 1}, "price_per_hour": "1"}
    f = Fetched("u", [rec])
    assert verda.Verda().parse(f) == [] and f.problems


def test_exoscale_joins_price_and_type_per_zone():
    t = {"family": "gpu3", "size": "medium", "gpus": 2, "zones": ["de-fra-1", "ch-gva-2"]}
    f = Fetched(
        "u",
        [
            {"type": t, "price_key": "running_gpu3_medium", "price": "2.09070000"},
            {"type": dict(t, family="gpub300"), "price_key": "running_gpub300_huge", "price": None},
        ],
    )
    offers = exoscale.Exoscale().parse(f)
    assert [o.country for o in offers] == ["DE", "CH"]
    assert offers[0].per_gpu_hour() == Decimal("1.04535")
    assert any("without a price" in p for p in f.problems)


HETZNER_PAGE = """
<p class="hero">Get your server with GPU from Hetzner: NVIDIA RTX GPUs hosted in the EU</p>
<div class="baremetal-product">
  <span class="text-display-8">GEX131</span>
  <ho-price-container class="text-price-4" product-key="ROBOT_1747+ROBOT_1266" price-type="hourly">
    <span class="visually-hidden">$ 2.7224 per hour, excl. VAT</span>
  </ho-price-container>
  <p class="text-copy-3"><strong>24</strong> Cores ▪ Intel® Xeon® Gold 5412U</p>
  <p class="text-copy-3">NVIDIA RTX PRO™ 6000 Blackwell Max-Q </p>
  <a id="order-button" data-event-category="CTA" data-event-action="Order GEX131">Configure</a>
</div>
<div class="baremetal-product">
  <span class="text-display-8"><span class="baremetal-label-new">New</span> GEX430</span>
  <ho-price-container product-key="ROBOT_1769+ROBOT_1266" price-type="hourly"></ho-price-container>
  <p class="text-copy-3"><strong>4x</strong> NVIDIA RTX PRO™ 6000 Blackwell Max-Q </p>
  <a id="order-button" data-event-category="CTA" data-event-action="Order GEX430">Configure</a>
</div>
"""

HETZNER_PRICES = {
    "ROBOT_1747": {
        "locations": [
            {"datacenter": "FSN1", "active": True, "prices": {
                "hourly": {"EUR": "2.399500", "USD": "2.719700"},
                "monthly": {"EUR": "1497.30", "USD": "1697.10"},
                "setup": {"EUR": "1499.00", "USD": "1699.00"}}},
            {"datacenter": "NBG1", "active": False, "prices": {
                "hourly": {"EUR": "2.399500", "USD": "2.719700"}}},
        ]
    },
    "ROBOT_1266": {
        "locations": [
            {"datacenter": "ALL", "active": True, "prices": {
                "hourly": {"EUR": "0.002700", "USD": "0.003000"},
                "monthly": {"EUR": "1.70", "USD": "1.90"}}},
        ]
    },
}  # fmt: skip


def test_hetzner_cards_name_gpu_count_and_products():
    # The hero text above the cards also says NVIDIA: it must not be taken as a spec.
    assert hetzner.extract_cards(HETZNER_PAGE) == [
        {
            "name": "GEX131",
            "gpu": "NVIDIA RTX PRO™ 6000 Blackwell Max-Q",
            "gpu_count": 1,
            "components": ["ROBOT_1747", "ROBOT_1266"],
        },
        {
            "name": "GEX430",
            "gpu": "NVIDIA RTX PRO™ 6000 Blackwell Max-Q",
            "gpu_count": 4,
            "components": ["ROBOT_1769", "ROBOT_1266"],
        },
    ]


def test_hetzner_joins_page_and_price_file_in_euro():
    # The page here prints dollars, as it does for US visitors; the euro price
    # comes from the price file, so the result does not depend on the visitor.
    cards = hetzner.extract_cards(HETZNER_PAGE)[:1]
    f = Fetched("u", [{"cards": cards, "products": HETZNER_PRICES}])
    [o] = hetzner.Hetzner().parse(f)  # NBG1 is inactive, HEL1 absent: only Falkenstein
    assert (o.region, o.currency, o.price) == ("fsn", "EUR", Decimal("2.4022"))
    assert o.extra["setup_fee_eur"] == Decimal("1499.00")
    assert o.extra["monthly_cap_eur"] == Decimal("1499.00")


def test_hetzner_four_gpu_server_is_priced_per_gpu():
    cards = hetzner.extract_cards(HETZNER_PAGE)[1:]
    products = {
        "ROBOT_1769": {"locations": [{"datacenter": "HEL1", "active": True,
                                      "prices": {"hourly": {"EUR": "5.764900"}}}]},
        "ROBOT_1266": HETZNER_PRICES["ROBOT_1266"],
    }  # fmt: skip
    [o] = hetzner.Hetzner().parse(Fetched("u", [{"cards": cards, "products": products}]))
    assert (o.region, o.gpu_count, o.price) == ("hel", 4, Decimal("5.7676"))
    assert o.per_gpu_hour() == Decimal("1.4419")


def test_hetzner_missing_product_is_reported_not_priced():
    cards = hetzner.extract_cards(HETZNER_PAGE)[:1]
    f = Fetched("u", [{"cards": cards, "products": {"ROBOT_1266": HETZNER_PRICES["ROBOT_1266"]}}])
    assert hetzner.Hetzner().parse(f) == []
    assert any("ROBOT_1747" in p for p in f.problems)


def test_hetzner_changed_markup_records_nothing():
    f = Fetched("u", [{"cards": hetzner.extract_cards("<html>redesigned</html>"), "products": {}}])
    assert hetzner.Hetzner().parse(f) == []


def test_azure_sku_table_and_spot():
    base = {
        "armSkuName": "Standard_ND96isr_H100_v5",
        "retailPrice": 127.816,
        "currencyCode": "USD",
        "meterName": "ND96isr H100 v5",
        "armRegionName": "westeurope",
        "productName": "Virtual Machines NDsr H100 v5 Series",
        "unitOfMeasure": "1 Hour",
        "type": "Consumption",
    }
    spot = dict(base, meterName="ND96isr H100 v5 Spot", retailPrice=40.0)
    unknown = dict(base, armSkuName="Standard_ND999_Future_v9")
    f = Fetched("u", [base, spot, unknown])
    offers = azure.Azure().parse(f)
    assert [(o.pricing_model, o.per_gpu_hour()) for o in offers] == [
        ("on_demand", Decimal("15.977")),
        ("spot", Decimal("5")),
    ]
    assert offers[0].country == "NL"
    assert any("Future" in p for p in f.problems)
    assert not azure._keep(dict(base, productName="Virtual Machines NDsr H100 v5 Series Windows"))


def test_aws_filters_and_counts():
    row = dict.fromkeys(aws.KEEP_COLUMNS, "")
    row.update(
        {
            "Instance Type": "p5.48xlarge",
            "PricePerUnit": "58.8928",
            "Currency": "USD",
            "Unit": "Hrs",
            "GPU": "8",
            "Region Code": "eu-north-1",
            "TermType": "OnDemand",
            "MarketOption": "OnDemand",
            "Tenancy": "Shared",
            "Operating System": "Linux",
            "Pre Installed S/W": "NA",
            "CapacityStatus": "Used",
            "License Model": "No License required",
        }
    )
    assert aws._keep(row)
    assert not aws._keep(dict(row, MarketOption="CapacityBlock"))
    assert not aws._keep(dict(row, PricePerUnit="0.0000"))
    [o] = aws.AWS().parse(Fetched("u", [row]))
    assert o.per_gpu_hour() == Decimal("7.3616") and o.country == "SE"


def test_runpod_zero_price_means_not_offered():
    g = {
        "id": "NVIDIA H100 PCIe",
        "securePrice": 2.39,
        "communityPrice": 0,
        "secureSpotPrice": None,
        "communitySpotPrice": None,
    }
    [o] = runpod.RunPod().parse(Fetched("u", [g]))
    assert o.price == Decimal("2.39") and o.region == "global"


def test_runpod_flags_placeholder_and_skips_mig():
    g = {
        "id": "AMD Instinct MI300X OAM",
        "securePrice": 2.39,
        "communityPrice": 0.5,
        "secureSpotPrice": None,
        "communitySpotPrice": None,
    }
    mig = dict(g, id="NVIDIA B300 SXM6 AC MIG 1g.34gb")
    f = Fetched("u", [g, mig])
    offers = runpod.RunPod().parse(f)
    assert {o.extra["cloud"]: o.extra["flag"] for o in offers} == {
        "secure": None,
        "community": "suspect_placeholder",
    }
    assert any("MIG" in p for p in f.problems)


NEBIUS_TEXT = """<table>
<tr><td>NVIDIA GB200 NVL72</td><td>112</td><td>800</td><td>-</td><td>Contact us</td></tr>
<tr><td>NVIDIA HGX H100</td><td>16</td><td>200</td><td>from $0.79</td><td>$4.50</td></tr>
<tr><td>NVIDIA L40S with Intel CPU</td><td>8-40</td><td>32-160</td>
<td>from $0.74**</td><td>from $1.55</td></tr></table>"""


def test_nebius_rows_skip_contact_us_and_keep_per_gpu_prices():
    rows = nebius.extract_rows(NEBIUS_TEXT)
    assert rows == [
        {"name": "NVIDIA HGX H100", "on_demand": "4.50", "preemptible": "0.79"},
        {"name": "NVIDIA L40S with Intel CPU", "on_demand": "1.55", "preemptible": "0.74"},
    ]
    offers = nebius.Nebius().parse(Fetched("u", rows))
    assert {(o.sku, o.pricing_model, o.price) for o in offers} == {
        ("NVIDIA HGX H100", "on_demand", Decimal("4.50")),
        ("NVIDIA HGX H100", "spot", Decimal("0.79")),
        ("NVIDIA L40S with Intel CPU", "on_demand", Decimal("1.55")),
        ("NVIDIA L40S with Intel CPU", "spot", Decimal("0.74")),
    }
    assert all(o.currency == "USD" and o.region == "catalogue" for o in offers)


LYCEUM_TEXT = """<div>NVIDIA H100</div><span>80 GB</span> On demand $4.69 Spot $2.39 On demand $4.69
<div>NVIDIA L40S</div><span>48 GB</span> On demand $1.99 On demand $1.99 Spot Not offered"""


def test_lyceum_on_demand_and_optional_spot():
    rows = lyceum.extract_rows(LYCEUM_TEXT)
    assert [(r["name"], r["on_demand"], r["spot"]) for r in rows] == [
        ("NVIDIA H100", "4.69", "2.39"),
        ("NVIDIA L40S", "1.99", None),
    ]
    offers = lyceum.Lyceum().parse(Fetched("u", rows))
    assert [(o.sku, o.pricing_model) for o in offers] == [
        ("NVIDIA H100", "on_demand"),
        ("NVIDIA H100", "spot"),
        ("NVIDIA L40S", "on_demand"),
    ]


SEEWEB_PAGE = """<div id="gpu1" class="cardType"><h2><span>CLOUD GPU</span>
<span class="cardname">NVIDIA H100</span></h2></div>
<div id="gpu9" class="cardType featured"><h2><span class="cardname">NVIDIA H200</span></h2></div>
<div id="gpu11" class="cardType"><h2><span class="cardname">NVIDIA B200</span></h2></div>"""
SEEWEB_BUNDLE = 'x={"CLOUDECS7H":0.63,"CLOUDGPU1H":1.89,"CLOUDGPU9H":2.6,"CLOUDGPU10H":1.25}'


def test_seeweb_joins_cards_with_per_gpu_rates():
    recs = seeweb.extract(SEEWEB_PAGE, SEEWEB_BUNDLE)
    assert recs == [
        {"card": "gpu1", "name": "NVIDIA H100", "rate_eur": "1.89"},
        {"card": "gpu9", "name": "NVIDIA H200", "rate_eur": "2.6"},
        {"card": "gpu11", "name": "NVIDIA B200", "rate_eur": None},
    ]
    f = Fetched("u", recs)
    offers = seeweb.Seeweb().parse(f)
    assert [(o.gpu_raw, o.per_gpu_hour(), o.currency) for o in offers] == [
        ("NVIDIA H100", Decimal("1.89"), "EUR"),
        ("NVIDIA H200", Decimal("2.6"), "EUR"),
    ]
    assert any("gpu11" in p for p in f.problems)  # a card without a rate is reported


# ---- UpCloud, IONOS, Leafcloud, Koyeb (added 22 Oct 2026, evening)

from compeu import registry  # noqa: E402
from compeu.collectors import ionos, koyeb, leafcloud, upcloud  # noqa: E402

UPCLOUD_PAGE = """<h3>GPU Servers with NVIDIA H100 GPUs</h3><table><tr><th>GPU</th>
<th>CPU cores</th>
<th>RAM</th>
<th>Spot Price</th>
<th>Price</th></tr>
<tr><td>1 x NVIDIA H100</td>
<td>12 cores</td>
<td>240 GB</td>
<td>€1.79/h</td>
<td>€2.17/h</td></tr>
<tr><td>8 x NVIDIA H100</td>
<td>96 cores</td>
<td>1920 GB</td>
<td>€14.32/h</td>
<td>€17.36/h</td></tr>
<tr><td>1 x NVIDIA RTX PRO 6000</td>
<td>16 cores</td>
<td>80 GB</td>
<td>€0.87/h</td>
<td>€1.65/h</td></tr>
</table><p>Monthly from €1,814/mo</p>"""


def test_upcloud_reads_spot_and_regular_prices():
    rows = upcloud.extract_rows(UPCLOUD_PAGE)
    assert [(r["gpus"], r["gpu"], r["price"]) for r in rows] == [
        (1, "NVIDIA H100", "2.17"),
        (8, "NVIDIA H100", "17.36"),
        (1, "NVIDIA RTX PRO 6000", "1.65"),
    ]
    offers = upcloud.UpCloud().parse(Fetched("u", rows))
    od = [o for o in offers if o.pricing_model == "on_demand"]
    assert [str(o.per_gpu_hour()) for o in od] == ["2.17", "2.17", "1.65"]
    assert {o.pricing_model for o in offers} == {"on_demand", "spot"}
    assert all(o.currency == "EUR" and o.region == "catalogue" for o in offers)


IONOS_PAGE = """<table><tr><th>GPU VM-Typ</th>
<th>GPU-Typ</th>
<th>Anzahl GPUs</th>
<th>Dedizierte vCPUs</th>
<th>RAM</th>
<th>Speicher</th>
<th>Preis pro Stunde (Pay-as-you-go)</th></tr>
<tr><td>H200 – S</td>
<td>H200 PCIe</td>
<td>1</td>
<td>15</td>
<td>267 GiB</td>
<td>1.024 GB</td>
<td>3 €</td></tr>
<tr><td>H200 – XL</td>
<td>H200 PCIe</td>
<td>8</td>
<td>127</td>
<td>2.136 GiB</td>
<td>4.096 GB</td>
<td>24 €</td></tr>
</table>"""


def test_ionos_reads_german_table():
    rows = ionos.extract_rows(IONOS_PAGE)
    assert [(r["type"], r["gpus"], r["price"]) for r in rows] == [
        ("H200 – S", 1, "3"),
        ("H200 – XL", 8, "24"),
    ]
    offers = ionos.Ionos().parse(Fetched("u", rows))
    assert [str(o.per_gpu_hour()) for o in offers] == ["3", "3"]
    assert offers[0].gpu_raw == "H200 PCIe" and offers[0].currency == "EUR"


LEAF_PAGE = """<table><tr><th>Provider</th>
<th>RTX 6000 (96GB)</th>
<th>H100 (80GB)</th>
<th>A100 (80GB)</th>
<th>A30 (24GB)</th>
<th>Region</th></tr>
<tr><td>RunPod Region-uniform pricing</td>
<td>$2.09</td>
<td>$2.89</td>
<td>$1.59</td>
<td>Unavailable</td>
<td>Secure Cloud (EU DCs)</td></tr>
<tr><td>Leafcloud Full VM included</td>
<td>€1.99</td>
<td>€3.15</td>
<td>€1.61</td>
<td>€0.60</td>
<td>ams-1 (Amsterdam)</td></tr>
</table>"""


def test_leafcloud_takes_only_its_own_row():
    rows = leafcloud.extract_rows(LEAF_PAGE)
    assert [(r["gpu"], r["price"]) for r in rows] == [
        ("NVIDIA RTX 6000", "1.99"),
        ("NVIDIA H100", "3.15"),
        ("NVIDIA A100", "1.61"),
        ("NVIDIA A30", "0.60"),
    ]
    offers = leafcloud.Leafcloud().parse(Fetched("u", rows))
    assert all(o.country == "NL" and o.region == "ams-1" and o.gpu_count == 1 for o in offers)
    assert (
        registry.normalize_gpu(offers[0].gpu_raw).model == "rtx-pro-6000"
    )  # 96 GB: the Blackwell card


def test_leafcloud_refuses_a_misaligned_table():
    broken = LEAF_PAGE.replace("<td>€0.60</td>", "")
    assert leafcloud.extract_rows(broken) == []


KOYEB = [
    {
        "id": "gpu-nvidia-rtx-4000-sff-ada",
        "description": "NVIDIA RTX 4000 SFF Ada",
        "type": "gpu",
        "price_hourly": "0.50",
        "regions": ["fra", "eu"],
        "gpu": {"count": 1, "brand": "nvidia"},
    },
    {
        "id": "2-gpu-nvidia-h100",
        "description": "2x NVIDIA H100",
        "type": "gpu",
        "price_hourly": "5.0",
        "regions": ["na"],
        "gpu": {"count": 2, "brand": "nvidia"},
    },
    {
        "id": "gpu-nvidia-b200",
        "description": "NVIDIA B200",
        "type": "gpu",
        "price_hourly": "5.50",
        "regions": [],
        "gpu": {"count": 1, "brand": "nvidia"},
    },
]


def test_koyeb_keeps_regions_and_skips_restricted():
    f = Fetched("u", KOYEB)
    offers = koyeb.Koyeb().parse(f)
    assert [(o.sku, o.region, o.country) for o in offers] == [
        ("gpu-nvidia-rtx-4000-sff-ada", "fra", "DE"),
        ("2-gpu-nvidia-h100", "na", "US"),
    ]
    assert str(offers[1].per_gpu_hour()) == "2.5"
    assert any("restricted" in p for p in f.problems)


# ---- CloudFerro and evroc (added 24 Oct 2026)

from compeu.collectors import cloudferro, evroc  # noqa: E402


# Reduced from https://www.cloudferro.com/pricing/ on 16 Dec 2026: one h2 per service,
# one tab panel per cloud, the header row names the columns.
def _cf_tab(cloud: str, header: str, *rows: str) -> str:
    cells = lambda r: "".join(f"<td>{c}</td>" for c in r.split("|"))  # noqa: E731
    body = "".join(f"<tr>{cells(r)}</tr>" for r in (header, *rows))
    return (
        f'<div class="b-tabs-horizontal__panel" role="tabpanel" data-tab-label="{cloud}">'
        f'<section class="b-pricing-table"><figure class="wp-block-table"><table><tbody>'
        f"<tr><td>\ufeffVirtual Machines with GPU</td><td>Pay per use</td></tr>{body}"
        "</tbody></table></figure></section></div>"
    )


CF_HEAD = "Available VM|vCores|RAM (GB)|Virtual|vGPU RAM (GB)|per hour (EUR)|per month (EUR)"
CF_HEAD_SSD = (
    "Available VM|vCores|RAM (GB)|Virtual|vGPU RAM (GB)|SSD Network Storage (GB)"
    "|per hour (EUR)|per month (EUR)"
)
CF_PAGE = (
    '<h2 class="b-section-title__title">Virtual Machines</h2>'
    + _cf_tab("WAW3-2", CF_HEAD, "eo1.medium|2|4|no|0|0,050|36,50")
    + '<h2 class="b-section-title__title">Virtual Machines with GPU</h2>'
    + _cf_tab(
        "LCJ1-1",
        CF_HEAD,
        "vgpu.rtx_pro_6000.12g|4|32|1/8 RTX 6000 PRO|12|0,263|191,99",
        "vgpu.rtx_pro_6000.96g|32|256|FULL RTX 6000 PRO|96|2,100|1533,00",
        "gpu.h200x4|160|1000|no|564|28,920|21111,60",
        "gpu.rtx_pro_6000x8|256|2048|no|768|16,800|12264,00",
    )
    + _cf_tab(
        "WAW3-2",
        CF_HEAD_SSD,
        "vm*||||||",
        "h100.1|30|220|no|80|100|6,290|4 591,70",
        "vm**||||||",
        "vm.l40s.4|16|64|1/2 L40S|24||0,985|719,05",
        "vm.l40s.8|32|128|full L40S|48||1,970|1 438,10",
        "spot.vm.l40s.1|4|16|1/8 L40S|4|40|0,1230|",
    )
    + _cf_tab(
        "FRA1-3",
        CF_HEAD,
        "gpu.a100|16|112|100|40|7,381|5 388,13",
    )
    + '<h2 class="b-section-title__title">Spot Virtual Machines</h2>'
    + _cf_tab("WAW3-2", CF_HEAD, "spot.h100.1|30|220|no|80|2,000|")
)


def test_cloudferro_keeps_whole_gpus_of_the_gpu_section_only():
    rows = cloudferro.extract_rows(CF_PAGE)
    assert {r["cloud"] for r in rows} == {"lcj1-1", "waw3-2"}  # not Frankfurt, not CPU VMs
    offers = cloudferro.CloudFerro().parse(Fetched("u", rows))
    got = [(o.region, o.sku, o.gpu_count, str(o.per_gpu_hour())) for o in offers]
    assert got == [
        ("lcj1-1", "vgpu.rtx_pro_6000.96g", 1, "2.100"),
        ("lcj1-1", "gpu.h200x4", 4, "7.230"),
        ("lcj1-1", "gpu.rtx_pro_6000x8", 8, "2.100"),
        ("waw3-2", "h100.1", 1, "6.290"),
        ("waw3-2", "vm.l40s.8", 1, "1.970"),
    ]  # fractions of a card and the spot section's table are left out
    assert all(o.currency == "EUR" and o.country == "PL" for o in offers)
    assert all(o.pricing_model == "on_demand" for o in offers)
    models = {registry.normalize_gpu(o.gpu_raw).model for o in offers}
    assert models == {"rtx-pro-6000", "h200", "h100", "l40s"}
    assert offers[1].extra == {"gpu_memory_gb": "141"}


# Reduced from https://api.billing.evroc.com/api/v1/public/pricing and
# https://docs.evroc.com/products/compute/concepts/vm-resource-profiles.md, 16 Dec 2026.
EVROC_PRICES = json.loads(
    """[
 {"id":280,"name":"General VM M - VM Usage","price_per_unit":0.274,
  "family":"General-Purpose Instance Types","unit":"compute_vm_hours","sku":"A1a.m"},
 {"id":504,"name":"B200 GPU instance m","price_per_unit":16,"family":"GPU Instance Types",
  "unit":"compute_vm_hours","sku":"gn-b200.m"},
 {"id":508,"name":"L40S GPU instance s","price_per_unit":1.5,"family":"GPU Instance Types",
  "unit":"compute_vm_hours","sku":"gn-l40s.s"},
 {"id":943,"name":"RTX6000 GPU instance s","price_per_unit":2,"family":"GPU Instance Types",
  "unit":"compute_vm_hours","sku":"gn-rtx6000.s"}
]""",
    parse_float=str,
)
EVROC_DOCS = """## GPU profiles
| Profile Name | vCPUs | Memory  | Architecture | GPU model   | GPU quantity | Local disk |
| ------------ | ----- | ------- | ------------ | ----------- | ------------ | ---------- |
| gn-l40s.s    | 15    | 190 GB  | amd64        | NVIDIA L40S | 1            | 3,800 GB   |
| gn-b200.m    | 52    | 512 GB  | amd64        | NVIDIA B200 | 2            | 8 TB       |
"""


def test_evroc_joins_api_prices_with_documented_gpu_counts():
    profiles = evroc.gpu_profiles(EVROC_DOCS)
    assert profiles["gn-b200.m"] == {"gpu": "NVIDIA B200", "gpus": 2}
    rows, problems = evroc.extract_rows(EVROC_PRICES, profiles)
    assert [r["sku"] for r in rows] == ["gn-b200.m", "gn-l40s.s"]
    assert problems == ["gn-rtx6000.s: not in the documented GPU profiles, GPU count unknown"]
    offers = evroc.Evroc().parse(Fetched("u", rows))
    got = [(o.gpu_raw, o.gpu_count, str(o.per_gpu_hour()), o.currency) for o in offers]
    assert got == [("NVIDIA B200", 2, "8", "EUR"), ("NVIDIA L40S", 1, "1.5", "EUR")]
    assert all(o.region == "catalogue" and o.pricing_model == "on_demand" for o in offers)


def test_evroc_without_the_docs_table_records_nothing():
    rows, problems = evroc.extract_rows(EVROC_PRICES, evroc.gpu_profiles("moved"))
    assert rows == [] and len(problems) == 3


# ---- STACKIT (added 16 Dec 2026)

from compeu.collectors import stackit  # noqa: E402


def _st(name: str, flavor: str | None, price: str, **kw) -> dict:
    base = {
        "name": name,
        "region": "eu01",
        "category": "Compute Engine GPU",
        "unit": "Hours",
        "price": price,
        "currency": "€",
        "deprecated": "No",
        "maturityModelState": "ga",
        "attributes": {"flavor": flavor, "hardware": "GPU"},
    }
    return base | kw


# Reduced from https://pim.api.stackit.cloud/v1/skus, 16 Dec 2026 (the last entry made up).
STACKIT_SKUS = [
    _st("Server-c1.2-EU01", "c1.2", "0.0702", category="Compute Engine"),
    _st("GPU Server-n1.28d.g2-EU01", "n1.28d.g2", "5.31616666667"),
    _st("GPU Server-n2.14d.g1-EU01", "n2.14d.g1", "1.74290277778"),
    _st("GPU Server-n3.104d.g8-EU01", "n3.104d.g8", "64.33080555556"),
    _st("GPU Server-n3.14d.g1-EU01", "n3.14d.g1", "8.04134722222", deprecated="Yes"),
    _st("GPU Server-n4.14d.g1-EU01", "n4.14d.g1", "9.0"),
]


def test_stackit_reads_gpu_flavours_with_documented_generations():
    rows = stackit.extract_rows(STACKIT_SKUS)
    assert len(rows) == 5  # the CPU server is not a GPU entry
    fetched = Fetched("u", rows)
    offers = stackit.Stackit().parse(fetched)
    got = [(o.sku, o.gpu_count, str(o.per_gpu_hour())) for o in offers]
    assert got == [
        ("n1.28d.g2", 2, "2.658083333335"),
        ("n2.14d.g1", 1, "1.74290277778"),
        ("n3.104d.g8", 8, "8.041350694445"),
    ]  # the deprecated flavour is skipped, the undocumented generation reported
    models = [registry.normalize_gpu(o.gpu_raw).model for o in offers]
    assert models == ["a100", "l40s", "h100"]
    assert all(o.currency == "EUR" and o.country == "DE" and o.region == "eu01" for o in offers)
    assert fetched.problems == [
        "GPU Server-n4.14d.g1-EU01: GPU of flavour 'n4.14d.g1' not documented"
    ]


def test_stackit_skips_a_price_in_another_currency():
    rows = stackit.extract_rows(
        [_st("GPU Server-n2.14d.g1-EU01", "n2.14d.g1", "1.9", currency="$")]
    )
    fetched = Fetched("u", rows)
    assert stackit.Stackit().parse(fetched) == [] and "'$'" in fetched.problems[0]


# ---- Open Telekom Cloud (added 16 Dec 2026)

from compeu.collectors import opentelekom  # noqa: E402


def _otc(flavor: str, gpus: str, price: str, region: str = "eu-de", **kw) -> dict:
    base = {
        "id": f"OTC_{flavor}",
        "opiFlavour": flavor,
        "osUnit": "Open Linux",
        "currency": "EUR",
        "priceAmount": price,
        "unit": "h",
        "additionalText": gpus,
        "productCategory": "GPU accelerated",
        "region": region,
    }
    return base | kw


# Reduced from .../open-telekom-price-api/?serviceName=gpu, 16 Dec 2026.
OTC_GPU = [
    _otc("p5s.10xlarge.12", "2 x H100", "10.450000 EUR"),
    _otc("p5s.10xlarge.12", "2 x H100", "10.890000 EUR", osUnit="Windows"),
    _otc("p5e.20xlarge.12", "4 x H100 NVL", "23.180000 EUR"),
    _otc("p3.2xlarge.8", "1 x A100 GPU", "3.350000 EUR", region="eu-nl"),
    _otc("g7v.2xlarge.8", "1/6 x A40 GPU", "0.696000 EUR"),
    _otc("ultra", "", "0.000137 EUR", productCategory="Elastic Volume Storage", unit="GB"),
]


def test_open_telekom_reads_linux_prices_of_whole_gpus():
    rows = opentelekom.extract_rows(OTC_GPU)
    assert len(rows) == 4  # Windows and storage entries are not read
    fetched = Fetched("u", rows)
    offers = opentelekom.OpenTelekomCloud().parse(fetched)
    got = [(o.region, o.sku, o.gpu_count, str(o.per_gpu_hour())) for o in offers]
    assert got == [
        ("eu-de", "p5s.10xlarge.12", 2, "5.225000"),
        ("eu-de", "p5e.20xlarge.12", 4, "5.795000"),
        ("eu-nl", "p3.2xlarge.8", 1, "3.350000"),
    ]  # the sixth of an A40 is left out
    gpus = [registry.normalize_gpu(o.gpu_raw) for o in offers]
    assert [(g.model, g.variant) for g in gpus] == [("h100", None), ("h100", "nvl"), ("a100", None)]
    assert [o.country for o in offers] == ["DE", "DE", "NL"] and fetched.problems == []


def test_open_telekom_refuses_a_price_without_its_currency():
    rows = opentelekom.extract_rows([_otc("p5s.5xlarge.12", "1 x H100", "5.22")])
    fetched = Fetched("u", rows)
    assert opentelekom.OpenTelekomCloud().parse(fetched) == [] and fetched.problems


# ---- Azure and AWS sizes mapped from the providers' size pages (16 Dec 2026)


def test_azure_rtx_pro_6000_whole_gpus_and_fractions():
    base = {
        "armSkuName": "Standard_NC288ds_xl_RTXPRO6000BSE_v6",
        "retailPrice": 20.0,
        "currencyCode": "USD",
        "meterName": "NC288ds xl RTXPRO6000BSE v6",
        "armRegionName": "westeurope",
        "productName": "Virtual Machines NC RTXPRO6000BSE v6 Series",
        "unitOfMeasure": "1 Hour",
        "type": "Consumption",
    }
    quarter = dict(base, armSkuName="Standard_NC36ds_xl_RTXPRO6000BSE_v6")
    v710 = dict(base, armSkuName="Standard_NV24ads_V710_v5")
    f = Fetched("u", [base, quarter, v710])
    [o] = azure.Azure().parse(f)
    assert (o.gpu_count, o.per_gpu_hour()) == (2, Decimal("10"))
    assert registry.normalize_gpu(o.gpu_raw).model == "rtx-pro-6000"
    assert f.problems == []  # the quarter GPU and the V710 are known and skipped


def test_aws_new_families_and_fractions():
    row = dict.fromkeys(aws.KEEP_COLUMNS, "")
    row.update(
        {
            "Instance Type": "g7e.12xlarge",
            "PricePerUnit": "8.0",
            "Currency": "USD",
            "GPU": "2",
            "Region Code": "eu-north-1",
        }
    )
    fraction = dict(row, **{"Instance Type": "g6f.large", "GPU": "0.125"})
    small = dict(row, **{"Instance Type": "g7.2xlarge", "GPU": "1"})
    f = Fetched("u", [row, fraction, small])
    offers = aws.AWS().parse(f)
    got = [(o.sku, o.gpu_count, registry.normalize_gpu(o.gpu_raw).model) for o in offers]
    assert got == [("g7e.12xlarge", 2, "rtx-pro-6000"), ("g7.2xlarge", 1, "rtx-pro-4500")]
    assert f.problems == []


# ---- Google Cloud (added 19 Dec 2026)

from compeu.collectors import googlecloud  # noqa: E402


def _gsku(desc: str, region: str, units: str, nanos: int, unit: str = "h") -> dict:
    return {
        "skuId": desc[:8],
        "description": desc,
        "category": {"usageType": "OnDemand"},
        "serviceRegions": [region],
        "pricingInfo": [
            {
                "pricingExpression": {
                    "usageUnit": unit,
                    "tieredRates": [
                        {"unitPrice": {"currencyCode": "USD", "units": units, "nanos": nanos}}
                    ],
                }
            }
        ],
    }


# Reduced from the Cloud Billing Catalog API (Compute Engine SKUs), 19 Dec 2026; prices
# rounded.
GCP_SKUS = [
    _gsku("Nvidia H100 80GB GPU running in Belgium", "europe-west1", "11", 0),
    _gsku("A3 Instance Core running in Belgium", "europe-west1", "0", 25_000_000),
    _gsku("A3 Instance Ram running in Belgium", "europe-west1", "0", 2_000_000, "GiBy.h"),
    _gsku("Nvidia H100 80GB Mega GPU running in Belgium", "europe-west1", "12", 0),
    _gsku("A4 Nvidia B200 (1 gpu slice) running in Netherlands", "europe-west4", "16", 0),
    _gsku("Nvidia H100 80GB GPU running in Finland", "europe-north1", "11", 0),
]


def test_google_cloud_sums_the_parts_of_a_machine():
    rows = googlecloud.extract_rows(GCP_SKUS)
    assert len(rows) == 5  # the Mega GPU is not a part of a machine read
    fetched = Fetched("u", rows)
    offers = {(o.sku, o.region): o for o in googlecloud.GoogleCloud().parse(fetched)}
    one = offers[("a3-highgpu-1g", "europe-west1")]
    # 1 x 11 + 26 vCPUs x 0.025 + 234 GB x 0.002 = 12.118
    assert (one.price, one.gpu_count, one.currency) == (Decimal("12.118"), 1, "USD")
    assert one.country == "BE"
    b200 = offers[("a4-highgpu-8g", "europe-west4")]
    assert (b200.price, b200.gpu_count) == (Decimal("128"), 8)  # vCPUs and memory included
    assert registry.normalize_gpu(b200.gpu_raw).model == "b200"
    assert not any(r == "europe-north1" for _, r in offers)  # A3 High is not offered there
    assert (
        "europe-west1 a4-highgpu-8g: no price for A4 Nvidia B200 (1 gpu slice)" in fetched.problems
    )


def test_google_cloud_needs_its_key(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    try:
        googlecloud.GoogleCloud().fetch(None)
    except RuntimeError as e:
        assert "GOOGLE_API_KEY" in str(e)
    else:
        raise AssertionError("fetch without a key must fail")
