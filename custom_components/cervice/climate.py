"""Support for Ecobee Thermostats."""

from __future__ import annotations

import collections
from collections.abc import Iterable
from typing import Any

import voluptuous as vol

from .cerv import CERV
from .update_coordinator import BuildEquinoxUpdateCoordinator

from homeassistant.components.climate import (
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
    FAN_AUTO,
    FAN_ON,
    PRESET_AWAY,
    PRESET_HOME,
    PRESET_SLEEP,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_TEMPERATURE,
    PRECISION_WHOLE,
    PRECISION_HALVES,
    PRECISION_TENTHS,
    STATE_OFF,
    STATE_ON,
    UnitOfTemperature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_platform,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import (
    AddConfigEntryEntitiesCallback,
    AddEntitiesCallback,
)
from homeassistant.helpers.entity import generate_entity_id
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import (
    LOGGER,
    DOMAIN,
)

ATTR_COOL_TEMP = "cool_temp"
ATTR_END_DATE = "end_date"
ATTR_END_TIME = "end_time"
ATTR_FAN_MIN_ON_TIME = "fan_min_on_time"
ATTR_FAN_MODE = "fan_mode"
ATTR_HEAT_TEMP = "heat_temp"
ATTR_RESUME_ALL = "resume_all"
ATTR_START_DATE = "start_date"
ATTR_START_TIME = "start_time"
ATTR_VACATION_NAME = "vacation_name"
ATTR_DST_ENABLED = "dst_enabled"
ATTR_MIC_ENABLED = "mic_enabled"
ATTR_AUTO_AWAY = "auto_away"
ATTR_FOLLOW_ME = "follow_me"
ATTR_SENSOR_LIST = "device_ids"
ATTR_PRESET_MODE = "preset_mode"
ATTR_TRIGGER_VENT_TIME = "vent_time"
ATTR_SET_CO2_MAX = "co2_max"
ATTR_SET_CO2_CONTROL = "co2_control"
ATTR_SET_VOC_MAX = "voc_max"
ATTR_SET_VOC_CONTROL = "voc_control"
ATTR_CLEAR_SCHEDULE_HOLD = "clear_schedule_hold"

DEFAULT_RESUME_ALL = False
PRESET_HOLD_HOME = "Holding Home"
PRESET_HOLD_AWAY = "Holding Away"
PRESET_HOLD_SLEEP = "Holding Sleep"
HAS_HEAT_PUMP = "hasHeatPump"

DEFAULT_MIN_HUMIDITY = 20
DEFAULT_MAX_HUMIDITY = 60

# Schema for trigger vent
TRIGGER_VENT_TIME_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.entity_ids,
        vol.Required(ATTR_TRIGGER_VENT_TIME): vol.Coerce(int),
    }
)

# Schema for set CO2
SET_CO2_MAX_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.entity_ids,
        vol.Required(ATTR_SET_CO2_MAX): vol.Coerce(int),
    }
)

# Schema for set CO2 control
SET_CO2_CONTROL_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.entity_ids,
        vol.Required(ATTR_SET_CO2_CONTROL): vol.Coerce(str),
    }
)

# Schema for set VOC
SET_VOC_MAX_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.entity_ids,
        vol.Required(ATTR_SET_VOC_MAX): vol.Coerce(int),
    }
)

# Schema for set VOC control
SET_VOC_CONTROL_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.entity_ids,
        vol.Required(ATTR_SET_VOC_CONTROL): vol.Coerce(str),
    }
)

# Schema for set clear schedule hold
SET_CLEAR_SCHEDULE_HOLD_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.entity_ids,
    }
)


SUPPORT_FLAGS = (
    ClimateEntityFeature.TARGET_TEMPERATURE
    | ClimateEntityFeature.PRESET_MODE
    | ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
    | ClimateEntityFeature.FAN_MODE
    | ClimateEntityFeature.TURN_ON
    | ClimateEntityFeature.TURN_OFF
)

