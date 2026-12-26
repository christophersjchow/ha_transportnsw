# Transport NSW Departures

<p align="center">
  <img src="custom_components/transportnsw_departures/brand/icon@2x.png" width="128" alt="Transport for NSW logo">
</p>

<p align="center">
  <strong>Live NSW public transport departures in Home Assistant.</strong><br>
  Build a departure board for the journeys you take.
</p>

<p align="center">
  <a href="https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/python-checks.yaml"><img src="https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/python-checks.yaml/badge.svg?branch=master" alt="Python checks"></a>
  <a href="https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/validate.yaml"><img src="https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/validate.yaml/badge.svg?branch=master" alt="HACS validation"></a>
  <a href="https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/hassfest.yaml"><img src="https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/hassfest.yaml/badge.svg?branch=master" alt="Hassfest"></a>
  <a href="https://github.com/christophersjchow/ha-transportnsw-departures/releases"><img src="https://img.shields.io/github/v/release/christophersjchow/ha-transportnsw-departures" alt="Latest release"></a>
  <a href="https://github.com/christophersjchow/ha-transportnsw-departures/blob/master/LICENSE"><img src="https://img.shields.io/github/license/christophersjchow/ha-transportnsw-departures" alt="License"></a>
</p>

This custom integration turns saved Transport NSW journeys into Home Assistant departure-board sensors. It works with the [Departures card](https://github.com/jesmak/departures-card), so your dashboard can show upcoming services, delays, and notices without the card making API requests.

<p align="center">
  <img src="https://raw.githubusercontent.com/jesmak/departures-card/main/docs/images/stop-with-notices-light.png#gh-light-mode-only" width="480" alt="Example Departures card in light theme">
  <img src="https://raw.githubusercontent.com/jesmak/departures-card/main/docs/images/stop-with-notices-dark.png#gh-dark-mode-only" width="480" alt="Example Departures card in dark theme">
</p>

<p align="center"><sub>Example card screenshots from the Departures card project; the displayed journeys are sample data.</sub></p>

## Features

- Configure multiple journeys from a stop, a Home Assistant device-tracker location, or a named destination.
- Filter by transport mode, route, run, and number of changes.
- Show up to six upcoming, distinct first services for each journey.
- Include live arrival estimates, occupancy, carriage details, and service notices when Transport NSW provides them.
- Give each journey a display name that can be overridden in the dashboard.
- Use automatic polling to balance update frequency against the API allowance shared by your API key.

## Requirements

- Home Assistant with HACS.
- A [Transport NSW Open Data API key](https://opendata.transport.nsw.gov.au/data/user/register) with the **Trip Planner** and **Realtime Vehicle Positions** APIs enabled.

Keep the API key in the integration setup form. Do not put it in YAML, screenshots, or issue reports.

## Install

1. In **HACS → Integrations**, open the menu and choose **Custom repositories**.
2. Add `https://github.com/christophersjchow/ha-transportnsw-departures` with category **Integration**.
3. Install **Transport NSW Departures** and restart Home Assistant.
4. Open **Settings → Devices & services → Add integration**, search for **Transport NSW Departures**, and enter your API key.

## Configure a journey

From the integration page, choose **Add new journey**. Set an origin and one or more destinations, then choose the modes and filters that suit the trip. You can add journeys later without entering the API key again.

Origins and destinations can be stop names or IDs. A device tracker can supply a changing origin, and the setup flow can create the reverse journey for you. Optional journey settings include a display name, route and run filters, maximum changes, trip count, alerts, and polling hours.

Set the integration update interval to `0` to use automatic polling. The coordinator adjusts the interval using the calls observed during polling and the daily allowance assigned to this integration. Other apps using the same API key share that allowance.

The **Trips to retrieve** setting controls how many trip options the integration asks the planner for, up to six. It does not make one separate Trip Planner call for every trip. A larger result can still require additional real-time lookups, so API use depends on the returned services.

## Add a dashboard card

Install **Departures card** from **Settings → Marketplace**, then refresh the browser. Add a card using the departure-board sensor created for each journey:

~~~yaml
type: custom:departures-card
entities:
  - entity: sensor.home_to_epping_station_departure_board
  - entity: sensor.home_to_parramatta_station_departure_board
departures: 6
~~~

Replace the example entity IDs with the ones Home Assistant creates. Set **Journey display name** in the integration to choose a heading; the card's optional `name` overrides it for that dashboard.

Each board contains trips matching the configured destination and filters. When alternatives share the same first vehicle, that service appears once. It is not a list of every service leaving the origin.

If Marketplace is unavailable, download `dist/departures-card.js` from the card's [latest release](https://github.com/jesmak/departures-card/releases), place it in Home Assistant's `config/www` directory, and add `/local/departures-card.js` as a dashboard resource.

### Supported card modes

The card uses the first public-transport leg of each trip:

| Transport NSW mode | Departures card mode |
| --- | --- |
| Train | `train` |
| Metro | `metro` |
| Light rail | `tram` |
| Bus, coach, school bus | `bus` |
| Ferry | `ferry` |
| Walking or another type | `other` |

### Occupancy

When available, the departure board sensor exposes occupancy for the next service and for each returned departure. The integration also includes a carriage occupancy card that reads the same sensor's `occupancy_detail` attribute.

<img src="https://raw.githubusercontent.com/andystewart999/ha_integration_resources/main/documentation/ha_transportnsw/www/vehicle-occupancy-card.png" width="540" alt="Vehicle occupancy card showing carriage-level occupancy">

## Map feeds

This version creates departure-board sensors; it does not yet publish live map feeds. Map support is being explored as a separate feature.

## Upgrade from version 3

Version 4 changed the Home Assistant domain to `transportnsw_departures`. Home Assistant does not transfer config entries between integration domains. Before upgrading, record your API key and journey settings. Remove the old **Transport NSW Mk II** config entry and HACS package, reinstall this repository, restart Home Assistant, then add **Transport NSW Departures** and configure the journeys again.

Version 4 creates one departure-board sensor per journey instead of the older per-trip and optional sensor set; optional location trackers remain. Review dashboards and automations after setup because entity IDs may differ.

## Upstream and attribution

This repository is an independently maintained fork of [andystewart999/ha_transportnsw](https://github.com/andystewart999/ha_transportnsw). It builds on that integration's setup flow, journey filtering, and [PyTransportNSWv2](https://pypi.org/project/PyTransportNSWv2/), and adds departure-board sensors. The upstream project and its author remain credited. This is not an official Transport for NSW or Home Assistant project.

Public transport data and the Transport for NSW mark are attributed to Transport for NSW. The mark is included as supplied in the repository brand assets, following [TfNSW developer brand guidance](https://opendata.prod.transport.nsw.gov.au/developers/resources); it does not imply sponsorship or endorsement.

## Development

The departures adapter, journey-data helpers, and polling calculations are pure Python. CI runs offline tests for those modules and enforces 100% statement coverage for them; Home Assistant runtime wrappers and network calls are outside that coverage threshold.

~~~sh
python -m pip install -r requirements_test.txt
coverage run --include='*/custom_components/transportnsw_departures/departures.py,*/custom_components/transportnsw_departures/data_utils.py,*/custom_components/transportnsw_departures/polling_utils.py' -m unittest discover -s tests -v
coverage report --include='*/custom_components/transportnsw_departures/departures.py,*/custom_components/transportnsw_departures/data_utils.py,*/custom_components/transportnsw_departures/polling_utils.py' --fail-under=100
ruff check custom_components/transportnsw_departures tests scripts
ruff format --check custom_components/transportnsw_departures tests scripts
~~~

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow.

## Releases

Use Conventional Commit pull-request titles such as `feat: add a journey option` or `fix: handle missing trips`; CI checks the title. Bump the version in `custom_components/transportnsw_departures/manifest.json`, merge the change, and push the matching `vX.Y.Z` tag. The **Release** workflow validates the version, reruns checks, and publishes a GitHub release with notes generated from merged pull requests. No manual changelog entry is needed. The pre-fork changelog is archived in [CHANGELOG-legacy.md](CHANGELOG-legacy.md).
