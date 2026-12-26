# Changelog

## 4.0.0

- Breaking: rename the Home Assistant integration domain to `transportnsw_departures` and the component folder to match. Existing config entries must be recreated; entity IDs may change.
- Rename the integration display name to Transport NSW Departures.
- Preserve the existing vehicle occupancy dashboard resource URL while the integration domain changes.
- Remove the legacy per-trip and optional sensor entities; each journey now creates one departures-source sensor, with optional location trackers retained.
- Add next-service and per-departure occupancy attributes, and map service alert text to the Departures card notice field.

## 3.4.0

- Allow a per-journey departures-card name, with a dashboard card name remaining an override.

## 3.3.0
- Allow requesting up to six trips per configured journey, matching the practical limit of the Transport NSW trip planner.
- Cover every configured transport type in departures-card source tests, including walking and unknown values.
- Document mode presentation and named journey headings in the departures-card example.
- Pin GitHub Actions and enable weekly Dependabot updates for workflow and Python dependencies.
