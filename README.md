# Ariston .NET (vadsiraly fork)

[![Tests](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/tests.yml/badge.svg)](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/tests.yml)
[![Validate with hassfest](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/hassfest.yml/badge.svg)](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/hassfest.yml)
[![CodeQL](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/codeql.yml)

A Home Assistant custom integration for controlling and monitoring Ariston NET devices via the Ariston NET cloud.

This repository is a maintained fork of [`fustom/ariston-remotethermo-home-assistant-v3`](https://github.com/fustom/ariston-remotethermo-home-assistant-v3), paired with the companion API fork [`vadsiraly/python-ariston-api`](https://github.com/vadsiraly/python-ariston-api). It stays rebased on upstream `main` while adding extra **Ariston Lydos Hybrid** / **Velis** features and Home Assistant HTTP session reuse. Releases use **`1.x`** versioning to avoid version collisions with upstream `0.x` releases.

For general supported devices, configuration options, energy monitoring, and automation actions inherited from upstream, see the [upstream README](https://github.com/fustom/ariston-remotethermo-home-assistant-v3#readme).

[What's different in this fork](#whats-different-in-this-fork) · [Installation](#installation) · [Tests](#tests)

## What's different in this fork

In addition to everything provided by [upstream](https://github.com/fustom/ariston-remotethermo-home-assistant-v3), this fork adds:

- **Lydos Hybrid boost temperature control:**
  - Dedicated `Ariston boost req temp` temperature sensor and writable `Ariston boost target temperature` number entity.
  - Mode-aware setpoint routing and caps: changing the water heater target temperature while in `BOOST` (including permanent boost mode `8`) updates `boostTemperature` up to the configured boost maximum, while `GREEN` mode respects the green temperature cap.
- **Lydos Hybrid night mode schedule:** Writable `Ariston night mode start` and `Ariston night mode end` `time` entities.
- **Accurate Velis `off` state:** The `water_heater` entity reports `off` when Velis power is turned off instead of continuing to display the last mode.
- **Shared Home Assistant `aiohttp` session:** Reuses Home Assistant's managed `aiohttp.ClientSession` instead of creating a new session on every cloud request.
- **Velis reliability improvements** (via [`vadsiraly/python-ariston-api`](https://github.com/vadsiraly/python-ariston-api)): guards against empty plant data responses wiping entity state and periodically refreshes Velis `plant_settings` during polling.
- **Entity metadata & icons:** Temperature `device_class` and `°C` units on Lydos Hybrid setpoint/anti-cooling number entities, and dedicated heat-pump / resistor icons on DHW electricity consumption sensors.

## Installation

See the [releases](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/releases) page for version notes.

> **Note:** This integration uses the `ariston` domain. If you previously installed the upstream integration, uninstall it in HACS before adding this fork.

### With HACS (Custom Repository)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=vadsiraly&repository=ariston-remotethermo-home-assistant-v4&category=integration)

1. Click the button above, or in HACS go to **⋮ → Custom repositories**, add `https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4`, and choose **Integration**.
2. Download **Ariston .NET (vadsiraly fork)** from HACS.
3. Restart Home Assistant.

### Manual installation

1. Download the source archive from the [latest release](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/releases/latest).
2. Copy `custom_components/ariston` into `custom_components/ariston` in your Home Assistant configuration directory (so the manifest is at `custom_components/ariston/manifest.json`).
3. Restart Home Assistant.

### Add your device

1. In Home Assistant, go to **Settings → Devices & services → Add integration**.
2. Search for **Ariston .NET (vadsiraly fork)** and enter your Ariston NET username and password. Keep the default API URL and user agent for standard setup.
3. If the account has several devices, select one. Repeat **Add integration** for each additional device.

## Tests

```sh
python -m pip install --require-hashes --only-binary=:all: -r requirements_test.txt
python -m pytest
```

## Credits & License

Forked from [`fustom/ariston-remotethermo-home-assistant-v3`](https://github.com/fustom/ariston-remotethermo-home-assistant-v3), originally inspired by [`chomupashchuk/ariston-remotethermo-home-assistant-v2`](https://github.com/chomupashchuk/ariston-remotethermo-home-assistant-v2). Licensed under the [MIT License](LICENSE).
