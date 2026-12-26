# Transport NSW MkII
[![Last release version](https://img.shields.io/github/v/release/christophersjchow/ha_transportnsw)](https://github.com/christophersjchow/ha_transportnsw/releases)
[![Last release date](https://img.shields.io/github/release-date/christophersjchow/ha_transportnsw)](https://github.com/christophersjchow/ha_transportnsw/releases)
[![Contributors](https://img.shields.io/github/contributors/christophersjchow/ha_transportnsw)](https://github.com/christophersjchow/ha_transportnsw/graphs/contributors)
[![Project license](https://img.shields.io/github/license/christophersjchow/ha_transportnsw)](https://github.com/christophersjchow/ha_transportnsw/blob/master/LICENSE)
![type](https://img.shields.io/badge/type-custom_component-forestgreen.svg)



A Home Assistant custom component to provide real-time Transport NSW journey information

This fork maintains [andystewart999/ha_transportnsw](https://github.com/andystewart999/ha_transportnsw), retains the `ha_transportnsw` integration domain, and exposes each configured journey as a [departures-card](https://github.com/jesmak/departures-card) compatible sensor.

## Upstream history
The upstream integration was initially inspired by Home Assistant's built-in [Transport NSW](https://www.home-assistant.io/integrations/transport_nsw/) integration and was later rewritten with a GUI setup and Home Assistant [Config Subentries](https://developers.home-assistant.io/blog/2025/02/16/config-subentries/).  It uses the upstream author's modified [PyTransportNSWv2 library](https://pypi.org/project/PyTransportNSWv2/) and is distributed through [HACS](https://github.com/hacs/integration). This fork preserves that integration and adds the departures-card sensor format.

## Use
Install the integration through HACS:

1. Add `https://github.com/christophersjchow/ha_transportnsw` as a custom repository with category `Integration`.
2. Install **Transport NSW Mk II** from HACS and restart Home Assistant.

You also need a free Transport NSW Open Data API key. [Register](https://opendata.transport.nsw.gov.au/data/user/register), create an application with the Trip Planner and Realtime Vehicle Positions APIs enabled, and copy its key into the integration setup form.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/0_apikey.png)

### Add the config entry
From the devices page, click 'Add integration', search for 'Transport NSW Mk II' and add it.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/0_newintegration.png)

Enter the API key and choose how often the sensors update. The default is every 60 seconds; set the interval to `0` to let the integration automatically adjust its polling rate. Diagnostic sensors track API calls per day and the average calls per poll across all journeys. Transport NSW's default Bronze plan allows 60,000 calls per day and 5 calls per second ([API limits](https://opendata.transport.nsw.gov.au/developers/api-basics)). Automatic mode uses the observed calls per poll and the daily allocation percentage you set in the integration options. Other apps using the same API key share that quota.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/1_configentry.png)

### Journey subentries
Each journey is a [subentry](https://developers.home-assistant.io/docs/config_entries_index#config-subentries) and has its own journey-specific set of options.  Journey-specific options can be chosen at the time of creation or at any time afterwards.  Each config flow page has a detailed explanation of the options it provides, including filtering based on your preferred transport types (train, bus, etc).

### Origin and destination
You can specify the origin and destination(s) either by stop ID or the full name of the location.  If you enter the full (or partial) name, for example 'Central Station', the `stop_finder` API call will be called and whatever comes back as the 'best' (as determined by the API) will be used.  Using known stop IDs are obviously less likely to result in the integration choosing the wrong location, but in most cases you'll get what you want the first time.

If you provide multiple destinations for a journey you will get the earliest journey that stops at _any_ of them.  You can also select a Device Tracker as the origin, which obviously means that the origin will change as you move around.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/2b_subentryoriginanddestination.png)

### Journey filters - transport types
On a per-journey basis you can specify the transport type options that you want to include, for both the first and last legs.. for journeys without a change the last leg is obviously also the first leg and still needs appropriate filters settings.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/3_subentryfilters.png)

### Journey filters - changes and run/route filters
To give you time to get to the origin you can specify how far in the future a journey departure time must be to be considered valid.  You can also filter how many changes you're willing to make, and finally there's an optional text filter on the full and short line name (e.g 'T1 North Shore & Western Line', '195').

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/3b_subentryfilters.png)

### Multiple trips
For each configured journey, request 1-6 trips from Transport NSW. The API usually returns at most five or six trips, and filters can reduce that number. Trips are ordered by arrival time at the destination; their first departures can share the same vehicle, so the departure board removes duplicates and orders the remaining services by estimated departure time.

The departure board sensor presents these route-filtered trips in estimated departure-time order. If route alternatives share the same first vehicle, that service appears once. It is not a list of every service leaving the origin.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/4_subentryalertsandtrips.png)

This is where you can also specify if the journey should only be updated between two periods.  This allows you to potentially reduce your daily API usage quite significantly, with the knock-on benefit that the integration can update more regularly.

### Default sensors
Each configured journey creates one 'due' sensor per retrieved trip, showing minutes until departure, and one 'departure board' sensor in the departures source format. The board includes up to the configured number (maximum six trips) of unique first-vehicle departures, sorted by estimated departure time. If the origin is itself a device tracker, a device tracker sensor showing the location of the first leg is also shown by default. Other sensors remain optional; the vehicle occupancy card needs at least ```first/last leg occupancy detail```.

### Alerts
You can choose to include an alerts sensor based on various filters.  If the journey has any alerts that meet your filter, the highest alert is shown.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/5_subentryalertdetail.png)

### Additional sensors
There are many additional sensors that are available if required, which can be selected when you create a new journey or at any time afterwards.  Origin/destination names, exact stops or platforms, the number of changes, the vehicle type - pretty much everything that the API returns can be included.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/6b_subentrysensordetail.png)

### Attributes 
Some of the sensors have their own additional attributes:

- Changes: The state of this sensor is the number of changes within the journey.  The ```stops``` attribute contains a simple comma-separated list of origin, destination and stations where there is a change.  The ```detailed stops``` attribute is a dictlist that includes every relevant (origin, changes, destination) stop on the journey, plus the locations of the first leg and last leg vehicles (if available).
- Occupancy:  The state of this sensor is the general vehicle occupancy level, if available.  The ```occupancy detail``` attribute contains a dictlist of per-carriage occupancy detail, if available.
- Occupancy detail:  The state of this sensor is a glyph-based representation of the per-carriage occupancy, if available.  The ```occupancy detail``` attribute contains the same information as the Occupancy sensor's ```occupancy detail``` attribute.
- Alerts: The state of this sensor is the highest alert returned by the API.  The attributes are the full JSON dump of the alert details, which can be processed by your automations or template sensors as required.
- Device tracker: The stop name and ID are included.

## Automatic update interval
At the config entry level you can set the update interval in the traditional fashion, or set it to `automatic`.  The integration maintains a rolling average of how many API calls are used at each poll - when on automatic that information, along with how many API calls are left from the daily allocation and how far through the day it is, to determine an appropriate update interval.  If new journeys are created or removed they will be catered for automatically.

![Alt text of the image](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/1_config_entry_options.png)

When running on `automatic` you can tell the integration how much of the daily allocation it's allowed to use... this can be helpful if you're using the same API key in multiple Home Assistant deployments, where each deployment can be allowed to consume, for example, 48% of the daily allowance.

## Lovelace card
A custom Lovelace card is included for your dashboards.  It shows per-carriage detailed occupancy in the same style as the Transport NSW train information boards, and scales automatically depending on the length of the vehicle and the number of carriages or equivalent that it has.  As well as showing occupancy detail you can optionally select one or more sensor states to show in the top-right corner of the card, rotating through each one at a rate of your choosing:

![Custom Lovelace card](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/www/vehicle-occupancy-card.png)

The card fully supports Home Assistant's section view, has a graphical editor and will also be offered as a suggestion in the 'by entity' picker:

![Card suggestion](https://github.com/andystewart999/ha_integration_resources/blob/main/documentation/ha_transportnsw/www/card-suggestions.png)

### Departures card
The integration exposes each configured journey through the [departures-card](https://github.com/jesmak/departures-card) source format. Install that custom card separately, then add the journey's generated 'departure board' sensor:

```yaml
type: custom:departures-card
entities:
  - entity: sensor.home_to_epping_station_departure_board
    name: To Epping Station
  - entity: sensor.home_to_parramatta_station_departure_board
    name: To Parramatta Station
departures: 6
```

Each journey can set an optional `Journey display name` in the Transport NSW settings. If a dashboard card entity has no `name`, the card uses this value as its heading. A dashboard `name` overrides the plugin name for that card. Leave the plugin field blank to use the resolved origin stop.

Replace the example entity IDs with the ones Home Assistant creates for your journeys. `name` gives each stop a clear heading in the card; `departures` controls how many services the card shows. Each board contains only the configured destination-filtered trips, not every service departing from the origin. When a journey has transfers, the card's headsign is the configured destination because the Transport NSW trip response does not provide the first leg's headsign separately.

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

The departures payload adapter is pure Python, so its tests run without Home Assistant or a Transport NSW API key. They enforce 100% statement coverage for that adapter; the integration's Home Assistant runtime and network calls are not covered by this threshold.

```sh
python -m pip install -r requirements_test.txt
coverage run --include='*/custom_components/ha_transportnsw/departures.py' -m unittest discover -s tests -v
coverage report --include='*/custom_components/ha_transportnsw/departures.py' --fail-under=100
ruff check custom_components/ha_transportnsw tests scripts
ruff format --check custom_components/ha_transportnsw tests scripts
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow and release steps.

## Releases

Update `custom_components/ha_transportnsw/manifest.json` and add a matching version heading and notes to `CHANGELOG.md`. Merge the change, push the `vX.Y.Z` tag, then run the **Release** workflow with that tag. The workflow checks the tag against the manifest and changelog, reruns tests, lint, HACS validation, and hassfest, then publishes the GitHub release using the changelog notes. HACS uses the repository's releases when offering integration versions.


