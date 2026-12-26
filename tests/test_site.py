import json
import re
import shutil
from pathlib import Path

from compeu import site

REPO = Path(__file__).resolve().parents[1]


def _with_site_and_ledger(root: Path) -> None:
    shutil.copytree(REPO / "site", root / "site")
    shutil.copytree(REPO / "ledger", root / "ledger")


def test_build_publishes_every_artboard_with_live_data(tmp_root):
    _with_site_and_ledger(tmp_root)
    out = site.build("dist")
    data = site.build_data()
    for _, folder, _ in site.PAGES:
        html = (out / folder / "index.html").read_text(encoding="utf-8")
        assert "/_blob/" not in html
        # artboard links in the markup are rewritten at build time; the ones the logic
        # computes are rewritten by dcrun.js from this table
        assert re.search(r'dcrun\.mount\(.*"Why\.dc\.html":"[^"]*why/"', html)
        markup = re.search(
            r'<script type="application/json" id="dc-template">(.*?)</script>', html, re.S
        ).group(1)
        assert ".dc.html" not in markup
        template = re.search(
            r'<script type="application/json" id="dc-template">(.*?)</script>', html, re.S
        )
        json.loads(template.group(1))
        live = json.loads(re.search(r"^const D = (\{.*\});$", html, re.M).group(1))
        assert live["asOf"] == data["today"]
        assert [b["id"] for b in live["boards"]] == [b["id"] for b in data["boards"]]
        for ref in re.findall(r'(?:src|href)="([^"#:]+)"', html):
            target = (out / folder / ref).resolve()
            assert target.exists() or (target / "index.html").exists(), (
                f"{folder or 'home'}: {ref} is missing"
            )
    assert (out / "data" / "latest.json").exists()
    assert (out / "data" / "index.html").read_text(encoding="utf-8").count("../fixings/") >= 1
    assert "fixings/" in (out / "sitemap.xml").read_text(encoding="utf-8")


def _set_custom_domain(root, domain):
    """Set custom_domain in the test copy of site.yaml, whatever the real file holds."""
    path = root / "site" / "site.yaml"
    text = path.read_text(encoding="utf-8")
    line = f'custom_domain: "{domain}"'
    if re.search(r"^custom_domain:.*$", text, flags=re.M):
        text = re.sub(r"^custom_domain:.*$", line, text, flags=re.M)
    else:
        text += line + "\n"
    path.write_text(text, encoding="utf-8")


def test_custom_domain_overrides_base_url_and_writes_cname(tmp_root):
    _with_site_and_ledger(tmp_root)
    _set_custom_domain(tmp_root, "compeu.eu")
    out = site.build("dist")
    assert (out / "CNAME").read_text(encoding="utf-8") == "compeu.eu\n"
    assert site.settings()["base_url"] == "https://compeu.eu/"
    assert "https://compeu.eu/fixings" in (out / "sitemap.xml").read_text(encoding="utf-8")
    home = (out / "index.html").read_text(encoding="utf-8")
    assert 'rel="canonical" href="https://compeu.eu/"' in home
    assert "federpoletti-debug.github.io" not in home


def test_no_custom_domain_means_no_cname_file(tmp_root):
    _with_site_and_ledger(tmp_root)
    _set_custom_domain(tmp_root, "")
    out = site.build("dist")
    assert not (out / "CNAME").exists()
    assert site.settings()["base_url"] == "https://federpoletti-debug.github.io/compeu/"


def test_design_data_matches_the_fixings(tmp_root):
    _with_site_and_ledger(tmp_root)
    data = site.build_data()
    live = site.design_data(data)
    for board, b in zip(live["boards"], data["boards"], strict=True):
        assert board["v"] == (float(b["value"]) if b["value"] else None)
        assert len(board["c"]) == len(b["constituents"])
    # one row per provider, and every map site belongs to a known provider
    ids = {p["id"] for p in live["providers"]}
    assert len(ids) == len(data["providers"])
    assert {s["p"] for s in live["sites"]} <= ids
    # never a price that is not in the offers: every cell is a real offer
    offers = {
        (o["provider"], o["gpu"], round(float(o["eur"]), 2))
        for o in data["offers"]
        if o["eur"] is not None
    }
    for pid, cells in live["cells"].items():
        for gpu, cell in cells.items():
            assert (pid, gpu, cell[0]) in offers
    # the home page's contact button reads the real address, not a placeholder
    assert live["site"]["contact"] == site.settings()["contact"]


