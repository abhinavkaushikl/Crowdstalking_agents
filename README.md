<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img alt="Crowdstalking_agents: simulated devices on a 4x4 detector grid, a panic flag, and an agent pipeline whose actions are all mocked" src="assets/banner-dark.svg">
  </picture>
</p>

<p align="center">
  <img src="assets/badges/detector.svg" alt="detector: plain statistics">
  <img src="assets/badges/grid.svg" alt="grid: 4x4 cells">
  <img src="assets/badges/actions.svg" alt="actions: all mocked">
  <img src="assets/badges/cities.svg" alt="cities: Frankfurt and Berlin">
  <img src="assets/badges/llm.svg" alt="LLM: Groq free tier">
</p>

<p align="center"><b>
  <a href="#what-it-does">What it does</a> ·
  <a href="#components">Components</a> ·
  <a href="#data-flow">Data flow</a> ·
  <a href="#the-map-and-the-case-studies">Map and cases</a> ·
  <a href="#data-not-in-this-repo">Data</a> ·
  <a href="#setup">Setup</a> ·
  <a href="#running">Running</a>
</b></p>

# Crowdstalking_agents

A map-based location intelligence and crowd-monitoring platform: draw a polygon to see
what's inside it (streets/shops), simulate a city's live population, detect crowd
anomalies (panic/riots) from that telemetry with plain statistics, and react to detected
incidents with an agentic pipeline.

Everything runs locally/offline except the explicitly wired free-tier APIs (Nominatim,
Reddit, Google Custom Search, Groq). **Every outward "action" tool is mocked** — nothing
places a real call, sends a real email/SMS, or posts anywhere real.

