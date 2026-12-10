# HolyArrs for Home Assistant

Custom integration for [HolyArrs](https://github.com/HolyArrs), the all-in-one
shows/movies manager. Polls the HolyArrs REST API (`/api/v1`) every 2 minutes.

## Install (HACS)

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/zaibon/HolyArrs-ha`, category **Integration**.
2. Download **HolyArrs**, then restart Home Assistant.
3. Settings → Devices & Services → **Add Integration** → HolyArrs.
   Enter your HolyArrs URL (e.g. `https://holyarrs.example.com`) and API key.

The API key is sent as the `X-Api-Key` header.

## Entities

| Entity | Description |
|---|---|
| `binary_sensor.holyarrs_health` | Problem if HolyArrs or a downloader is unhealthy |
| `sensor.holyarrs_movies` / `_shows` | Library counts |
| `sensor.holyarrs_queue` | Active downloads |
| `sensor.holyarrs_failed_downloads` | Failed downloads in history |
| `sensor.holyarrs_library_size` | Total library size (GB) |
| `sensor.holyarrs_sources_enabled` / `_paused` | Indexer sources by state |
| `sensor.holyarrs_upcoming` | Upcoming releases (count); attributes are compatible with `custom:upcoming-media-card` |

Artwork from HolyArrs requires the API-key header, so the upcoming card uses the public TMDB backdrop URLs.
