# Live map feed design

## Status

The integration currently publishes departure-board sensors, not map-feed sensors. This note records the first implementation scope and the patterns worth reusing from the two reference integrations.

## Useful patterns from the reference code

- **Separate the feed adapter from API polling.** Both integrations have small feed builders that turn parsed data into GeoJSON. The transit project keeps route parsing/progress math in pure helpers and keeps MQTT/API work in coordinators.
- **Use stable GeoJSON feature IDs.** The map card can then move an existing marker between updates and keep its details open.
- **Cache route geometry by trip.** The transit integration fetches missing routes in the background, retains routes only for trips still present, and backs off when route lookups fail. That avoids refetching route data every sensor refresh.
- **Keep large map data out of recorder history.** The map-feed contract requires integrations to put `geojson` in `_unrecorded_attributes`.
- **Make a route-ahead line belong to its vehicle point.** The map card can draw it only when a user selects that vehicle. A line marked `ahead: true` starts at the vehicle, includes remaining stops, and avoids filling the map with every route at once.

The relevant references are [Digitransit Live](https://github.com/jesmak/digitransit_live), [Digitraffic Live](https://github.com/jesmak/digitraffic_live), and the [map-feed-card format](https://github.com/jesmak/map-feed-card/blob/main/docs/map-feed-format.md).

## What the current integration already has

Each journey coordinator already retrieves live vehicle coordinates, trip identifiers, line/run details, and departure estimates through `PyTransportNSWv2`. The departures adapter turns that normalized response into the current sensor attributes.

The normalized library response does not include each leg's route path or all of its stops. It reduces the Trip Planner response to the fields needed by a departure board. A map cannot draw the requested path from the current sensor data alone.

## First useful version

Create one map-feed sensor for each configured journey. A feed should include up to that journey's configured number of distinct first-leg services:

- Add a Point feature only when that service has a current real-time vehicle coordinate.
- Add a route-ahead LineString for the selected vehicle when route geometry and ordered stops are available.
- Include delay, service name, destination, update time, and useful stop details in feature properties.
- Keep IDs stable for the same trip across refreshes, using the journey subentry and stable Transport NSW trip/run identifiers.
- Omit stale or missing positions instead of drawing a scheduled stop as if it were the vehicle.
- Publish the Map Feed version, transit feed type, required data attribution, and a GeoJSON FeatureCollection.
- Put `geojson` in `_unrecorded_attributes`; update the sensor only when the feature data changes.

The feed should use the existing journey coordinator and configured trip limit. The map card should consume this sensor; the integration should not bundle or call a dashboard card.

## Route data and API calls

Prefer carrying the selected first-leg geometry and ordered stops through the existing trip-planner response. That avoids an extra request per refresh and keeps automatic polling's API-call estimate accurate. The likely boundary is a small, optional field in the normalized `PyTransportNSWv2` result, with parsing and rendering kept in this integration's own pure modules.

If the dependency cannot expose that response data, any route-only enrichment must be cached and its API calls included in the coordinator's quota calculations. Do not make one untracked raw Trip Planner request for every configured journey on every update.

Route-ahead geometry should follow the route's shape from the live vehicle to its next stops. The reference transit code uses route projection and progress math for loops and repeated streets; a straight line from origin to destination is not a useful substitute.

## Transport NSW handling

The Trip Planner API returns path coordinates in each leg's `coords` field and ordered vehicle stops in `stopSequence`. The current request already uses its normalized result for departure data, but the dependency drops those fields. Its `coords` are latitude/longitude pairs and must be converted to GeoJSON longitude/latitude order. On-Demand bus legs are a special case: Transport NSW says to show the service coverage zone instead of the returned route line. The first version should omit that leg's line unless the zone polygon is available.

Use Transport NSW's published attribution and GeoJSON coordinate order `[longitude, latitude]`. Avoid rendering a point when no real-time coordinate is supplied.

## Implementation sequence

1. Confirm which supported journey responses include route geometry, ordered stops, a stable trip ID, and a real-time location in the same poll.
2. Add pure parsers for the route response and pure builders for Map Feed features.
3. Add a coordinator-backed sensor per journey, with no API work in entity properties.
4. Add coverage for route parsing, route progress, stable feature IDs, missing/stale positions, and On-Demand suppression.
5. Add the map card setup instructions and screenshots after the sensor has been tried in Home Assistant.

## Acceptance criteria

- The existing departures sensor and polling schedule keep working.
- The map feed shows a live vehicle point and the route ahead for a supported journey.
- Selecting a vehicle reveals its route-ahead line and ordered stops without cluttering the default map.
- A missing/stale real-time position is not presented as live.
- Route feature IDs stay stable, coordinates are GeoJSON `[longitude, latitude]`, and the large GeoJSON attribute is not recorded.
- Any additional route data request is cached, quota-counted, and reflected in the automatic interval calculation.

## References

- [Transport NSW developer documentation](https://opendata.transport.nsw.gov.au/developers/documentation)
- [Transport NSW Trip Planner API manual](https://opendata.transport.nsw.gov.au/sites/default/files/2024-10/Trip%20Planner%20API%20manual-opendataproduction%20v3.2_0.pdf)
- [PyTransportNSWv2](https://github.com/andystewart999/TransportNSWv2)
- [Map Feed format](https://github.com/jesmak/map-feed-card/blob/main/docs/map-feed-format.md)
- [Digitransit Live route implementation](https://github.com/jesmak/digitransit_live/tree/main/custom_components/digitransit_live)
- [Digitraffic Live feed implementation](https://github.com/jesmak/digitraffic_live/tree/main/custom_components/digitraffic_live)