Further docs: [`ARCHITECTURE.md`](ARCHITECTURE.md) (how the pieces connect),
[`DECISIONS.md`](DECISIONS.md) (why things are built this way),
[`PROGRESS.md`](PROGRESS.md) (what's done / next).

## What it does

<table>
<tr>
<td width="50%" valign="top">

**🗺️ Draw and look up**

Draw a polygon on the map and see the streets and shops inside it, from an offline OSM index
(25 s down to 0.4 s per lookup). (`map-app/`, `osm-extract/`)

</td>
<td width="50%" valign="top">

**👥 Simulate a city**

Up to 10,000 devices move along real streets as normal traffic, with optional forced panic or
protest incidents for testing. (`simulation/`)

</td>
</tr>
<tr>
<td width="50%" valign="top">

**📐 Detect with statistics**

A fixed 4x4 grid, proportion and z-score tests, and a 3-tick persistence filter. No trained
model, so every flag is auditable. (`social-media-sentiment-agent/`)

</td>
<td width="50%" valign="top">

**🛡️ React, never act**

An agent pipeline gathers context and searches for live intelligence. Every outward action
(call, alert, email, post) returns a fake confirmation. (`crowd-monitoring-agent/`)

</td>
</tr>
</table>

## Components

| Folder | Language | Purpose |
|---|---|---|
| `map-app/` | Node/Express | Map UI (MapLibre GL), polygon drawing, city search, "Live" device overlay, "Citizen.AI" incident panel |
| `osm-extract/` | Python | `extract.py` — polygon → streets/shops lookup over an OSM extract |
| `simulation/` | Python | `live_position_simulator.py` — simulates N devices as a city's population |
| `social-media-sentiment-agent/` | Python | `crowd_anomaly_agent.py` — the crowd-anomaly detector (not social-media based; folder name is legacy) |
| `crowd-monitoring-agent/` | Python | Agentic response pipeline: context gathering → live intelligence search → mocked dispatch |
| `cases/` | Python | Scenario studies and their rendered reports/snapshots |

## Data flow

`live_position_simulator.py` → `live_positions.json` → `crowd_anomaly_agent.py` →
`crowd_risk.json` → (`map-app`'s Citizen.AI panel, manual) **and**
(`crowd-monitoring-agent/poller.py`, automatic) → `crowd_monitoring_output.json`.

## The map and the case studies

The detector divides Frankfurt into a fixed 4x4 grid. This map is that grid, with the three
case-study incidents placed at the coordinates in their reports. It is a schematic with no
basemap; the live map in `map-app/` is the real MapLibre one.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/map-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/map-light.svg">
    <img alt="The 4x4 detector grid over Frankfurt with the concert_panic, riot and mass_dispersal incidents marked" src="assets/map-dark.svg" width="70%">
  </picture>
</p>

Each case is a randomized scenario run through the detector's algorithm and scored against
ground truth the detector never sees. These are the snapshots the case runner drew: dots are
devices (red driving, blue walking, grey stationary), and the tinted cell is where the incident
really happened.

<p align="center">
  <a href="cases/concert_panic/report.md"><img src="cases/concert_panic/snapshot.svg" width="32%" alt="concert_panic snapshot"></a>
  <a href="cases/mass_dispersal/report.md"><img src="cases/mass_dispersal/snapshot.svg" width="32%" alt="mass_dispersal snapshot"></a>
  <a href="cases/riot/report.md"><img src="cases/riot/snapshot.svg" width="32%" alt="riot snapshot"></a>
</p>

### Read these results with care

Every case report shows **0% recall**, and the aggregate run (31 injected incidents) detected 0
of them and raised 31 false flags ([`cases/INDEX.md`](cases/INDEX.md)). That does not describe the
live detector. [`DECISIONS.md`](DECISIONS.md) records that `cases/case_runner.py` is a separate
offline copy of the detector with its own old constants, and it was **not** updated when the live
detector changed to a z-score threshold. In-process runs against the current detector are
recorded in [`PROGRESS.md`](PROGRESS.md) as 8 of 8 protest seeds and 5 of 5 panic seeds detected,
with no flags on no-incident controls. Until the case runner is brought back in line, treat the
case numbers as a known gap, not a measurement.

## Data not in this repo

Large source and generated data is gitignored (~1.2 GB; several files exceed GitHub's
100 MB limit). Recreate it as follows.

**1. OSM extracts** — `osm-extract/data/*.osm.pbf`

Download the regional extracts named in [`osm-extract/regions.json`](osm-extract/regions.json)
(`Frankfurt.osm.pbf`, `Berlin.osm.pbf`) from a provider such as
[Geofabrik](https://download.geofabrik.de/) or [BBBike](https://download.bbbike.org/osm/)
and place them in `osm-extract/data/`.

**2. Street/place indexes** — `osm-extract/data/*.index.json`

Built once per city from the `.pbf`:

```bash
cd osm-extract
python3 -I extract.py --pbf data/Frankfurt.osm.pbf --build-index data/Frankfurt.index.json
python3 -I extract.py --pbf data/Berlin.osm.pbf    --build-index data/Berlin.index.json
```

**3. Synthetic population datasets** — `simulation/*.csv`

```bash
cd simulation
python3 -I generate_synthetic_subscribers.py
python3 -I generate_location_pings.py
```

Runtime output (`live_positions.json`, `crowd_risk.json`, `crowd_monitoring_output.json`,
`*.log`) is regenerated by simply running the pipeline, and is also gitignored.

## Setup

```bash
# Python deps
pip install -r crowd-monitoring-agent/requirements.txt

# Node deps for the map UI
cd map-app && npm install

# API keys (all optional; stage 1 of the response pipeline needs none)
cp crowd-monitoring-agent/.env.example crowd-monitoring-agent/.env
# then fill in the values -- see .env.example for where each free-tier key comes from
```

## Running

Four terminals:

```bash
# 1. simulate a city (10k devices, normal traffic + a forced incident for testing)
cd simulation && python3 -I live_position_simulator.py --devices 10000 --tick 2 \
  --force-protests 1 --force-protest-at 8 --force-protest-radius-km 4.2

# 2. the detector
cd social-media-sentiment-agent && python3 -I crowd_anomaly_agent.py

# 3. the map UI -> http://localhost:3000
cd map-app && node server.js

# 4. the agentic response pipeline
cd crowd-monitoring-agent && python3 -I poller.py
```

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/footer-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/footer-light.svg">
    <img alt="" src="assets/footer-dark.svg">
  </picture>
</p>
