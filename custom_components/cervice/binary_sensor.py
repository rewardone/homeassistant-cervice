"""Binary Sensor Entities."""

from .const import DOMAIN, LOGGER
from .cerv import CERV
from .entity import BuildEquinoxBaseEntity
from .update_coordinator import BuildEquinoxUpdateCoordinator
from collections.abc import Iterable
from homeassistant.config_entries import ConfigEntry
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import generate_entity_id


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_devices: AddEntitiesCallback,
) -> None:
    """Set up Cerv binary sensors."""
    LOGGER.debug("Binary sensor async_setup_entry")

    coordinator: BuildEquinoxUpdateCoordinator = hass.data[DOMAIN][
        config_entry.entry_id
    ]["coordinator"]
    devices: Iterable[CERV] = coordinator.build_equinox._devices.values()
    device_names = [d._name for d in devices]
    LOGGER.debug(
        "Found %d Build Equinox device(s): %s",
        len(device_names),
        ", ".join([d._name for d in devices]),
    )

    # id (property map key)
    # description (name)
    # icon
    # device_class
    binary_sensor_config = [
        (
            "coolSetpoint_Enabled",
            "Cool Setpoint Enabled",
            "mdi:snowflake-thermometer",
            None,
        ),
        (
            "heatSetpoint_Enabled",
            "Heat Setpoint Enabled",
            "mdi:sun-thermometer-outline",
            None,
        ),
        (
            "freeCoolEconEnabled",
            "Free Cooling Economizer Active",
            "mdi:state-machine",
            None,
        ),
        (
            "schedulingEnabled",
            "Scheduling Enabled",
            "mdi:home-clock",
            None,
        ),
        (
            "CO2Control",
            "CO2 Can Trigger Venting",
            "mdi:state-machine",
            None,
        ),
        (
            "VOCControl",
            "VOC Can Trigger Venting",
            "mdi:state-machine",
            None,
        ),
        (
            "extRelayBoard",
            "External Relay Board",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_CO2",
            "Venting Due To CO2",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_VOC",
            "Venting Due To VOC",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_HighOutdoorVOC",
            "High Outdoor VOC",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_Beneficial",
            "Venting Is Beneficial",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_scheduledVentActive",
            "Venting Due To Schedule",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_PMIn",
            "Venting Due To PMIn",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_PCIn",
            "Venting Due To PCIn",
            "mdi:state-machine",
            None,
        ),
        (
            "statusVent_HighOutPMPC",
            "High Outdoor PMPC",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extHeatStat",
            "External Accessory Heat On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extCoolStat",
            "External Accessory Cool On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extVentStat",
            "External Accessory Vent On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extDehumStat",
            "External Accessory Dehumidifier On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extHumStat",
            "External Accessory Humidifier On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_geoStat",
            "External Accesory GeoBoost On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extZoneStat",
            "External Accessory Zone",
            "mdi:state-machine",
            None,
        ),
        (
            "status_extIntlockStat",
            "External Accessory Interlock",
            "mdi:state-machine",
            None,
        ),
        (
            "status_forceHeat",
            "Force Heat",
            "mdi:state-machine",
            None,
        ),
        (
            "status_forceCool",
            "Force Cool",
            "mdi:state-machine",
            None,
        ),
        (
            "status_ainVentActive",
            "Ain Vent Active",
            "mdi:state-machine",
            None,
        ),
        (
            "status_switchStat",
            "Switch Stat",
            "mdi:state-machine",
            None,
        ),
        (
            "status_forceOn",
            "Force Mode On",
            "mdi:state-machine",
            None,
        ),
        (
            "status_forceOff",
            "Force Mode Off",
            "mdi:state-machine",
            None,
        ),
        (
            "status_filterReturnStat",
            "Replace Return Air Filter",
            "mdi:calendar-alert",
            None,
        ),
        (
            "status_filterFreshStat",
            "Replace Fresh Air Filter",
            "mdi:calendar-alert",
            None,
        ),
        (
            "status_UVStat",
            "Replace UV Bulb",
            "mdi:calendar-alert",
            None,
        ),
        # (
        # ID (property)
        # Description
        # Icon
        # Device Class
        # )
    ]

    # Method two ... create individual sensors from a map of defined sensor attributes
    for device in devices:
        LOGGER.debug("Working on device: %s", device._serial)
        binary_sensors = []
        for sensor in binary_sensor_config:
            LOGGER.debug("binary sensor calling async_add: %s", sensor[0])
            binary_sensors += [
                BuildEquinoxBinarySensor(
                    coordinator,
                    config_entry,
                    device,
                    sensor[0],  # id (property map key)
                    sensor[1],  # description (name)
                    sensor[2],  # icon
                    sensor[3],  # device class
                )
            ]

        # add devices will add a new device (with area selection)
        if len(binary_sensors) > 0:
            async_add_devices(binary_sensors)

        LOGGER.debug("Finished binary_sensor async_add_devices")


class BuildEquinoxBinarySensor(BuildEquinoxBaseEntity, BinarySensorEntity):
    """Generic binary sensor template for build equinox."""

    has_entity_name = True
    use_device_name = False

    # should_poll should be provided by the UpdateCoordinator

    def __init__(
        self,
        coordinator: BuildEquinoxUpdateCoordinator,
        config_entry: ConfigEntry,
        device: CERV,
        sensor_id: str,
        description: str,
        icon: str,
        device_class: BinarySensorDeviceClass,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, device)

        self._attr_description = description
        self._attr_device_class: BinarySensorDeviceClass = device_class
        self._attr_icon = icon
        self._attr_sensor_id = sensor_id

        self._attr_unique_id = "cerv_" + device._name + "_" + sensor_id
        self.entity_id = generate_entity_id(
            "binary_sensor.{}", self._attr_unique_id, None, coordinator.hass
        )

    @property
    def state(self) -> bool:
        """Overwrite state instead of creating new entity class."""
        # LOGGER.debug(f"For {self._attr_sensor_id} got {self.device.get_property_value(self._attr_sensor_id)}")
        SENSOR_ID = self._attr_sensor_id

        return bool(self.device._data[SENSOR_ID])

    @property
    def is_on(self) -> bool:
        """On based on state."""
        return self.state

    @property
    def icon(self) -> str | None:
        """Define the icon."""
        return self._attr_icon

    @property
    def name(self) -> str | None:
        """Define name as description."""
        return f"{self._attr_description}"

    @property
    def device_class(self) -> BinarySensorDeviceClass | None:
        """Return the set device_class."""
        return self._attr_device_class