def test_index_days_keep_gaps_and_name_the_quotes():
    from compeu.site import index_days

    def fix(day, value, quotes, status="published", method="index/2"):
        return {
            "date": day,
            "index": "CSX-H100",
            "status": status,
            "value": value,
            "methodology": method,
            "constituents": [{"provider": p, "quote_eur": q} for p, q in quotes],
        }

    days = index_days(
        [
            fix("2026-10-20", "2.8665", [("verda", "4.0"), ("ovhcloud", "2.8")], method="index/1"),
            {"date": "2026-10-20", "index": "CSC-FRONTIER", "type": "coverage", "value": "3/9"},
            fix("2026-10-21", None, [("ovhcloud", "2.9")], status="insufficient"),
            fix("2026-10-22", "3.4228", [("scaleway", "1.89"), ("evroc", "4.2")]),
        ]
    )
    assert list(days) == ["CSX-H100"]
    first, gap, third = days["CSX-H100"]
    assert first == ["2026-10-20", 2.8665, 2.8, 4.0, 2, "index/1", ["ovhcloud", "verda"]]
    # no fixing that day: the date stays, the value stays empty
    assert gap == ["2026-10-21", None, 2.9, 2.9, 1, "index/2", ["ovhcloud"]]
    assert third == ["2026-10-22", 3.4228, 1.89, 4.2, 2, "index/2", ["evroc", "scaleway"]]


def test_every_artboard_is_a_published_page():
    """An artboard in site/design/ without a folder in PAGES would never be published."""
    design = {p.name for p in (REPO / "site" / "design").glob("*.dc.html")}
    assert design == {name for name, _, _ in site.PAGES}
    folders = [folder for _, folder, _ in site.PAGES]
    assert len(folders) == len(set(folders))
    for name in ("Service.dc.html", "Partners.dc.html", "FreeCompute.dc.html", "About.dc.html"):
        assert name in design


def test_links_between_pages_land_on_a_section_that_exists():
    """A section can move from one page to another: the links to it must follow."""
    pages = {
        p.name: p.read_text(encoding="utf-8") for p in (REPO / "site" / "design").glob("*.dc.html")
    }
    ids = {name: set(re.findall(r'\bid="([\w-]+)"', html)) for name, html in pages.items()}
    for name, html in pages.items():
        for page, anchor in re.findall(r"([A-Z]\w+\.dc\.html)#([\w-]+)", html):
            assert page in pages, f"{name} links to {page}"
            assert anchor in ids[page], f"{name} links to {page}#{anchor}"
        for anchor in re.findall(r'href="#([\w-]+)"', html):
            assert anchor in ids[name], f"{name} links to #{anchor}"


def test_provider_labels_are_published_only_with_their_proof():
    p = {
        "id": "x",
        "name": "X Cloud",
        "status": "sovereign",
        "provisional": False,
        "controller": {"name": "X", "country": "FR"},
        "legal_entity": {"name": "X SAS", "country": "FR", "city": "Paris"},
        "hq": {},
        "health": {},
        "disclosures": [],
        "criteria": [],
        "collection": {"method": "api", "status": "ok", "note": "", "source": None},
        "scope": "europe",
        "sites": [],
        "evidence": [],
        "labels": [
            {"scheme": "ISO 27001", "service": "GPU cloud", "url": "https://example.org/cert"},
            {"scheme": "SecNumCloud"},
        ],
    }
    assert site._provider(p, {})["lab"] == [["ISO 27001", "GPU cloud", "https://example.org/cert"]]
    del p["labels"]
    assert site._provider(p, {})["lab"] == []


def test_failing_source_is_dated_and_explained():
    from compeu.site import _health, _why_failed

    runs = [
        {
            "started_at": "2026-11-01T10:00:00Z",
            "results": [{"provider": "x", "status": "ok", "offers": 4}],
        },
        {
            "started_at": "2026-11-02T10:00:00Z",
            "results": [
                {
                    "provider": "x",
                    "status": "failed",
                    "error": "RuntimeError: the source answered but no price could be read",
                }
            ],
        },
        {
            "started_at": "2026-11-03T10:00:00Z",
            "results": [{"provider": "x", "status": "failed", "error": "HTTP 403"}],
        },
    ]
    h = _health(runs)["x"]
    assert h["failing_since"] == "2026-11-02T10:00:00Z"
    assert h["last_ok"] == "2026-11-01T10:00:00Z"
    assert _why_failed("RuntimeError: the source answered but no price could be read") == "changed"
    assert _why_failed("403 Client Error: Forbidden") == "blocked"
    assert _why_failed("ReadTimeout") == "down"
    runs.append(
        {
            "started_at": "2026-11-04T10:00:00Z",
            "results": [{"provider": "x", "status": "ok", "offers": 5}],
        }
    )
    assert "failing_since" not in _health(runs)["x"]
