# Agent guide

This repository is an independently maintained Home Assistant fork of [`andystewart999/ha_transportnsw`](https://github.com/andystewart999/ha_transportnsw), focused on publishing Transport NSW journeys in the `departures-card` source format. Keep the upstream credit visible in user-facing documentation.

## Boundaries

- Keep the Home Assistant integration domain and component path as `ha_transportnsw`. The repository name changed; the integration domain did not.
- Do not change existing config-entry or entity identity as part of unrelated work. Preserve stored subentry data and make new options optional when possible.
- Keep Transport NSW branding and attribution faithful to the official supplied assets. Do not redraw, recolor, or imply agency sponsorship.
- Do not add API keys, account tokens, Home Assistant credentials, or live household data to the repository, tests, logs, or screenshots.

## Code map

- `custom_components/ha_transportnsw/` is the Home Assistant integration.
- `coordinator.py` manages polling and quota-aware intervals; keep API work there rather than in entity properties.
- `subentry_flow.py` and `translations/en.json` define per-journey setup and options. Keep user-facing help in the translation file.
- `departures.py` is the pure adapter from `PyTransportNSWv2` journey data to the departures-card source format. `data_utils.py` contains pure helpers for reading coordinator results. `polling_utils.py` holds deterministic poll-window and quota calculations, and `sensor_options.py` selects optional sensor profiles. Keep these pure decisions independent of Home Assistant entities and runtime state.
- `sensor.py` exposes the adapter output and the integration's other sensors.
- `tests/` contains offline tests. Use representative fixtures; tests must not call Transport NSW or require a running Home Assistant instance.
- `README.md` is the user setup guide. `CONTRIBUTING.md` documents local checks and release steps.

## Change workflow

- Before changing behavior, inspect the full data path and current config flow so new settings stay compatible with existing entries.
- For a feature branch stacked on another open PR, branch from that PR's head and target the child PR at the parent branch. State the parent PR in the description. Once the parent merges, retarget the child to `master` and update it against the new base.
- Update `CHANGELOG.md` for user-facing changes. A release version in `custom_components/ha_transportnsw/manifest.json` must have a matching changelog section and `vX.Y.Z` tag.
- Keep GitHub Actions pinned to full commit SHAs. CI runs Python checks, HACS validation, hassfest, and the 100% statement-coverage gate for the isolated pure-Python logic modules.

## Local checks

Install the test requirements with `python -m pip install -r requirements_test.txt`, then run:

```sh
coverage run --include='*/custom_components/ha_transportnsw/departures.py,*/custom_components/ha_transportnsw/data_utils.py,*/custom_components/ha_transportnsw/polling_utils.py,*/custom_components/ha_transportnsw/sensor_options.py' -m unittest discover -s tests -v
coverage report --include='*/custom_components/ha_transportnsw/departures.py,*/custom_components/ha_transportnsw/data_utils.py,*/custom_components/ha_transportnsw/polling_utils.py,*/custom_components/ha_transportnsw/sensor_options.py' --fail-under=100
ruff check custom_components/ha_transportnsw tests scripts
ruff format --check custom_components/ha_transportnsw tests scripts
```

The 100% gate covers the pure departures adapter, journey-data helpers, polling calculations, and optional-sensor selection. It is not a claim that Home Assistant config flows, runtime wrappers, coordinator polling, or network behavior are fully covered. Keep that distinction explicit until the project adds a supported Home Assistant test harness.
