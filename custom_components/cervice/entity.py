"""BuildEquinoxEntity class"""

from .const import DOMAIN, LOGGER
from .update_coordinator import BuildEquinoxUpdateCoordinator
from .cerv import CERV
from homeassistant.helpers.entity import DeviceInfo, Entity
from homeassistant.helpers.update_coordinator import CoordinatorEntity


class BuildEquinoxBaseEntity(CoordinatorEntity, Entity):
    """Base methods for BuildEquinox entities."""

    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    def __init__(
        self, coordinator: BuildEquinoxUpdateCoordinator, device: CERV
    ) -> None:
        """Init base methods."""
        super().__init__(coordinator, device)

        self.device = device
        self.coordinator = coordinator

        # self.base_unique_id = device.name + "_" + device.device_serial_number
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self.device._serial)},
            manufacturer="Build Equinox",
            model="CERV",
            name=self.device._name,
        )


class BuildEquinoxAAEEntity(CoordinatorEntity, Entity):
    """Base methods for BuildEquinox entities."""

    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    def __init__(
        self, coordinator: BuildEquinoxUpdateCoordinator, device: CERV, sensor_id: str
    ) -> None:
        """Init base methods."""
        super().__init__(coordinator, device)

        self.device = device
        self.coordinator = coordinator

        # self.base_unique_id = device.name + "_" + device.device_serial_number
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{sensor_id.split('_')[0]}")},
            manufacturer="Build Equinox",
            model="CERV",
            name=f"{sensor_id.split('_')[0]}",
            via_device=(DOMAIN, self.device._serial),
        )


class BuildEquinoxZoneEntity(CoordinatorEntity, Entity):
    """Base methods for BuildEquinox entities."""

    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    def __init__(
        self, coordinator: BuildEquinoxUpdateCoordinator, device: CERV, sensor_id: str
    ) -> None:
        """Init base methods."""
        super().__init__(coordinator, device)

        self.device = device
        self.coordinator = coordinator

        # self.base_unique_id = device.name + "_" + device.device_serial_number
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{sensor_id.split('_')[0]}")},
            manufacturer="Build Equinox",
            model="CERV",
            name=f"{sensor_id.split('_')[0]}",
            via_device=(DOMAIN, self.device._serial),
        )
