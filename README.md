# Transport NSW Departures for Home Assistant

<p align="center">
  <img src="custom_components/transportnsw_departures/brand/icon@2x.png" width="160" alt="Transport for NSW logo">
</p>

[![Python checks](https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/python-checks.yaml/badge.svg?branch=master)](https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/python-checks.yaml)
[![HACS validation](https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/validate.yaml/badge.svg?branch=master)](https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/validate.yaml)
[![Hassfest](https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/hassfest.yaml/badge.svg?branch=master)](https://github.com/christophersjchow/ha-transportnsw-departures/actions/workflows/hassfest.yaml)
[![Latest release](https://img.shields.io/github/v/release/christophersjchow/ha-transportnsw-departures)](https://github.com/christophersjchow/ha-transportnsw-departures/releases)
[![Release date](https://img.shields.io/github/release-date/christophersjchow/ha-transportnsw-departures)](https://github.com/christophersjchow/ha-transportnsw-departures/releases)
[![Contributors](https://img.shields.io/github/contributors/christophersjchow/ha-transportnsw-departures)](https://github.com/christophersjchow/ha-transportnsw-departures/graphs/contributors)
[![License](https://img.shields.io/github/license/christophersjchow/ha-transportnsw-departures)](https://github.com/christophersjchow/ha-transportnsw-departures/blob/master/LICENSE)
![Home Assistant custom integration](https://img.shields.io/badge/Home%20Assistant-custom%20integration-41BDF5)

This Home Assistant custom integration provides live Transport NSW trip information and exposes each configured journey as a departures-source sensor for the [Departures card](https://github.com/jesmak/departures-card). Its Home Assistant domain is `transportnsw_departures`.

## Upstream and attribution

This repository is a community fork of [andystewart999/ha_transportnsw](https://github.com/andystewart999/ha_transportnsw). It builds on that integration's GUI setup, Home Assistant Config Subentries, journey filtering, and [PyTransportNSWv2](https://pypi.org/project/PyTransportNSWv2/), and adds a departures-card source for each configured journey. The original project and its author remain credited; this fork is maintained independently and is not an official Transport for NSW or Home Assistant project.

Public transport data and the Transport for NSW mark are attributed to Transport for NSW. The mark is included as supplied in the repository's brand assets, following [TfNSW developer brand guidance](https://opendata.prod.transport.nsw.gov.au/developers/resources); it does not imply Transport for NSW sponsorship or endorsement.

## Breaking change for existing installations

Version 4 uses the new `transportnsw_departures` domain. Home Assistant does not transfer config entries between integration domains. Before upgrading, record the API key and journey settings. Remove the old **Transport NSW Mk II** config entry and integration package in HACS, reinstall this repository, then restart Home Assistant and add **Transport NSW Departures** with the API key and journeys again. Removing the old entry deletes its saved settings and entities. Version 4 creates one departure board sensor per journey instead of the older per-trip and optional sensor set; optional location trackers remain. Review dashboard and automation references after setup because the new entity IDs may differ.

## Use
Install the integration through HACS:

1. In **HACS → Integrations**, open the menu and choose **Custom repositories**.
2. Add `https://github.com/christophersjchow/ha-transportnsw-departures` with category **Integration**.
3. Install **Transport NSW Departures** and restart Home Assistant.

You also need a free [Transport NSW Open Data API key](https://opendata.transport.nsw.gov.au/data/user/register). Create an application with the Trip Planner and Realtime Vehicle Positions APIs enabled, then copy its key into the integration setup form. Keep the key private; do not add it to YAML, screenshots, or issue reports.

![Transport NSW Open Data registration and API key page](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/0_apikey.png)

### Add the config entry
From the devices page, click 'Add integration', search for 'Transport NSW Departures' and add it.

![Adding the Transport NSW Departures integration in Home Assistant](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/0_newintegration.png)

Enter the API key and choose how often the integration polls. Set the interval to `0` to let it adjust polling automatically. Automatic mode uses observed API calls per poll and the share of the daily quota assigned to this integration. Transport NSW's default Bronze plan allows 60,000 calls per day and 5 calls per second ([API limits](https://opendata.transport.nsw.gov.au/developers/api-basics)). Other apps using the same API key share that quota.

![Transport NSW integration setup form](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/1_configentry.png)

### Journey subentries
Each monitored route is a separate [journey subentry](https://developers.home-assistant.io/docs/config_entries_index#config-subentries). Add one from the Transport NSW integration page with **Add new journey**. You can add more journeys later or change their settings without re-entering the API key.

The setup form asks for an origin and one or more destinations. You can enter stop names or IDs, choose a Mobile App device tracker as the origin, and optionally create the reverse journey at the same time. The next form lets you choose transport types, an optional journey display name, route or run filters, the maximum number of changes, and how soon a trip must leave. The final forms control polling hours, service alerts, how many trips to retrieve, and optional location trackers. You can revisit these options from the journey subentry at any time.

### Origin and destination
You can specify the origin and destination(s) either by stop ID or the full name of the location.  If you enter the full (or partial) name, for example 'Central Station', the `stop_finder` API call will be called and whatever comes back as the 'best' (as determined by the API) will be used.  Using known stop IDs are obviously less likely to result in the integration choosing the wrong location, but in most cases you'll get what you want the first time.

If you provide multiple destinations for a journey you will get the earliest journey that stops at _any_ of them.  You can also select a Device Tracker as the origin, which obviously means that the origin will change as you move around.

![Journey origin and destination setup](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/2b_subentryoriginanddestination.png)

### Journey filters - transport types
On a per-journey basis you can specify the transport type options that you want to include, for both the first and last legs.. for journeys without a change the last leg is obviously also the first leg and still needs appropriate filters settings.

![Journey transport type filters](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/3_subentryfilters.png)

### Journey filters - changes and run/route filters
To give you time to get to the origin you can specify how far in the future a journey departure time must be to be considered valid.  You can also filter how many changes you're willing to make, and finally there's an optional text filter on the full and short line name (e.g 'T1 North Shore & Western Line', '195').

![Journey route and change filters](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/3b_subentryfilters.png)

### Multiple trips
For each configured journey, choose **Trips to retrieve** from 1 to 6. The API often returns five or six trip options, and filters can reduce that number. This setting controls the number of trip options requested; it does not make one separate Trip Planner call per trip. A larger response may add some real-time vehicle-position lookups when it includes new feeds, so API use can vary, but it does not scale one-for-one with the trip count. Automatic polling adjusts from observed calls per poll; a fixed update interval does not.

Trips are ordered by arrival time at the destination; their first departures can share the same vehicle, so the departure board removes duplicates and orders the remaining services by estimated departure time.

The departure board sensor presents these route-filtered trips in estimated departure-time order. If route alternatives share the same first vehicle, that service appears once. It is not a list of every service leaving the origin.

This is where you can also specify if the journey should only be updated between two periods.  This allows you to potentially reduce your daily API usage quite significantly, with the knock-on benefit that the integration can update more regularly.

### Departure source sensors

Each configured journey creates one departure board sensor. It includes up to the configured number (maximum six) of unique first-vehicle departures, sorted by estimated departure time. The board also includes the next service's occupancy level and per-carriage details as attributes when Transport NSW provides them. When alerts are enabled, their short text is exposed as each departure's `notice` field.

The older per-trip due, polling-status, origin, destination, and optional-detail sensor set has been removed. Optional location device trackers remain available.

## Automatic update interval
At the config entry level you can set the update interval in the traditional fashion, or set it to `automatic`. The integration maintains a rolling average of API calls per poll and uses the remaining daily allocation to choose an interval. If no further polls fit in the allocation, it waits until the configured polling window closes. New journeys are included automatically.

![Integration polling and daily API allocation options](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/1_config_entry_options.png)

When running on `automatic` you can tell the integration how much of the daily allocation it's allowed to use... this can be helpful if you're using the same API key in multiple Home Assistant deployments, where each deployment can be allowed to consume, for example, 48% of the daily allowance.

## Lovelace card
The Departures card's current [source format](https://github.com/jesmak/departures-card/blob/main/docs/departures-format.md) has no occupancy renderer and ignores unknown fields. This integration includes `occupancy` and `occupancy_detail` on each departure, with a top-level copy for the next service. The bundled carriage card can read the same departure board sensor using its `occupancy_detail` attribute, so no separate occupancy sensor is needed. It scales to the vehicle length and can rotate optional sensor states in the top-right corner:

![Custom Lovelace card](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/www/vehicle-occupancy-card.png)

The card fully supports Home Assistant's section view, has a graphical editor and will also be offered as a suggestion in the 'by entity' picker:

![Card suggestion](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/www/card-suggestions.png)

### Departures card
The integration exposes each configured journey through the [departures-card](https://github.com/jesmak/departures-card) source format. Install the card from **Settings → Marketplace** by searching for **Departures card**, then refresh the browser. The card reads the sensors created here; it does not make Transport NSW API calls itself.

If Marketplace is unavailable, install it manually: copy `dist/departures-card.js` from the card's [latest release](https://github.com/jesmak/departures-card/releases) into Home Assistant's `config/www` folder, then add `/local/departures-card.js` as a JavaScript dashboard resource.

The card renders the departures-source entities from this integration. These generic examples are maintained by the [Departures card project](https://github.com/jesmak/departures-card#what-it-shows):

<p>
  <img src="https://raw.githubusercontent.com/jesmak/departures-card/main/docs/images/stop-with-notices-light.png#gh-light-mode-only" width="510" alt="Departures card showing a stop, its next bus, later services and a service notice">
  <img src="https://raw.githubusercontent.com/jesmak/departures-card/main/docs/images/stop-with-notices-dark.png#gh-dark-mode-only" width="510" alt="Departures card showing a stop, its next bus, later services and a service notice">
</p>

<p>
  <img src="https://raw.githubusercontent.com/jesmak/departures-card/main/docs/images/compact-light.png#gh-light-mode-only" width="410" alt="Compact departures card with two stops and their next services">
  <img src="https://raw.githubusercontent.com/jesmak/departures-card/main/docs/images/compact-dark.png#gh-dark-mode-only" width="410" alt="Compact departures card with two stops and their next services">
</p>

Add the journey's generated **departure board** sensor to a card:

```yaml
type: custom:departures-card
entities:
  - entity: sensor.home_to_epping_station_departure_board
  - entity: sensor.home_to_parramatta_station_departure_board
departures: 6
```

Set `Journey display name` in each journey's Transport NSW settings to choose the heading shown by the card. The card's optional `name` field overrides that setting for one dashboard; leave both blank to use the resolved origin stop.

Replace the example entity IDs with the ones Home Assistant creates for your journeys. `Journey display name` sets each heading, an optional card `name` overrides it, and `departures` controls how many services the card shows. Each board contains only the configured destination-filtered trips, not every service departing from the origin. When a journey has transfers, the card's headsign is the configured destination because the Transport NSW trip response does not provide the first leg's headsign separately.

The integration can filter journeys by each Transport NSW type below. The source uses the first leg's mode in the departures card:

| Transport NSW type | Departures-card mode |
| --- | --- |
| Train | `train` |
| Metro | `metro` |
| Light rail | `tram` |
| Bus, Coach, School bus | `bus` |
| Ferry | `ferry` |
| Walk or an unrecognized type | `other` |

When a walking leg has no line name, the card can show its mode icon in place of a line badge.

## Development

The departures adapter, journey-data helpers, and polling calculations are pure Python, so their tests run without Home Assistant or a Transport NSW API key. CI enforces 100% statement coverage for those modules; Home Assistant runtime wrappers and network calls are outside this threshold.

```sh
python -m pip install -r requirements_test.txt
coverage run --include='*/custom_components/transportnsw_departures/departures.py,*/custom_components/transportnsw_departures/data_utils.py,*/custom_components/transportnsw_departures/polling_utils.py' -m unittest discover -s tests -v
coverage report --include='*/custom_components/transportnsw_departures/departures.py,*/custom_components/transportnsw_departures/data_utils.py,*/custom_components/transportnsw_departures/polling_utils.py' --fail-under=100
ruff check custom_components/transportnsw_departures tests scripts
ruff format --check custom_components/transportnsw_departures tests scripts
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow and release steps.

## Releases

Use Conventional Commit pull request titles; CI validates them and release automation uses the resulting commit messages to generate categorized notes. Bump the manifest version, merge it, push the matching `vX.Y.Z` tag, and run the **Release** workflow. The workflow checks the tag, generates notes from the commits since the previous version tag, reruns tests and validators, and publishes the GitHub release. The first release uses the baseline recorded in `scripts/release-baseline.txt`. The historical manual changelog is archived in [CHANGELOG-legacy.md](CHANGELOG-legacy.md).

