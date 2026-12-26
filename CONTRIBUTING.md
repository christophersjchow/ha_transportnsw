# Contributing

## Project layout

- `custom_components/transportnsw_departures/` contains the Home Assistant integration.
- `departures.py` is the pure adapter from TransportNSWv2 journey data to the departures-card source format. `data_utils.py` holds pure reads from coordinator journey data. `polling_utils.py` holds pure poll-window and API quota calculations. Keep these decisions separate from Home Assistant entities so they can be tested without a running instance or API credentials.
- `tests/` contains deterministic offline unit tests. Do not call Transport NSW from tests; build representative response fixtures instead.
- `.github/workflows/` runs Python checks, HACS validation, and hassfest.

## Local checks

Use Python 3.13, install the pinned development tools, then run the same checks as CI:

```sh
python -m pip install -r requirements_test.txt
coverage run --include='*/custom_components/transportnsw_departures/departures.py,*/custom_components/transportnsw_departures/data_utils.py,*/custom_components/transportnsw_departures/polling_utils.py' -m unittest discover -s tests -v
coverage report --include='*/custom_components/transportnsw_departures/departures.py,*/custom_components/transportnsw_departures/data_utils.py,*/custom_components/transportnsw_departures/polling_utils.py' --fail-under=100
ruff check custom_components/transportnsw_departures tests scripts
ruff format --check custom_components/transportnsw_departures tests scripts
```

The coverage gate applies to the isolated pure-Python boundaries in `departures.py`, `data_utils.py`, and `polling_utils.py`. It does not claim coverage for config flows, Home Assistant entity setup, coordinator polling, or external API behavior. Add offline tests for new pure logic; expand Home Assistant-specific tests separately when an appropriate supported test harness is introduced.

Before opening a pull request, check JSON/YAML syntax, keep GitHub Actions pinned to full commit SHAs, and do not commit API keys or other credentials. HACS and hassfest run in GitHub Actions.

## Release process

1. Bump the `version` in `custom_components/transportnsw_departures/manifest.json`.
2. Add release notes under the matching `## X.Y.Z` heading in `CHANGELOG.md`.
3. Merge the version change to the default branch and push a `vX.Y.Z` tag.
4. In GitHub Actions, run **Release** and provide that existing tag.

The release workflow verifies the tag, manifest version, and changelog entry; runs the Python checks, HACS validation, and hassfest; then publishes a GitHub release with the changelog notes. HACS can offer tagged releases alongside the default branch.
