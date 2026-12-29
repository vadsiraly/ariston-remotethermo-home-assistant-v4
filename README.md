# Ariston .NET (vadsiraly fork)

[![Tests](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/tests.yml/badge.svg)](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/tests.yml)
[![Validate with hassfest](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/hassfest.yml/badge.svg)](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/hassfest.yml)
[![CodeQL](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/actions/workflows/codeql.yml)

A Home Assistant custom integration for controlling and monitoring Ariston NET devices via the Ariston NET cloud.

This repository is a maintained fork of [`fustom/ariston-remotethermo-home-assistant-v3`](https://github.com/fustom/ariston-remotethermo-home-assistant-v3), paired with the companion API fork [`vadsiraly/python-ariston-api`](https://github.com/vadsiraly/python-ariston-api). It stays rebased on upstream `main` while adding extra **Ariston Lydos Hybrid** / **Velis** features and Home Assistant HTTP session reuse. Releases use **`1.x`** versioning to avoid version collisions with upstream `0.x` releases.

[What's different in this fork](#whats-different-in-this-fork) · [Installation](#installation) · [Devices and features](#devices-and-features) · [Options](#options) · [Energy monitoring](#energy-monitoring) · [Automation actions](#automation-actions) · [Tests](#tests)

## What's different in this fork

On top of everything in upstream (GALEVO, BSB, Velis, and Nuos Split support; HA 2026.11+ `native_*` properties; HTTP 429 rate-limit backoff; local-midnight daily energy sensors; and water heater write verification/retry), this fork adds:

- **Lydos Hybrid boost temperature control:**
  - Dedicated `Ariston boost req temp` temperature sensor and writable `Ariston boost target temperature` number entity.
  - Mode-aware setpoint routing and caps: changing the water heater target temperature while in `BOOST` (including permanent boost mode `8`) updates `boostTemperature` up to the configured boost maximum, while `GREEN` mode respects the green temperature cap.
- **Lydos Hybrid night mode schedule:** Writable `Ariston night mode start` and `Ariston night mode end` `time` entities.
- **Accurate Velis `off` state:** The `water_heater` entity reports `off` when Velis power is turned off instead of continuing to display the last mode.
- **Shared Home Assistant `aiohttp` session:** Reuses Home Assistant's managed `aiohttp.ClientSession` instead of creating a new session on every cloud request.
- **Velis reliability improvements** (via [`vadsiraly/python-ariston-api`](https://github.com/vadsiraly/python-ariston-api)): guards against empty plant data responses wiping entity state and periodically refreshes Velis `plant_settings` during polling.
- **Entity metadata & icons:** Temperature `device_class` and `°C` units on Lydos Hybrid setpoint/anti-cooling number entities, and dedicated heat-pump / resistor icons on DHW electricity consumption sensors.

## Installation

The current release requires **Home Assistant 2026.10.4 or later**. See the [releases](https://github.com/vadsiraly/ariston-remotethermo-home-assistant-v4/releases) page for version notes.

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

## Devices and features

The integration creates entities based on the system type, model, and features reported by the Ariston NET cloud:

| Device family | Available features |
| --- | --- |
| **VELIS / Lydos Hybrid** (primary focus of this fork) | Power, temperature, and operating mode controls (including `off` state when powered down). Lydos and Lydos Hybrid expose a current temperature sensor. **Lydos Hybrid** additionally exposes boost target temperature (sensor + writable number), mode-aware `GREEN`/`BOOST` setpoint limits, permanent boost, anti-cooling, and night mode switch + start/end `time` entities. |
| **VELIS** (Evo, Evo2, Lux, Lux2, Lydos, Andris 2) | Power, temperature, and operating mode controls, heating status, Eco switch, remaining time, and anti-legionella settings depending on model. |
| **Nuos Split** (VELIS Slp) | Water heater controls, **Plant mode** selector (**Manual** / **Program**), boost, preheating, reduced temperature, holiday status and end date, and **heat pump state** (`lockout`, `idle`, `heating`, `anti-legionella`, `antifreeze`) with a **heat pump heating** binary sensor. |
| **GALEVO** boilers, heat pumps, and hybrid systems | Per-zone thermostats, DHW controls and current/target temperature sensors, flow/return temperatures, circuit pressure, heat pump mode, heating pump status, and holiday status. |
| **BSB** systems | Per-zone thermostats with preset modes and schedule-aware setpoints, flame status, and DHW controls/sensors where supported. |

## Options

Open the **Ariston** integration in **Settings → Devices & services** and select **Configure** on your device entry.

| Option | Default | Purpose |
| --- | --- | --- |
| Zone Scan Interval | 180 seconds | How often to poll device and zone status. |
| Energy Scan Interval | 60 minutes | How often to retrieve consumption data on devices with metering. |
| Bus Errors Scan Interval | 600 seconds | How often to check for device bus errors. |
| Device rated power (W) | Empty | Electrical power from the device label, used to estimate instantaneous power on supported resistive Velis water heaters. |

## Energy monitoring

- **Consumption (kWh):** Devices with metering report daily energy use (anchored to local midnight in your Home Assistant time zone, with DST-safe bucket history and Recorder revision booking). Lydos Hybrid exposes separate daily electricity sensors for the heat pump and electric resistor.
- **Estimated instantaneous power (W):** Available on resistive Velis models (Evo, Evo2, Lux, Lydos, Andris 2) when **Device rated power (W)** is configured. Excluded on Lydos Hybrid because heat pump power modulates.

## Automation actions

| Action | What it does |
| --- | --- |
| `ariston.create_vacation` | Schedule or clear a holiday on a GALEVO or Nuos Split device. |
| `ariston.set_item_by_id` | Set an Ariston device or thermostat property on a GALEVO system. |

## Tests

The test suite matches upstream CI (Linux, Python 3.14.2):

```sh
python -m pip install --require-hashes --only-binary=:all: -r requirements_test.txt
python -m pytest
```

## Credits & License

Forked from [`fustom/ariston-remotethermo-home-assistant-v3`](https://github.com/fustom/ariston-remotethermo-home-assistant-v3), originally inspired by [`chomupashchuk/ariston-remotethermo-home-assistant-v2`](https://github.com/chomupashchuk/ariston-remotethermo-home-assistant-v2). Licensed under the [MIT License](LICENSE).
