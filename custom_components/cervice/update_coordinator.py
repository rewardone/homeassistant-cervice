"""Data update coordinator for Build Equinox devices."""

from __future__ import annotations
from .const import API_TIMEOUT, DOMAIN, LOGGER, PLATFORMS
from .build_equinox import BuildEquinox
from .exc import (
    BuildEquinoxError,  # General error
    BuildEquinoxAuthError,  # Error during authentication process
    BuildEquinoxNotAuthedError,  # Auth expired or literally not authed yet
    ConfigEntryAuthFailed,
)

import asyncio
from async_timeout import timeout

from datetime import datetime, timedelta, time

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed


class BuildEquinoxUpdateCoordinator(DataUpdateCoordinator[bool]):
    """Define a wrapper class to update Build Equinox data."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        build_equinox: BuildEquinox,
    ) -> None:
        """Set up the BuildEquinoxUpdateCoordinator class."""
        LOGGER.debug("coordinator init")

        self.build_equinox = build_equinox

        # make a dict of serials with their device objects
        self.build_equinox_devices = build_equinox._devices
        LOGGER.debug(f"self devices map: {self.build_equinox_devices}")

        self._config_entry = config_entry
        self._hass = hass
        self.platforms = PLATFORMS
        self.first_fetch = True
        self.midnight = time(0, 0, 0)

        update_interval = config_entry.data["user_input"]["update_interval"]

        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_interval=timedelta(seconds=update_interval),
        )
        LOGGER.debug("coordinator setup complete")

    @staticmethod
    async def _async_update_devices(self) -> None:
        """Asynchronously update the data for a devices."""
        LOGGER.debug("async_update_devices")
        async with timeout(API_TIMEOUT):
            try:
                LOGGER.debug("starting async_update")
                home = await self.build_equinox.async_get_home_readings()
                acc = await self.build_equinox.async_get_acc_readings()

                # these only need to be fetched every so often ...
                # fetch upon setup, but not again until midnight every day
                if self.first_fetch:
                    filters = await self.build_equinox.async_get_filter_readings()
                    uv = await self.build_equinox.async_get_uv_readings()
                    self.first_fetch = False
                else:
                    now = datetime.now()
                    if now.time() == self.midnight:
                        filters = await self.build_equinox.async_get_filter_readings()
                        uv = await self.build_equinox.async_get_uv_readings()
                return True
            except Exception as err:
                LOGGER.exception("Unexpected error updating Build Equinox devices")
                raise UpdateFailed(err) from err

    async def _async_update_data(self) -> bool:
        """Loop through online devices and call update."""
        LOGGER.debug("_async_update_data")

        # If configuration options have changed ... update them now:
        config_entry = self.hass.config_entries.async_get_entry(
            self._config_entry.entry_id
        )
        # LOGGER.debug("Config entry data: %s", config_entry.data)
        # LOGGER.debug("Config entry options: %s", config_entry.options)
        if "update_interval" in config_entry.options.keys():
            if self.update_interval != timedelta(
                seconds=config_entry.options["update_interval"]
            ):
                LOGGER.debug(
                    "Updating update-interval to: %i",
                    config_entry.options["update_interval"],
                )
                self.update_interval = timedelta(
                    seconds=config_entry.options["update_interval"]
                )

        # Check auth and refresh if needed
        # try:
        #     LOGGER.debug("checking auth token expiry")
        #     if self.build_equinox.token_expiring_soon:
        #         await self.build_equinox.async_refresh_auth()
        #     elif datetime.now() > self.build_equinox.auth_expiration - timedelta(
        #         seconds=600
        #     ):
        #         await self.build_equinox.async_refresh_auth()
        # except (
        #     BuildEquinoxAuthError,
        #     BuildEquinoxNotAuthedError,
        #     BuildEquinoxAuthExpiringError,
        # ) as err:
        #     LOGGER.debug("Bad auth state.  Attempting re-auth", exc_info=err)
        #     raise ConfigEntryAuthFailed from err
        # except Exception as err:
        #     LOGGER.exception(
        #         "Unexpected error updating devices.  Attempting re-auth"
        #     )
        #     raise UpdateFailed(err) from err

        # get the objects by dsn from the build_equinox_devices dict
        LOGGER.debug("async_update_data: Updating device data for devices")

        try:
            # update_devices will get data for all devices in a single call, and call each
            # device object in the devices dictionary to set their data properties
            return await self._async_update_devices(self)
        except Exception as err:
            LOGGER.exception(f"Unexpected error updating devices: {err}")
            # raise UpdateFailed(err) from err
