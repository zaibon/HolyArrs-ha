from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import HolyArrsCoordinator
from .const import DOMAIN


class HolyArrsEntity(CoordinatorEntity[HolyArrsCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: HolyArrsCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.base_url}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.base_url)},
            name="HolyArrs",
            manufacturer="HolyArrs",
            configuration_url=coordinator.base_url,
        )
