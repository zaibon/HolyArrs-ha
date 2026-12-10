from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfInformation

from .const import UPCOMING_MAX
from .entity import HolyArrsEntity

ACTIVE_STATES = {"downloading", "queued", "stalled", "paused", "checking", "metadata"}
RELEASE_LABEL = {
    "cinema": "In Theaters",
    "digital": "Available Online",
    "physical": "Available on Disc",
    "episode": "New Episode",
}


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities(
        [
            CountSensor(c, "movies", "Movies", "mdi:movie-roll", lambda d: sum(t["kind"] == "movie" for t in d["titles"])),
            CountSensor(c, "shows", "Shows", "mdi:television-classic", lambda d: sum(t["kind"] == "show" for t in d["titles"])),
            CountSensor(c, "queue", "Queue", "mdi:tray-full", lambda d: sum(x["State"] in ACTIVE_STATES for x in d["downloads"])),
            CountSensor(c, "failed_downloads", "Failed downloads", "mdi:alert-circle", lambda d: sum(x["State"] == "failed" for x in d["downloads"])),
            CountSensor(c, "sources_enabled", "Sources enabled", "mdi:rss", lambda d: sum(s.get("state") == "enabled" for s in d["health"].get("sources", []))),
            CountSensor(c, "sources_paused", "Sources paused", "mdi:rss-off", lambda d: sum(s.get("state") != "enabled" for s in d["health"].get("sources", []))),
            LibrarySize(c),
            Upcoming(c),
        ]
    )


class CountSensor(HolyArrsEntity, SensorEntity):
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, key, name, icon, fn):
        super().__init__(coordinator, key)
        self._attr_name = name
        self._attr_icon = icon
        self._fn = fn

    @property
    def native_value(self) -> int:
        return self._fn(self.coordinator.data)


class LibrarySize(HolyArrsEntity, SensorEntity):
    _attr_name = "Library size"
    _attr_icon = "mdi:harddisk"
    _attr_device_class = SensorDeviceClass.DATA_SIZE
    _attr_native_unit_of_measurement = UnitOfInformation.GIGABYTES
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator):
        super().__init__(coordinator, "library_size")

    @property
    def native_value(self) -> float:
        return sum(t.get("size_bytes") or 0 for t in self.coordinator.data["titles"]) / 1e9


class Upcoming(HolyArrsEntity, SensorEntity):
    """State = number of upcoming releases; attributes feed custom:upcoming-media-card."""

    _attr_name = "Upcoming"
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, coordinator):
        super().__init__(coordinator, "upcoming")

    def _items(self) -> list[tuple[dict[str, Any], Any]]:
        today = datetime.now(timezone.utc).date()
        items = []
        for e in sorted(self.coordinator.data["calendar"], key=lambda x: x["date"]):
            day = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).date()
            if day >= today:
                items.append((e, day))
        return items[:UPCOMING_MAX]

    @property
    def native_value(self) -> int:
        return len(self._items())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data: list[dict[str, Any]] = [
            {
                "title_default": "$title",
                "line1_default": "$release",
                "line2_default": "$date",
                "line3_default": "$rating",
                "line4_default": "$genres",
                "icon": "mdi:arrow-down-bold",
            }
        ]
        for e, _day in self._items():
            img = e.get("backdrop") or e.get("banner") or ""
            data.append(
                {
                    "airdate": e["date"],
                    "release": RELEASE_LABEL.get(e["kind"], e["kind"]),
                    "flag": e["state"] == "in_library",
                    "title": e["name"],
                    "runtime": e.get("runtime") or "",
                    "studio": e.get("studio") or "",
                    "rating": "",
                    "genres": ", ".join((e.get("genres") or [])[:3]),
                    "summary": "",
                    "poster": img,
                    "fanart": img,
                    "deep_link": f"{self.coordinator.base_url}/titles/{e['title_id']}",
                }
            )
        return {"data": data}
