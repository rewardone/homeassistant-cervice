"""Build Equinox Sensor Entities."""

from __future__ import annotations

from .const import DOMAIN, LOGGER
from .cerv import CERV
from .entity import (
    BuildEquinoxAAEEntity,
    BuildEquinoxBaseEntity,
    BuildEquinoxZoneEntity,
)
from .update_coordinator import BuildEquinoxUpdateCoordinator

from collections.abc import Iterable

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONCENTRATION_PARTS_PER_MILLION,
    FORMAT_DATETIME,
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    TEMPERATURE,
    UnitOfMass,
    UnitOfTime,
    UnitOfTemperature,
    UnitOfVolume,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import generate_entity_id


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_devices: AddEntitiesCallback,
) -> None:
    """Set up the CERV sensor."""
    LOGGER.debug("Sensor async_setup_entry")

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

    cerv_sensors = [
        (
            "CO2",
            "Indoor Carbon Dioxide",
            CONCENTRATION_PARTS_PER_MILLION,
            "mdi:molecule-co2",
            SensorDeviceClass.CO2,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "co2Setpt",
            "Indoor Carbon Dioxide Setpoint",
            CONCENTRATION_PARTS_PER_MILLION,
            "mdi:molecule-co2",
            SensorDeviceClass.CO2,
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "CO2Control",
        #     "CO2 Can Trigger Venting",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "TouchscreenVer",
            "Touchscreen Version",
            "",
            "mdi:numeric",
            "",
            "",
        ),
        (
            "Tfi",
            "Indoor Temperature",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:home-thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "Tfo",
            "Outdoor Temperature",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:sun-thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "Tti",
            "Supply Temperature",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "Tto",
            "Exhaust Temperature",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "RHfi",
            "Indoor Relative Humidity",
            "%",
            "mdi:thermometer",
            SensorDeviceClass.HUMIDITY,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "RHfo",
            "Outdoor Relative Humidity",
            "%",
            "mdi:thermometer",
            SensorDeviceClass.HUMIDITY,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "VOC",
            "Indoor VOC",
            "µg/m³",
            "mdi:chemical-weapon",
            SensorDeviceClass.VOLATILE_ORGANIC_COMPOUNDS,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "VOCOut",
            "Outdoor VOC",
            "µg/m³",
            "mdi:chemical-weapon",
            SensorDeviceClass.VOLATILE_ORGANIC_COMPOUNDS,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "vocSetpt",
            "Indoor VOC Setpoint",
            "µg/m³",
            "mdi:chemical-weapon",
            SensorDeviceClass.VOLATILE_ORGANIC_COMPOUNDS,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "VOC_Out_Enabled",
            "Outdoor VOC Defense Bypass",  # or maybe "Venting Allowed During Outdoor VOC"
            "",
            "mdi:state-machine",
            "",
            "",
        ),
        # (
        #     "VOCControl",
        #     "VOC Can Trigger Venting",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "PM_in",
            "Indoor Particulate Mass",
            "µg/m³",
            "mdi:chart-bubble",
            SensorDeviceClass.PM10,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "PM_out",
            "Outdoor Particulate Mass",
            "µg/m³",
            "mdi:chart-bubble",
            SensorDeviceClass.PM10,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "PC_in",
            "Indoor Particulate Count",
            "#/L",
            "mdi:select-group",
            SensorDeviceClass.VOLUME,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "PC_out",
            "Outdoor Particulate Count",
            "#/L",
            "mdi:select-group",
            SensorDeviceClass.VOLUME,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "PMPC_Out_Enabled",
            "Outdoor Particulate Defense Bypass",  # or maybe "Venting Allowed During Outdoor PMPC"
            "",
            "mdi:select-group",
            "",
            "",
        ),
        (
            "Mode",
            "Mode",
            "",
            "mdi:auto-mode",
            "",
            "",
        ),
        (
            "OperationMode",
            "Operation Mode",
            "",
            "mdi:auto-mode",
            "",
            "",
        ),
        (
            "autoMode",
            "Auto Mode",
            "",
            "mdi:auto-mode",
            "",
            "",
        ),
        (
            "ForceMode",
            "Force Mode",
            "",
            "mdi:auto-mode",
            "",
            "",
        ),
        (
            "ForceModeTime",
            "Force Mode Time",
            "",
            "mdi:timer-outline",
            "",
            "",
        ),
        (
            "CoolSetpt",
            "Cool Setpoint",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:snowflake-thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "coolSetpoint_Enabled",
        #     "Cool Setpoint Enabled",
        #     "",
        #     "mdi:snowflake-thermometer",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "HeatSetpt",
            "Heat Setpoint",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:sun-thermometer-outline",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "heatSetpoint_Enabled",
        #     "Heat Setpoint Enabled",
        #     "",
        #     "mdi:sun-thermometer-outline",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "VentSetpt",
            "CO2 Vent Setpoint",
            CONCENTRATION_PARTS_PER_MILLION,
            "mdi:molecule-co2",
            SensorDeviceClass.CO2,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "RecircPercentage",
            "Recirculation Percentage",
            "",
            "mdi:autorenew",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "MinVent",
            "Minimum Vent Time",
            "",
            "mdi:hvac",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "TriggerVentTime",
            "Triggered Vent Time",
            "",
            "mdi:hvac",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "OffTime",
            "Off Time",
            "",
            "mdi:air-purifier-off",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "compPower",
            "Compressor Power",
            "Wh",
            "mdi:heat-pump",
            SensorDeviceClass.ENERGY,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "compFreq",
            "Compressor Frequency",
            "",
            "mdi:sine-wave",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "TimeToDefrost",
            "Time to Defrost",
            "",
            "mdi:car-defrost-rear",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "DefrostTime",
            "DefrostTime",
            "",
            "mdi:car-defrost-rear",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "DefrostDutyCycle",
            "Defrost Duty Cycle",
            "",
            "mdi:car-defrost-rear",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "BlowerStatus",
            "Blower Status",
            "",
            "mdi:fan-auto",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "fan1Duty",
            "Fan 1 Duty",
            "%",
            "mdi:fan-speed-1",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "fan2Duty",
            "Fan 2 Duty",
            "%",
            "mdi:fan-speed-2",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "fanspeed_normalDuty",
            "Normal Fan Duty",
            "%",
            "mdi:fan",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "fanspeed_boostDuty",
            "Triggered Ventilation Fan Duty",
            "%",
            "mdi:fan-plus",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "fanspeed_recircModeDuty",
            "Scheduled Recirculation Fan Duty",
            "%",
            "mdi:fan-auto",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "fanBalance",
            "Balance Offset (+)Supply/(-)Exhaust",
            "%",
            "mdi:fan-auto",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "CycleTimeMin",
            "Cycle Time Min",
            "m",
            "mdi:clock-outline",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "CycleTime",
            "Cycle Time",
            "m",
            "mdi:clock-outline",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "schedulingEnabled",
        #     "Scheduling Enabled",
        #     "",
        #     "mdi:home-clock",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "ActiveSchMode",
            "Scheduled Mode",
            "",
            "mdi:home-clock",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "schedulingForceMode",
            "Scheduling Force Mode",
            "",
            "mdi:home-clock-outline",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "scheduledVentMinimumTime",
            "Minimum Scheduled Ventilation",
            "m",
            "mdi:clock-outline",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "scheduledVentCycleLength",
            "Scheduled Ventilation Length",
            "m",
            "mdi:clock-outline",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "freeCoolEconOffset",
            "Free Cooling Economizer Offset",
            UnitOfTemperature.FAHRENHEIT,
            "mdi:snowflake-thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        (
            "freeCoolEconAbsolute",
            "Free Cooling Economizer Absolute",
            "",
            "mdi:snowflake-thermometer",
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "freeCoolEconEnabled",
        #     "Free Cooling Economizer Active",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "DCVEnabled",
            "DCV Enabled",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "VentSwStatus",
            "Vent Sw Status",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "VentSwLength",
            "Vent Sw Length",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "ExtVentBtn",
            "External Vent Button",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "extRelayBoard",
        #     "External Relay Board",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "AuxDevType",
            "Aux Dev Type",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "AuxSetpt",
            "Vent Setpoint",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "AuxStatus",
            "Aux Status",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     "statusVent_CO2",
        #     "Venting Due To CO2",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_VOC",
        #     "Venting Due To VOC",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_HighOutdoorVOC",
        #     "High Outdoor VOC",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_Beneficial",
        #     "Venting Is Beneficial",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_scheduledVentActive",
        #     "Venting Due To Schedule",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_PMIn",
        #     "Venting Due To PMIn",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_PCIn",
        #     "Venting Due To PCIn",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "statusVent_HighOutPMPC",
        #     "High Outdoor PMPC",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extHeatStat",
        #     "External Accessory Heat On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extCoolStat",
        #     "External Accessory Cool On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extVentStat",
        #     "External Accessory Vent On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extDehumStat",
        #     "External Accessory Dehumidifier On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extHumStat",
        #     "External Accessory Humidifier On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_geoStat",
        #     "External Accesory GeoBoost On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extZoneStat",
        #     "External Accessory Zone",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_extIntlockStat",
        #     "External Accessory Interlock",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_forceHeat",
        #     "Force Heat",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_forceCool",
        #     "Force Cool",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_ainVentActive",
        #     "Ain Vent Active",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_switchStat",
        #     "Switch Stat",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_forceOn",
        #     "Force Mode On",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_forceOff",
        #     "Force Mode Off",
        #     "",
        #     "mdi:state-machine",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_filterReturnStat",
        #     "Replace Return Air Filter",
        #     "",
        #     "mdi:calendar-alert",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_filterFreshStat",
        #     "Replace Fresh Air Filter",
        #     "",
        #     "mdi:calendar-alert",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        # (
        #     "status_UVStat",
        #     "Replace UV Bulb",
        #     "",
        #     "mdi:calendar-alert",
        #     "",
        #     SensorStateClass.MEASUREMENT,
        # ),
        (
            "Alert1",
            "Alert 1",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "Alert2",
            "Alert 2",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "Alert3",
            "Alert 3",
            "",
            "mdi:state-machine",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "TimeSinceLastPoint",
            "Time Since Last Update",
            "s",
            "mdi:timer-outline",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "UV_ReplacementStyle",
            "UV Lamp Replacement Style",
            "",
            "mdi:list-status",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterFresh_ReplacementStyle",
            "Fresh Air Filter Replacement Style",
            "",
            "mdi:list-status",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterReturn_ReplacementStyle",
            "Return Air Filter Replacement Style",
            "",
            "mdi:list-status",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterFresh_CurrentHours",
            "Fresh Air Filter Current Hours",
            UnitOfTime.HOURS,
            "mdi:hours-24",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterFresh_ReplaceHours",
            "Fresh Air Filter Replace Hours",
            UnitOfTime.HOURS,
            "mdi:hours-24",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterFresh_LastReplaced",
            "Fresh Air Filter Last Replaced",
            "",
            "mdi:calendar-badge",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterReturn_CurrentHours",
            "Return Air Filter Current Hours",
            UnitOfTime.HOURS,
            "mdi:hours-24",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterReturn_ReplaceHours",
            "Return Air Filter Replace Hours",
            UnitOfTime.HOURS,
            "mdi:hours-24",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        (
            "filterReturn_LastReplaced",
            "Return Air Filter Last Replaced",
            "",
            "mdi:calendar-badge",
            "",
            SensorStateClass.MEASUREMENT,
        ),
        # (
        #     # id, THIS IS THE JSON PROPERTY and is CASE SENSITIVE
        #     # description
        #     # unit (of measurement)
        #     # icon
        #     # device_class
        #     # state_class
        # ),
    ]

    # Method two ... create individual sensors from a map of defined sensor attributes
    for device in devices:
        LOGGER.debug("Working on adding sensors device: %s", device._serial)
        sensors = []

        # Need to add Zone sensor configs to cerv_sensors
        # index 0 to 9
        # _data[Zone{zoneIndex} (Name|Function|Status)]
        zoneProperties = ["Name", "Function", "Status"]
        for i in range(0, 10):
            for prop in zoneProperties:
                try:
                    if f"Zone{i}_{prop}" in device._data:
                        cerv_sensors += [
                            (
                                f"Zone{i}_{prop}",
                                f"Zone{i}_{prop}",
                                "",
                                "mdi:align-vertical-distribute",
                                "",
                                SensorStateClass.MEASUREMENT,
                            ),
                        ]
                        # print(f"Added sensor config: Zone{i}_{prop}")
                except KeyError:
                    pass

        # # Need to add Aux / Wireless to sensors()
        aaeProperties = [
            "Name",
            "Description",
            "Type",
            "Function",
            "Status",
            "Zone",
            "Timer",
            "Enabled",
            "FanSpeed",
            "FanIntlock",
            "Hsetpt",
            "Csetpt",
            "VentSetpt",
            "DehumSetpt",
            "HumSetpt",
            "ValT",
            "ValRH",
            "ValCO2",
            "ValVOC",
            "ValTime",
            "SensorSrc",
            "EnSignal",
            "Address",
        ]
        # Iterate AoutAinEn first since it's smaller (0 and 2)
        for i in range(3):
            for j in range(6):
                for prop in aaeProperties:
                    try:
                        if f"AAE{i}-{j}_{prop}" in device._data:
                            # This creates sensor entities 'within' the cerv device, instead of individual devices
                            cerv_sensors += [
                                (
                                    f"AAE{i}-{j}_{prop}",
                                    f"AAE{i}-{j}_{prop}",
                                    "",
                                    "mdi:broadcast",
                                    "",
                                    SensorStateClass.MEASUREMENT,
                                ),
                            ]
                    except KeyError:
                        pass

        # now turn all cerv_sensors configs into actual entity objects
        for sensor in cerv_sensors:
            LOGGER.debug("sensor calling async_add: %s", sensor[0])
            # print(f"sensor calling async_add: {sensor[0]}")
            if sensor[0].startswith("AAE"):
                sensors += [
                    BuildEquinoxAAESensor(
                        coordinator,
                        # config_entry,
                        device,
                        sensor[0],  # id
                        sensor[1],  # description
                        sensor[2],  # unit of measurement
                        sensor[3],  # icon
                        sensor[4],  # device class
                        sensor[5],  # state class
                    )
                ]
            elif sensor[0].startswith("Zone"):
                sensors += [
                    BuildEquinoxZoneSensor(
                        coordinator,
                        # config_entry,
                        device,
                        sensor[0],  # id
                        sensor[1],  # description
                        sensor[2],  # unit of measurement
                        sensor[3],  # icon
                        sensor[4],  # device class
                        sensor[5],  # state class
                    )
                ]
            else:
                sensors += [
                    BuildEquinoxSensor(
                        coordinator,
                        # config_entry,
                        device,
                        sensor[0],  # id
                        sensor[1],  # description
                        sensor[2],  # unit of measurement
                        sensor[3],  # icon
                        sensor[4],  # device class
                        sensor[5],  # state class
                    )
                ]

        # add devices will add a new device (with area selection)
        if len(sensors) > 0:
            try:
                async_add_devices(sensors)
            except Exception as e:
                LOGGER.error(f"Something wrong with Auth: {e}")

        LOGGER.debug("Finished sensor async_add_devices")


class BuildEquinoxSensor(BuildEquinoxBaseEntity, SensorEntity):
    """Generic sensor template for CERV."""

    # in entity_platform, deciding entity_id:
    #   if entity_id is defined, make that the suggested_entity_id
    #   else if device and has_entity_name
    #       if use_device_name, then just use the devices name (e.g. all sensors named Softener)
    #       else, use device name + suggested_object_id
    #   else use suggested_object_id
    #   suggested_object_id is config_entry id or device default name ... generates numbers if name is the same

    # default ... sensor name is the property name alone (similar to specifying has_entity_name = True and use_device_name = False)
    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    # should_poll should be provided by the UpdateCoordinator

    def __init__(
        self,
        coordinator: BuildEquinoxUpdateCoordinator,
        device: CERV,
        sensor_id: str,
        description: str,
        unit_of_measurement: str | None,
        icon: str,
        device_class: SensorDeviceClass,
        state_class: SensorStateClass | None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, device)

        LOGGER.debug(f"Init for {description}")

        self._attr_sensor_id = sensor_id
        self._attr_description = description
        self._attr_device_class: SensorDeviceClass = device_class
        self._attr_icon = icon
        self._attr_native_unit_of_measurement = unit_of_measurement
        self._attr_state_class: SensorStateClass = state_class

        # make the name have CERV in it to help distinguish IDs
        self._attr_unique_id = "cerv_" + device._name + "_" + sensor_id
        self.entity_id = generate_entity_id(
            "sensor.{}", self._attr_unique_id, None, coordinator.hass
        )

    @property
    def sensor_id(self):
        """Return the property key needed to get values."""
        return self._attr_sensor_id

    @property
    def state(self) -> int | None:
        """Using devices stored property map, get the value from the dictionary."""
        SENSOR_ID = self.sensor_id

        # LOGGER.debug(f"For {SENSOR_ID} got: {self.device._data[SENSOR_ID]}")
        if SENSOR_ID == "Mode":
            if self.device._data[SENSOR_ID] == 0:
                return "Recirculate"
            elif self.device._data[SENSOR_ID] == 1:
                return "Vent"
            if self.device._data[SENSOR_ID] == 2:
                return "Off"

        elif SENSOR_ID in ["ActiveSchMode", "schedulingForceMode"]:
            if self.device._data[SENSOR_ID] == 255:
                return "Off"
            elif self.device._data[SENSOR_ID] == 0:
                return "Home"
            elif self.device._data[SENSOR_ID] == 1:
                return "Away"
            elif self.device._data[SENSOR_ID] == 2:
                return "Sleep"

        elif SENSOR_ID == "Compressor Power":
            # attempt to always return int so "False" is not interpreted
            return int(self.device._data[SENSOR_ID])

        elif SENSOR_ID in ["VOC_Out_Enabled", "PMPC_Out_Enabled"]:
            # looks like 254 minus selected options
            # PM_PC == 128
            # IO == 64?
            # Switches == 32?
            # SV == 16?
            # Economizer == 8?
            # CO2 == 4?
            # VOC == 2?
            if self.device._data[SENSOR_ID] == 0:
                return (
                    "VOC,CO2,Scheduled_Vent,Economizer,External_IO,Vent_Switches,PM_PC"
                )
            elif self.device._data[SENSOR_ID] == 2:
                return "CO2,Scheduled_Vent,Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 4:
                return "VOC,Scheduled_Vent,Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 6:
                return "Scheduled_Vent,Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 8:
                return "VOC,CO2,Scheduled_Vent,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 16:
                return "VOC,CO2,Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 18:
                return "CO2,Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 20:
                return "VOC,Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 22:
                return "Economizer,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 26:
                return "CO2,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 28:
                return "VOC,External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 30:
                return "External_IO,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 32:
                return "VOC,CO2,Scheduled_Vent,Economizer,External_IO,PM_PC"
            elif self.device._data[SENSOR_ID] == 34:
                return "CO2,Scheduled_Vent,Economizer,External_IO,PM_PC"
            elif self.device._data[SENSOR_ID] == 36:
                return "VOC,Scheduled_Vent,Economizer,External_IO,PM_PC"
            elif self.device._data[SENSOR_ID] == 38:
                return "Scheduled_Vent,Economizer,External_IO,PM_PC"
            elif self.device._data[SENSOR_ID] == 54:
                return "Economizer,External_IO,PM_PC"
            elif self.device._data[SENSOR_ID] == 62:
                return "External_IO,PM_PC"
            elif self.device._data[SENSOR_ID] == 64:
                return "VOC,CO2,Scheduled_Vent,Economizer,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 90:
                return "CO2,Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 94:
                return "Vent_Switches,PM_PC"
            elif self.device._data[SENSOR_ID] == 122:
                return "CO2,PM_PC"
            elif self.device._data[SENSOR_ID] == 126:
                return "PM_PC"
            elif self.device._data[SENSOR_ID] == 128:
                return "VOC,CO2,Scheduled_Vent,Economizer,External_IO,Vent_Switches"
            elif self.device._data[SENSOR_ID] == 130:
                return "CO2,Scheduled_Vent,Economizer,External_IO,Vent_Switches"
            elif self.device._data[SENSOR_ID] == 158:
                return "External_IO,Vent_Switches"
            elif self.device._data[SENSOR_ID] == 160:
                return "VOC,CO2,Scheduled_Vent,Economizer,External_IO"
            elif self.device._data[SENSOR_ID] == 162:
                return "CO2,Scheduled_Vent,Economizer,External_IO"
            elif self.device._data[SENSOR_ID] == 190:
                return "External_IO"
            elif self.device._data[SENSOR_ID] == 222:
                return "Vent_Switches"
            elif self.device._data[SENSOR_ID] == 224:
                return "VOC,CO2,Scheduled_Vent,Economizer"
            elif self.device._data[SENSOR_ID] == 226:
                return "CO2,Scheduled_Vent,Economizer"
            elif self.device._data[SENSOR_ID] == 232:
                return "VOC,CO2,Scheduled_Vent"
            elif self.device._data[SENSOR_ID] == 234:
                return "CO2,Scheduled_Vent"
            elif self.device._data[SENSOR_ID] == 238:
                return "Scheduled_Vent"
            elif self.device._data[SENSOR_ID] == 246:
                return "Economizer"
            elif self.device._data[SENSOR_ID] == 248:
                return "VOC,CO2"
            elif self.device._data[SENSOR_ID] == 250:
                return "CO2"
            elif self.device._data[SENSOR_ID] == 252:
                return "VOC"
            elif self.device._data[SENSOR_ID] == 254:
                return "Nothing"
            else:
                return "Unknown_Combination"

        return self.device._data[SENSOR_ID]

    @property
    def unit_of_measurement(self) -> str | None:
        """Define unit of measurement."""
        return self._attr_native_unit_of_measurement

    @property
    def icon(self) -> str | None:
        """Define the icon."""
        return self._attr_icon

    @property
    def device_class(self) -> SensorDeviceClass | None:
        """Define the device class."""
        return self._attr_device_class

    @property
    def state_class(self) -> SensorStateClass | None:
        """Define the state class."""
        return self._attr_state_class

    @property
    def name(self) -> str | None:
        """Define name as description. This shows in the Sensor Name column of entities."""
        return f"{self._attr_description}"

    @property
    def unique_id(self) -> str | None:
        """Suggest the unique id of the entity. User never sees these."""
        return f"{self._attr_unique_id}"


class BuildEquinoxAAESensor(BuildEquinoxAAEEntity, SensorEntity):
    """Generic sensor template for CERV."""

    # in entity_platform, deciding entity_id:
    #   if entity_id is defined, make that the suggested_entity_id
    #   else if device and has_entity_name
    #       if use_device_name, then just use the devices name (e.g. all sensors named Softener)
    #       else, use device name + suggested_object_id
    #   else use suggested_object_id
    #   suggested_object_id is config_entry id or device default name ... generates numbers if name is the same

    # default ... sensor name is the property name alone (similar to specifying has_entity_name = True and use_device_name = False)
    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    # should_poll should be provided by the UpdateCoordinator

    def __init__(
        self,
        coordinator: BuildEquinoxUpdateCoordinator,
        device: CERV,
        sensor_id: str,
        description: str,
        unit_of_measurement: str | None,
        icon: str,
        device_class: SensorDeviceClass,
        state_class: SensorStateClass | None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, device, sensor_id)

        LOGGER.debug(f"Init for {description}")

        self._attr_sensor_id = sensor_id
        self._attr_description = description
        self._attr_device_class: SensorDeviceClass = device_class
        self._attr_icon = icon
        self._attr_native_unit_of_measurement = unit_of_measurement
        self._attr_state_class: SensorStateClass = state_class

        # make the name have CERV in it to help distinguish IDs
        self._attr_unique_id = "cerv_" + device._name + "_" + sensor_id
        self.entity_id = generate_entity_id(
            "sensor.{}", self._attr_unique_id, None, coordinator.hass
        )

    @property
    def sensor_id(self):
        """Return the property key needed to get values."""
        return self._attr_sensor_id

    @property
    def state(self) -> int | None:
        """Using devices stored property map, get the value from the dictionary."""
        SENSOR_ID = self.sensor_id

        LOGGER.debug(f"For {SENSOR_ID} got: {self.device._data[SENSOR_ID]}")
        return self.device._data[SENSOR_ID]

    @property
    def unit_of_measurement(self) -> str | None:
        """Define unit of measurement."""
        return self._attr_native_unit_of_measurement

    @property
    def icon(self) -> str | None:
        """Define the icon."""
        return self._attr_icon

    @property
    def device_class(self) -> SensorDeviceClass | None:
        """Define the device class."""
        return self._attr_device_class

    @property
    def state_class(self) -> SensorStateClass | None:
        """Define the state class."""
        return self._attr_state_class

    @property
    def name(self) -> str | None:
        """Define name as description. This shows in the Sensor Name column of entities."""
        return f"{self._attr_description}"

    @property
    def unique_id(self) -> str | None:
        """Suggest the unique id of the entity. User never sees these."""
        return f"{self._attr_unique_id}"


class BuildEquinoxZoneSensor(BuildEquinoxZoneEntity, SensorEntity):
    """Generic sensor template for CERV."""

    # in entity_platform, deciding entity_id:
    #   if entity_id is defined, make that the suggested_entity_id
    #   else if device and has_entity_name
    #       if use_device_name, then just use the devices name (e.g. all sensors named Softener)
    #       else, use device name + suggested_object_id
    #   else use suggested_object_id
    #   suggested_object_id is config_entry id or device default name ... generates numbers if name is the same

    # default ... sensor name is the property name alone (similar to specifying has_entity_name = True and use_device_name = False)
    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    # should_poll should be provided by the UpdateCoordinator

    def __init__(
        self,
        coordinator: BuildEquinoxUpdateCoordinator,
        device: CERV,
        sensor_id: str,
        description: str,
        unit_of_measurement: str | None,
        icon: str,
        device_class: SensorDeviceClass,
        state_class: SensorStateClass | None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, device, sensor_id)

        LOGGER.debug(f"Init for {description}")

        self._attr_sensor_id = sensor_id
        self._attr_description = description
        self._attr_device_class: SensorDeviceClass = device_class
        self._attr_icon = icon
        self._attr_native_unit_of_measurement = unit_of_measurement
        self._attr_state_class: SensorStateClass = state_class

        # make the name have CERV in it to help distinguish IDs
        self._attr_unique_id = "cerv_" + device._name + "_" + sensor_id
        self.entity_id = generate_entity_id(
            "sensor.{}", self._attr_unique_id, None, coordinator.hass
        )

    @property
    def sensor_id(self):
        """Return the property key needed to get values."""
        return self._attr_sensor_id

    @property
    def state(self) -> int | None:
        """Using devices stored property map, get the value from the dictionary."""
        SENSOR_ID = self.sensor_id

        LOGGER.debug(f"For {SENSOR_ID} got: {self.device._data[SENSOR_ID]}")
        return self.device._data[SENSOR_ID]

    @property
    def unit_of_measurement(self) -> str | None:
        """Define unit of measurement."""
        return self._attr_native_unit_of_measurement

    @property
    def icon(self) -> str | None:
        """Define the icon."""
        return self._attr_icon

    @property
    def device_class(self) -> SensorDeviceClass | None:
        """Define the device class."""
        return self._attr_device_class

    @property
    def state_class(self) -> SensorStateClass | None:
        """Define the state class."""
        return self._attr_state_class

    @property
    def name(self) -> str | None:
        """Define name as description. This shows in the Sensor Name column of entities."""
        return f"{self._attr_description}"

    @property
    def unique_id(self) -> str | None:
        """Suggest the unique id of the entity. User never sees these."""
        return f"{self._attr_unique_id}"