SERVICE_TRIGGER_VENT = "trigger_vent"
SERVICE_SET_CO2_MAX = "co2_max"
SERVICE_SET_CO2_CONTROL = "co2_control"
SERVICE_SET_VOC_MAX = "voc_max"
SERVICE_SET_VOC_CONTROL = "voc_control"
SERVICE_CLEAR_SCHEDULE_HOLD = "clear_schedule_hold"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_devices: AddEntitiesCallback,
) -> None:
    """Set up the CERV climate."""
    LOGGER.debug("Climate async_setup_entry")

    # coordinator: BuildEquinoxUpdateCoordinator = hass.data[DOMAIN][config_entry.entry_id]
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

    for device in devices:
        LOGGER.debug(f"Working on adding sensors device: {device._serial}")
        sensors = []

        sensors += [
            BuildEquinoxClimate(
                coordinator,
                # config_entry,
                device,
            )
        ]

        # add devices will add a new device (with area selection)
        if len(sensors) > 0:
            async_add_devices(sensors)

    async def trigger_vent_service(service: ServiceCall) -> None:
        """Trigger a manual vent."""
        entity_id = service.data[ATTR_ENTITY_ID]
        # print(f"called service with {entity_id}")

        for cervClimate in sensors:
            # print(f"Comparing {cervClimate.entity_id} to {entity_id}")
            # climate.cerv_7008_plum to ['climate.cerv_7008_plum']
            if cervClimate.entity_id in entity_id:
                await cervClimate.trigger_vent(service.data)
                break

    async def co2_max_service(service: ServiceCall) -> None:
        """Set the max CO2."""
        entity_id = service.data[ATTR_ENTITY_ID]

        for cervClimate in sensors:
            if cervClimate.entity_id in entity_id:
                await cervClimate.set_co2_max(service.data)
                break

    async def co2_control_service(service: ServiceCall) -> None:
        """Set the CO2 control."""
        entity_id = service.data[ATTR_ENTITY_ID]

        for cervClimate in sensors:
            if cervClimate.entity_id in entity_id:
                await cervClimate.set_co2_control(service.data)
                break

    async def voc_max_service(service: ServiceCall) -> None:
        """Set the max VOC."""
        entity_id = service.data[ATTR_ENTITY_ID]

        for cervClimate in sensors:
            if cervClimate.entity_id == entity_id:
                await cervClimate.set_voc_max(service.data)
                break

    async def voc_control_service(service: ServiceCall) -> None:
        """Set the VOC control."""
        entity_id = service.data[ATTR_ENTITY_ID]

        for cervClimate in sensors:
            if cervClimate.entity_id in entity_id:
                await cervClimate.set_voc_control(service.data)
                break

    async def clear_scheduled_hold_service(service: ServiceCall) -> None:
        """Clear a schedule hold."""
        entity_id = service.data[ATTR_ENTITY_ID]
        # print(f"called service with {entity_id}")

        for cervClimate in sensors:
            # print(f"Comparing {cervClimate.entity_id} to {entity_id}")
            # climate.cerv_7008_plum to ['climate.cerv_7008_plum']
            if cervClimate.entity_id in entity_id:
                await cervClimate.async_clear_schedule_hold(service.data)
                break

    hass.services.async_register(
        DOMAIN,
        SERVICE_TRIGGER_VENT,
        trigger_vent_service,
        schema=TRIGGER_VENT_TIME_SCHEMA,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_CO2_MAX,
        co2_max_service,
        schema=SET_CO2_MAX_SCHEMA,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_CO2_CONTROL,
        co2_control_service,
        schema=SET_CO2_CONTROL_SCHEMA,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_VOC_MAX,
        voc_max_service,
        schema=SET_VOC_MAX_SCHEMA,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_VOC_CONTROL,
        voc_control_service,
        schema=SET_VOC_CONTROL_SCHEMA,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_CLEAR_SCHEDULE_HOLD,
        clear_scheduled_hold_service,
        schema=SET_CLEAR_SCHEDULE_HOLD_SCHEMA,
    )

    LOGGER.debug("Finished climate async_add_devices")


class BuildEquinoxClimateEntity(CoordinatorEntity, ClimateEntity):
    """Base methods for BuildEquinox entities."""

    has_entity_name = True  # sensor name is Softener property name ... because device exists by default
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    def __init__(
        self, coordinator: BuildEquinoxUpdateCoordinator, device: CERV
    ) -> None:
        """Init base methods."""
        super().__init__(coordinator, device)
        # super().__init__()

        self.device = device
        self.coordinator = coordinator

        # self.base_unique_id = device.name + "_" + device.device_serial_number
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self.device._serial)},
            manufacturer="Build Equinox",
            model="CERV",
            name=self.device._name,
            via_device=(DOMAIN, self.device._serial),
        )


