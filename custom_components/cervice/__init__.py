"""Build Equinox Integration."""

from .const import API_TIMEOUT, DOMAIN, LOGGER, PLATFORMS, STARTUP_MESSAGE
from .exc import (
    BuildEquinoxAuthError,
    BuildEquinoxAuthExpiringError,
    BuildEquinoxNotAuthedError,
    CannotConnect,
)
from .update_coordinator import BuildEquinoxUpdateCoordinator
from .build_equinox import BuildEquinox

import asyncio
import async_timeout

from contextlib import suppress

from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession


async def async_setup_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Initialize via UI --- IF --- async_setup is not defined."""
    LOGGER.debug("__init__ async_setup_entry from")

    # config entry object contains: data, options, unique_id, source, state, update_listeners, and more
    # data contains the data property from the config_flow
    #    UI is configured to return:
    #       data.user_info (UI entry data just in case re-auth is needed)
    #       data.instance (title, devices, dsn[0], build_equinox)
    LOGGER.debug("title %s", config_entry.title)
    LOGGER.debug("data %s", config_entry.data)
    LOGGER.debug("options %s", config_entry.options)
    LOGGER.debug("unique_id %s", config_entry.unique_id)  # set to DSN
    LOGGER.debug("source %s", config_entry.source)

    # raise ConfigEntryNotReady

    # check existing DOMAIN for data
    if hass.data.get(DOMAIN) is None:
        LOGGER.debug("No DOMAIN ... setting %s", DOMAIN)
        hass.data.setdefault(DOMAIN, {})
        LOGGER.info(STARTUP_MESSAGE)
    LOGGER.debug(f"Domain is now: {hass.data[DOMAIN]}")

    # ican't serialize build_equinox objects in the config_entry, so re-instantiate here
    # if config_entry.data["instance"]["build_equinox"]:
    #     build_equinox = config_entry.data["instance"]["build_equinox"]
    # # except KeyError:
    # else:
    #     LOGGER.debug(
    #         "Build Equinox instance was not passed from config_entry ... creating one"
    #     )
    try:
        LOGGER.debug(f"Username is: {config_entry.data['user_input'][CONF_USERNAME]}")
        LOGGER.debug(
            f"Pass is {len(config_entry.data['user_input'][CONF_PASSWORD])} char long"
        )
        build_equinox = BuildEquinox(
            username=config_entry.data["user_input"][CONF_USERNAME],
            password=config_entry.data["user_input"][CONF_PASSWORD],
            websession=async_get_clientsession(hass),
        )
    except CannotConnect as exc:
        raise ConfigEntryNotReady from exc

    # connect_or_timeout will set API token and login
    # If devices doesn't exist from earlier login, then log in and get them
    if not build_equinox._devices:
        try:
            LOGGER.debug("Calling connect_or_timeout to sign in and ensure API tokens")
            # if successful, API will be initialized
            if not await async_connect_or_timeout(build_equinox):
                return False
        except CannotConnect as exc:
            raise ConfigEntryNotReady from exc

        LOGGER.debug("Got BE instance, obtaining devices")
        build_equinox._devices = await build_equinox.async_get_devices()

    # instance the data update coordinator with only supported_devices instead of all_devices
    LOGGER.debug("Setting coordinator")
    coordinator = BuildEquinoxUpdateCoordinator(hass, config_entry, build_equinox)

    # Fetch initial data so we have data when entities subscribe
    #
    # If the refresh fails, async_config_entry_first_refresh will
    # raise ConfigEntryNotReady and setup will try again later
    #
    # If you do not want to retry setup on failure, use
    # coordinator.async_refresh() instead
    #
    LOGGER.debug("refreshing coordinator")
    await coordinator.async_config_entry_first_refresh()

    if not coordinator.last_update_success:
        LOGGER.debug("refresh was not successful")
        raise ConfigEntryNotReady

    LOGGER.debug("calling add_update_listener(s)")

    # don't overwrite the entry_id itself ... add a properpty
    #     coordinator has an instance of api coordinator.build_equinox
    # hass.data[DOMAIN][config_entry.entry_id] = coordinator
    LOGGER.debug(f"entry_id was: {config_entry.entry_id}")
    hass.data[DOMAIN][config_entry.entry_id] = {}
    hass.data[DOMAIN][config_entry.entry_id]["coordinator"] = coordinator

    LOGGER.debug("Calling forward_entry_setup")
    # might be replaced with setups ... https://developers.home-assistant.io/docs/config_entries_index/
    await hass.config_entries.async_forward_entry_setups(config_entry, PLATFORMS)

    # HA docs signal updates
    config_entry.async_on_unload(config_entry.add_update_listener(async_update_options))
    # config_entry.add_update_listener(async_update_options)
    # config_entry.add_update_listener(async_reload_entry)

    LOGGER.debug("If we made it this far ... TRUE that setup is complete")
    return True


async def async_connect_or_timeout(build_equinox: BuildEquinox) -> bool:
    """Connect to BE."""
    LOGGER.debug("async_connect_or_timeout")
    try:
        async with async_timeout.timeout(API_TIMEOUT):
            LOGGER.debug("Signing into Build Equinox")
            await build_equinox.async_sign_in()

            return True
    except BuildEquinoxAuthError:
        LOGGER.error("Authentication error connecting to api")
        return False
    except TimeoutError as exc:
        LOGGER.error("Timeout expired")
        raise CannotConnect from exc


async def async_disconnect_or_timeout(coordinator: BuildEquinoxUpdateCoordinator):
    """Disconnect - Invalidate Access Token."""
    LOGGER.debug("Disconnecting from Api")
    async with async_timeout.timeout(API_TIMEOUT):
        with suppress(
            BuildEquinoxAuthError,
            BuildEquinoxAuthExpiringError,
            BuildEquinoxNotAuthedError,
        ):
            await coordinator.build_equinox.async_logout()
            return True


async def async_update_options(hass: HomeAssistant, config_entry: ConfigEntry):
    """Update options function for options flow events."""
    LOGGER.debug("async_update_options")
    # Reload the integration to re-instance the coordinator with a new update_interval / options
    # hass.config_entries.async_update_entry(
    #     config_entry, options=dict(config_entry.options)
    # )
    # await async_reload_entry(hass, config_entry)
    await hass.config_entries.async_reload(config_entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    LOGGER.debug("async_unload_entry")

    unloaded = all(
        await asyncio.gather(
            *[
                hass.config_entries.async_forward_entry_unload(config_entry, platform)
                for platform in PLATFORMS
            ]
        )
    )

    # coordinator = hass.data[DOMAIN][config_entry.entry_id]
    coordinator = hass.data[DOMAIN][config_entry.entry_id]["coordinator"]

    await async_disconnect_or_timeout(coordinator)

    if unloaded:
        hass.data[DOMAIN].pop(config_entry.entry_id)

    return unloaded


async def async_reload_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> None:
    """Reload config entry."""
    LOGGER.debug("async_reload_entry")

    await hass.config_entries.async_reload(config_entry.entry_id)
