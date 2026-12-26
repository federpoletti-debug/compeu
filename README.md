# CompEU

The daily price of European sovereign GPU compute.

CompEU reads the public price lists of GPU cloud providers every day, classifies each
provider as **sovereign** or not by who controls it (legal seat and ultimate owner in
the EU or Switzerland, out of reach of the US CLOUD Act), and publishes:

- **CSX** indices: the median on-demand price per GPU-hour among sovereign providers
  (H100, H200, B200, A100, L40S);
- **CHX** indices: the same for US hyperscalers operating in Europe;
- **CSC-FRONTIER**: how many sovereign providers publicly list frontier GPUs at all.

No price is ever estimated, interpolated or carried forward. When there is not enough
fresh data, the index says so.

## Why now

AI is now part of daily work: in 2026 one EU company in three used it, and seven large
companies in ten ([Eurostat, 15 December 2026](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261215-2)).
Every AI task runs on a GPU, and most AI computing now serves models at work rather than
training ([Deloitte, TMT Predictions 2026](https://www.deloitte.com/us/en/insights/industry/technology/technology-media-and-telecom-predictions/2026/compute-power-ai.html),
a forecast). When the data is about clients, patients or money, that GPU must answer to
European or Swiss law: among EU companies that held back from AI, 55% cite data protection
([Eurostat](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Use_of_artificial_intelligence_in_enterprises)).
CompEU is a broker for that compute: it brings three to five offers from the clouds that
Europe controls, and the provider pays the fee. The daily index is its public record.
Each deal it brokers will also add a closing price to a second index, separate from the
daily one and published only aggregated, anonymous and delayed: the record a competitor
cannot copy.

## The site

The pages are designed in Claude Design and the site runs those designs as they are:
each artboard in `site/design/` is read by `src/compeu/dc.py`, its data snapshot is
replaced with the live ledger, and `site/static/js/dcrun.js` draws it with Preact.
To change the design, change the canvas, copy its artboards into `site/design/`, build
and push: the Site workflow publishes it.

| Page | Address |
|---|---|
| Home: the problem on the map, how it works, what you gain, the contract, how to start | `/` |
| How it works: the clouds, what you get, the fee, the contract, the audit file, the request | `/how-it-works/` |
| Why sovereignty: who controls a cloud, and five questions to test one | `/why/` |
| About: the idea in one picture, what works today, what comes next, the potential | `/about/` |
| GPU prices: every fixing, its history, today's quotes with a check of your own offer, the sources | `/fixings/` |
| Method and rules: who is European, how a price is made, how to check it | `/methodology/` |
| Partners: integrators, clouds, law and audit firms | `/partners/` |
| Free compute: public GPU programmes | `/free-compute/` |
| Data files (JSON, CSV) | `/data/` |

## How it works

```
registry/            who the providers are, the sovereignty rule, the index methodology
  providers.yaml     legal facts per provider (status is computed, never typed)
  rules/             sovereignty-v1.yaml, one file per rule version
  methodology/       index-v1.yaml, one file per methodology version
  gpus.yaml          canonical GPU models and the patterns that recognise them
src/compeu/
  collectors/        one module per provider: fetch() does I/O, parse() is pure
  collect.py         runs the collectors, writes observations and a run record
  fx.py              ECB euro reference rates
  index.py           observations -> daily fixings
  ledger.py          append-only files, hash chains, verification
  anchor.py          daily Bitcoin proof of the chain heads (OpenTimestamps)
  site.py            ledger + design -> static site in dist/
  dc.py              reads the Claude Design artboards the pages are made of
ledger/              the data: append-only, never edited (see below)
state/aws/           cache of AWS price-file versions (avoids re-downloading 180 MB files)
site/
  design/            the pages: Claude Design artboards (.dc.html), copied from the canvas
  static/            pictures, fonts (self-hosted), Preact and the page runtime dcrun.js
  templates/         the HTML shell around each page
.github/workflows/   daily.yml (one collection per UTC day from 05:20, offered hourly; Bitcoin proofs;
                     deploy), site.yml (deploy on design changes), ci.yml
```

### The ledger

Every price is a new line in `ledger/observations/YYYY/YYYY-MM.jsonl`. Each collection
run appends one record to `ledger/runs.jsonl` holding the SHA-256 of the lines it added
and the hash of the previous run. Fixings are chained the same way in
`ledger/fixings.jsonl`. Verbatim source records are stored once per content in
`ledger/snapshots/`. CI rejects any commit that changes an existing ledger line.

Each day the heads of the two chains also go into Bitcoin, with
[OpenTimestamps](https://opentimestamps.org): `ledger/anchors/YYYY-MM-DD.txt` names the
last record of each chain and its hash, and `YYYY-MM-DD.txt.ots` is the proof. The proof
is pending for a few hours, until the calendars' Bitcoin transaction confirms; a later run
completes it. Drop both files on opentimestamps.org to check one. A proof shows the record
existed by that block, not that its prices are right.

```bash
uv run compeu verify                      # recompute every hash, check every anchor
uv run compeu verify --against origin/main  # and check the ledger only grew
```

## Commands

```bash
uv sync                       # Python 3.12 environment
uv run compeu daily          # ECB rates + collection + today's fixings
uv run compeu collect --only scaleway,azure
uv run compeu classify       # sovereignty status of every provider, with the criteria
uv run compeu build          # static site in dist/
uv run compeu alerts         # providers failing 2+ runs in a row
uv run pytest
uv run ruff check . && uv run ruff format .
```

On Windows behind a TLS-inspecting antivirus, add `--system-certs` to `uv sync`; the
collectors already use the operating system's certificate store.

## Sources

| Provider | Status | Source |
|---|---|---|
| Scaleway | sovereign | public product catalogue API |
| OVHcloud | sovereign | public order catalogue API |
| Hetzner | sovereign | public price file (per data centre) + GPU page |
| Verda (DataCrunch) | sovereign (provisional) | public instance-types API |
| Seeweb | sovereign (provisional) | GPU page + its price list |
| Lyceum | sovereign (provisional) | public pricing page |
| UpCloud, Leafcloud, IONOS, CloudFerro | sovereign | public pricing page |
| Koyeb, evroc, STACKIT | sovereign | public price API |
| T Cloud Public (formerly Open Telekom Cloud) | sovereign | public price API |
| Exoscale | control under review, counted by decision (index/2) | public pricing JSON + instance-type API |
| Nebius | control under review, counted by decision (index/2) | public price page |
| AWS | not sovereign | Price List bulk API |
| Microsoft Azure | not sovereign | Retail Prices API |
| Google Cloud | not sovereign | public price API, waiting for its key |
| RunPod | not sovereign, global reference | public GraphQL API |

The other clouds of the registry publish no GPU price list that can be read: they are
classified, but they have no price in the index.

Exchange rates: ECB euro foreign exchange reference rates.

## Adding a provider

1. Add its legal facts to `registry/providers.yaml`, with evidence links.
   `uv run compeu classify` shows the status the rule gives it.
2. Write `src/compeu/collectors/<id>.py` with `fetch()` and a pure `parse()`; register
   it in `collectors/__init__.py`.
3. Add a parse test on a trimmed real response in `tests/test_collectors.py`.

## Licence

Code: MIT. Data: CC BY 4.0. Preact (MIT) and the fonts Cormorant Garamond, Cinzel, Geist and
Geist Mono (OFL) are vendored with their licences in `site/static/`. The buildings and objects
(the temple, server cabinets, price columns, the contract, the key, the gates, the bridge and
the rest) are drawn in code. The map uses Natural Earth (public domain). `site/static/` also
keeps older pictures and 3D scans the pages no longer show, all public domain or CC0 (BnF,
SMK Copenhagen, Musée Saint-Raymond).