class BuildEquinoxClimate(BuildEquinoxClimateEntity):
    """Climate entity."""

    _attr_precision = PRECISION_TENTHS
    _attr_temperature_unit = UnitOfTemperature.FAHRENHEIT
    _attr_min_humidity = DEFAULT_MIN_HUMIDITY
    _attr_max_humidity = DEFAULT_MAX_HUMIDITY
    _attr_fan_modes = [
        FAN_AUTO,
        FAN_ON,
        "Vent CO2",  # Auto set from state of unit
        "Vent VOC",  # Auto set from state of unit
        "Vent PMIn",  # Auto set from state of unit
        "Vent PCInVent Triggered",  # Auto set from state of unit
        "Vent Scheduled",  # Auto set from state of unit
        "Vent Blocked",  # Auto set from state of unit
        "Vent Free Cool",  # Auto set from state of unit
        "Vent Manual",  # User triggers unit to vent
    ]
    _attr_name = None
    _attr_has_entity_name = True

    has_entity_name = (
        True  # sensor name is  property name ... because device exists by default
    )
    use_device_name = False  # sensor name is property name ... because device name is turned off by this flag

    def __init__(
        self,
        coordinator: BuildEquinoxUpdateCoordinator,
        device: CERV,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, device)
        # super().__init__()

        self._data = device._data
        self._device = device
        self._serial = device._serial
        self.build_equinox = coordinator.build_equinox

        # make the name have CERV in it to help distinguish IDs
        self._attr_unique_id = "cerv_" + device._name
        self.entity_id = generate_entity_id(
            "sensor.{}", self._attr_unique_id, None, coordinator.hass
        )

        self.vacation = None
        self._last_active_hvac_mode = HVACMode.HEAT_COOL
        self._last_hvac_mode_before_aux_heat = HVACMode.HEAT_COOL
        self._hass = coordinator.hass

        # Identify available modes ... the Heat Pump should always be able to:
        self._attr_hvac_modes = []
        if self._data["HeatSetpt"]:
            self._attr_hvac_modes.append(HVACMode.HEAT)
        if self._data["CoolSetpt"]:
            self._attr_hvac_modes.append(HVACMode.COOL)
        if len(self._attr_hvac_modes) == 2:
            self._attr_hvac_modes.insert(0, HVACMode.HEAT_COOL)
        self._attr_hvac_modes.append(HVACMode.OFF)
        # self._sensors = self.remote_sensors

        self._preset_modes = [PRESET_AWAY, PRESET_HOME, PRESET_SLEEP]
        self._attr_preset_mode = [PRESET_AWAY, PRESET_HOME, PRESET_SLEEP]

    @property
    def supported_features(self) -> ClimateEntityFeature:
        """Return the list of supported features."""
        supported = SUPPORT_FLAGS

        # status keys only report if the equipment is active, so not always indicative of support
        # if self._data["status_extDehumStat"] or self._data["status_extHumStat"]:
        #     supported = supported | ClimateEntityFeature.TARGET_HUMIDITY

        for key in self._data:
            if "AAE" not in key:
                pass
            elif "DehumSetpt" in key and int(self._data[key]) > 0:
                # key contains id and dev index, split it from the string
                # e.g. AAE0-1_Property
                supported = supported | ClimateEntityFeature.TARGET_HUMIDITY
                # print(f"Supported climate features includes TARGET_HUMIDITY")
        if len(self.hvac_mode) > 1 and HVACMode.OFF in self.hvac_mode:
            supported = (
                supported | ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON
            )
        return supported

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra device specific state attributes."""
        attributes = [
            "Tfo",
            "RHfo",
            "VOC",
            "VOCOut",
            "CO2",
            "PC_in",
            "PC_out",
            "PM_in",
            "PM_out",
            "CO2Control",
            "co2Setpt",
            "VOCControl",
            "vocSetpt",
            "freeCoolEconOffset",
            "statusVent_CO2",
            "statusVent_VOC",
            "statusVent_HighOutdoorVOC",
            "statusVent_Beneficial",
            "statusVent_scheduledVentActive",
            "statusVent_PMIn",
            "statusVent_PCIn",
            "statusVent_HighOutPMPC",
            "status_extHeatStat",
            "status_extCoolStat",
            "status_extVentStat",
            "status_extDehumStat",
            "status_extHumStat",
            "status_geoStat",
            "status_extZoneStat",
            "status_extIntlockStat",
            "status_forceHeat",
            "status_forceCool",
            "status_ainVentActive",
            "status_switchStat",
        ]
        dictAttributes = {}
        for att in attributes:
            if att in self._data:
                dictAttributes[att] = self._data[att]
        return dictAttributes

    @property
    def current_temperature(self) -> float:
        """Return the current temperature."""
        return self._data["Tfi"]

    @property
    def target_temperature_high(self) -> float | None:
        """Return the upper bound temperature we try to reach."""
        if (
            self.hvac_mode == HVACMode.HEAT_COOL
            and self._data["coolSetpoint_Enabled"] == 1
        ):
            # This is likely too confusing for the user and causes
            # additional complexity when setting the target temp
            # maybe ... when freeCooling is 'active' ... then display this temp
            # and during that time ... if the temp is changed ... modify offset

            if self._data["freeCoolEconOffset"] >= 1 and (
                self._data["freeCoolEconEnabled"] >= 1
                or self._data["statusVent_Beneficial"] >= 1
            ):
                return self._data["CoolSetpt"] - self._data["freeCoolEconOffset"]
            else:
                return self._data["CoolSetpt"]

        return None

    @property
    def target_temperature_low(self) -> float | None:
        """Return the lower bound temperature we try to reach."""
        if (
            self.hvac_mode == HVACMode.HEAT_COOL
            and self._data["heatSetpoint_Enabled"] == 1
        ):
            return self._data["HeatSetpt"]
        return None

    @property
    def target_temperature_step(self) -> float:
        """Set target temperature step to halves."""
        return PRECISION_WHOLE

    @property
    def target_temperature(self) -> float | None:
        """Return the temperature we try to reach."""
        if self.hvac_mode == HVACMode.HEAT_COOL:
            return None
        if self.hvac_mode == HVACMode.HEAT:
            return self._data["HeatSetpt"]
        if self.hvac_mode == HVACMode.COOL:
            if self._data["freeCoolEconOffset"] >= 1 and (
                self._data["freeCoolEconEnabled"] >= 1
                or self._data["statusVent_Beneficial"] >= 1
            ):
                return self._data["CoolSetpt"] - self._data["freeCoolEconOffset"]
            else:
                return self._data["CoolSetpt"]

            # return self._data["CoolSetpt"]
        return None

    @property
    def fan(self):
        """Return the current fan status. TODO."""
        # Really it's always ON unless the unit is off or waiting for an assessment period?
        if self._data["status_forceOff"]:
            return STATE_OFF
        return STATE_ON

    @property
    def fan_mode(self) -> str | None:
        """Return the fan setting."""
        # This should maybe be:
        # 1. check mode
        # 2. get duty of fan in mode
        # 3. determine thresholds or custom fan mode (e.g. FAN_RECIRCULATE / FAN_BOOST / FAN_NORMAL) or something

        # attr fan modes: FAN_AUTO,
        # FAN_ON, "Vent CO2", "Vent VOC", "Vent Triggered",  "Vent Blocked"

        # This is likely more complicated than just "statusVent"
        # A mode indicator needs to be checked in case the unit is venting anyway
        # This should probably check operation mode
        if self._data["TriggerVentTime"] > 0 and self._data["Mode"] == 1:
            return "Vent Manual"
        elif (
            self._data["statusVent_HighOutdoorVOC"]
            or self._data["statusVent_HighOutPMPC"]
        ):
            return "Vent Blocked"
        elif self._data["statusVent_scheduledVentActive"]:
            return "Vent Scheduled"
        elif self._data["statusVent_Beneficial"]:
            return "Vent Free Cool"
        elif self._data["statusVent_PMIn"]:
            return "Vent PMIn"
        elif self._data["statusVent_PCIn"]:
            return "Vent PCIn"
        elif self._data["CO2Control"] == 1 and self._data["statusVent_CO2"]:
            return "Vent CO2"
        elif self._data["VOCControl"] == 1 and self._data["statusVent_VOC"]:
            return "Vent VOC"
        return FAN_AUTO

    @property
    def target_humidity(self) -> int | None:
        """Return the desired humidity set point."""
        # extDehumStat and extHumStat only relay state on/off of external accessory
        # if self._data["status_extDehumStat"] or self._data["status_extHumStat"]:
        for key in self._data:
            if "AAE" not in key:
                pass
            elif "DehumSetpt" in key and int(self._data[key]) > 0:
                # key contains id and dev index, split it from the string
                # e.g. AAE0-1_Property
                return int(self._data[key])
        return None

    @property
    def current_humidity(self) -> int | None:
        """Return the current humidity."""
        try:
            return int(self._data["RHfi"])
        except KeyError:
            return None

    @property
    def preset_modes(self) -> list[str] | None:
        """Return current preset mode."""
        # This should be the scheduled presets, of which, only HOME, AWAY, SLEEP are available
        # Use FAN modes for venting

        # if self._data["schedulingEnabled"] == 1:
        #     return [PRESET_AWAY, PRESET_HOME, PRESET_SLEEP]
        # # Should add "Recirculate", "Vent", etc.
        # else:
        #     return [PRESET_HOME]
        return [PRESET_AWAY, PRESET_HOME, PRESET_SLEEP]

    @property
    def preset_mode(self) -> str | None:
        """Return the current preset mode."""

        if self._data["schedulingEnabled"] == 1:
            if self._data["ActiveSchMode"] == 0:
                return PRESET_HOME
            elif self._data["ActiveSchMode"] == 1:
                return PRESET_AWAY
            elif self._data["ActiveSchMode"] == 2:
                return PRESET_SLEEP
        elif (
            self._data["schedulingEnabled"] == 0
            and self._data["schedulingForceMode"] == 0
        ):
            return PRESET_HOLD_HOME
        elif (
            self._data["schedulingEnabled"] == 0
            and self._data["schedulingForceMode"] == 1
        ):
            return PRESET_HOLD_AWAY
        elif (
            self._data["schedulingEnabled"] == 0
            and self._data["schedulingForceMode"] == 2
        ):
            return PRESET_HOLD_SLEEP
        else:
            return PRESET_HOME

        return None

    @property
    def hvac_mode(self) -> HVACMode | None:
        """Return current operation."""
        if self._data["status_forceOff"]:
            return HVACMode.OFF
        elif self._data["coolSetpoint_Enabled"] and self._data["heatSetpoint_Enabled"]:
            return HVACMode.HEAT_COOL
        elif (
            self._data["coolSetpoint_Enabled"]
            and not self._data["heatSetpoint_Enabled"]
        ):
            return HVACMode.COOL
        elif (
            not self._data["coolSetpoint_Enabled"]
            and self._data["heatSetpoint_Enabled"]
        ):
            return HVACMode.HEAT
        elif self._data["autoMode"] == 1:
            return HVACMode.AUTO
        else:
            return HVACMode.AUTO

    @property
    def hvac_action(self) -> HVACAction | None:
        """Return current HVAC action.

        We are unable to map all actions to HA equivalents.
        """
        if self._data["status_forceOff"]:
            return HVACAction.IDLE

        actions = []
        if self._data["TimeToDefrost"] != 0:
            actions += HVACAction.DEFROSTING
        if not self._data["status_forceOff"]:
            actions += HVACAction.FAN
        if (
            self._data["Tfi"] >= self._data["CoolSetpt"]
            and self._data["coolSetpoint_Enabled"]
        ):
            actions += HVACAction.COOLING
        if (
            self._data["Tfi"] <= self._data["HeatSetpt"]
            and self._data["heatSetpoint_Enabled"]
        ):
            actions += HVACAction.HEATING
        if self._data["status_extDehumStat"] == 1:
            actions += HVACAction.DRYING
        # if self._data["status_extHumStat"] == 1:
        #     actions += HVACAction.WETTING

        # TODO more actions ... check for specific heating/cooling

        for action in (
            HVACAction.HEATING,
            HVACAction.COOLING,
            HVACAction.DRYING,
            HVACAction.FAN,
            HVACAction.DEFROSTING,
        ):
            if action in actions:
                return action

        return HVACAction.IDLE

    async def async_set_hvac_mode(self, hvac_mode) -> None:
        """TODO."""
        return True

    async def async_set_preset_mode(self, preset_mode) -> None:
        """Sets a scheduled hold when preset_mode is selected from the UI climate entity."""

        await self.build_equinox.async_set_schedule_hold(self._serial, preset_mode)

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Call service."""
        # Triggered Vent Time goes from 0 to {user_set}
        # dataType=w&updateVals%5BTriggerVentTime%5D=15
        # dataType=pending
        # {"TriggerVentTime":15}

        # And the stop goes from 15 to 0
        # dataType=w&updateVals%5BTriggerVentTime%5D=0
        # datatType=pending
        # {"TriggerVentTime":0}

        if fan_mode == "Vent Manual":
            # set the vent
            await self.build_equinox.async_set_vent_manual(15)
        return True

    async def async_turn_on(self) -> None:
        """TODO."""
        return True

    async def async_set_humidity(self, humidity: int) -> None:
        """Sets the target humidity.

        Only Dehum is supported.
        """

        if not (0 <= humidity <= 100):
            raise ValueError(
                f"Invalid set_humidity value (must be in range 0-100): {humidity}"
            )

        for key in self._data:
            if "AAE" not in key:
                pass
            elif "DehumSetpt" in key and int(self._data[key]) > 0:
                # key contains id and dev index, split it from the string
                # e.g. AAE0-1_Property
                devIndex = str(key).split("-")[1].split("_")[0]

        await self.build_equinox.async_set_humidity(
            self._device._serial, devIndex, humidity
        )

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Sets the low/high temperature when device is in heat/cool mode."""
        low_temp = kwargs.get(ATTR_TARGET_TEMP_LOW)
        high_temp = kwargs.get(ATTR_TARGET_TEMP_HIGH)

        if self.hvac_mode == HVACMode.HEAT_COOL and (
            low_temp is not None or high_temp is not None
        ):
            # If in 'free cooling economizer', show/set that temp/offset instead
            if self._data["freeCoolEconOffset"] >= 1 and (
                self._data["freeCoolEconEnabled"] >= 1
                or self._data["statusVent_Beneficial"] >= 1
            ):
                # return self._data["CoolSetpt"] - self._data["freeCoolEconOffset"]
                LOGGER.debug("Set temperature during free cool is not implemented yet")
            else:
                # return self._data["CoolSetpt"]

                await self.build_equinox.async_set_target_temperatures(
                    self._serial, low_temp, high_temp
                )

    async def trigger_vent(self, service_data):
        """Trigger vent with user-specified parameters."""
        time = service_data[ATTR_TRIGGER_VENT_TIME]
        # print(f"Called into trigger_vent with: {time}")

        # time must be 15 / 30 / 45 / 60 / 75 / 90 / 105 / 120
        allowed_times = [15, 30, 45, 60, 75, 90, 105, 120]
        if time not in allowed_times:
            while True:
                time = time + 1
                if time in allowed_times or int(time) > 120:
                    break

        # set the vent
        await self.build_equinox.async_set_vent_manual(self._serial, time)

        return True

    async def set_co2_max(self, service_data):
        """Set CO2 Max with user-specified parameters."""
        co2_max = service_data[ATTR_SET_CO2_MAX]

        await self.build_equinox.async_set_co2_max(self._serial, co2_max)

        return True

    async def set_co2_control(self, service_data):
        """Set CO2 control with user-specified parameters."""
        co2_control = service_data[ATTR_SET_CO2_CONTROL]

        # Convert on/off to 1/0
        if co2_control == "on":
            co2_control = 1
        else:
            co2_control = 0

        # Call update if the setting is different
        if self._data["CO2Control"] != co2_control:
            await self.build_equinox.async_set_co2_control(self._serial, co2_control)

        return True

    async def set_voc_max(self, service_data):
        """Set VOC Max with user-specified parameters."""
        voc_max = service_data[ATTR_SET_VOC_MAX]

        await self.build_equinox.async_set_voc_max(self._serial, voc_max)
        return True

    async def set_voc_control(self, service_data):
        """Set VOC control with user-specified parameters."""
        voc_control = service_data[ATTR_SET_VOC_CONTROL]

        # Convert on/off to 1/0
        if voc_control == "on":
            voc_control = 1
        else:
            voc_control = 0

        # Call update if the setting is different
        if self._data["VOCControl"] != voc_control:
            await self.build_equinox.async_set_voc_control(self._serial, voc_control)

        return True

    async def async_clear_schedule_hold(self, service_data):
        """Clear a preset/schedule hold."""
        await self.build_equinox.async_clear_schedule_hold(self._serial)
        return True
