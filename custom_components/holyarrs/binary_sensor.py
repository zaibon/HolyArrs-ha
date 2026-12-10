from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .entity import HolyArrsEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([HolyArrsHealth(entry.runtime_data)])


class HolyArrsHealth(HolyArrsEntity, BinarySensorEntity):
    """On = problem (a downloader is not OK or overall health is false)."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_name = "Health"

    def __init__(self, coordinator):
        super().__init__(coordinator, "health")

    @property
    def is_on(self) -> bool:
        h = self.coordinator.data["health"]
        return (not h.get("ok", False)) or any(
            d.get("state") != "ok" for d in h.get("downloaders", [])
        )

    @property
    def extra_state_attributes(self):
        return {"downloaders": self.coordinator.data["health"].get("downloaders", [])}
