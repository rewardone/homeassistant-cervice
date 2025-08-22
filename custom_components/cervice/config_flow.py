"""Config Flow for Build Equinox integration"""

import aiohttp
import asyncio
import async_timeout
from .build_equinox import BuildEquinox
from collections.abc import Mapping

from homeassistant import config_entries, core
from homeassistant.config_entries import ConfigEntry, OptionsFlow
from homeassistant.core import callback
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import homeassistant.helpers.config_validation as cv
from json import loads
from typing import Any, Optional

from re import compile as recompile
from urllib import parse as urlparse

import voluptuous as vol

from .const import (
    API_TIMEOUT,
    DOMAIN,
    LOGGER,
)

from .exc import (
    BuildEquinoxError,  # General error
    BuildEquinoxAuthError,  # Error during authentication process
    BuildEquinoxNotAuthedError,  # Auth expired or literally not authed yet
    CannotConnect,  # HA
    InvalidAuth,  # HA
    UnknownAuth,  # HA
)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): selector.TextSelector(
            selector.TextSelectorConfig(
                type=selector.TextSelectorType.EMAIL, autocomplete="email"
            )
        ),
        vol.Required(CONF_PASSWORD): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
        ),
        vol.Optional("update_interval", default=30): cv.positive_int,
    }
)

""" Validate and Login"""


async def validate_email(hass: core.HomeAssistant, data: Mapping[str, Any]) -> bool:
    """Validate the username is an email address."""

    LOGGER.debug("_validate_email")
    email_regex = "(?:[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*|\"(?:[\\x01-\\x08\\x0b\\x0c\\x0e-\\x1f\\x21\\x23-\\x5b\\x5d-\\x7f]|\\\\[\\x01-\\x09\\x0b\\x0c\\x0e-\\x7f])*\")@(?:(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?|\\[(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?|[a-z0-9-]*[a-z0-9]:(?:[\\x01-\\x08\\x0b\\x0c\\x0e-\\x1f\\x21-\\x5a\\x53-\\x7f]|\\\\[\\x01-\\x09\\x0b\\x0c\\x0e-\\x7f])+)\\])"
    compiled = recompile(email_regex)
    matches = compiled.findall(data[CONF_USERNAME])
    if not matches:
        return False
    else:
        return True


async def async_validate_input(
    hass: core.HomeAssistant, user_input: Mapping[str, Any]
) -> tuple[dict[str, str] | None, dict[str, str]]:
    """Validate form input using email andd input validator functions."""
    LOGGER.debug("_async_validate_input")
    errors = {}
    info = None

    # _validate_email will return false if issues and nothing if OK
    email = await validate_email(hass, user_input)
    LOGGER.debug(email)
    if not email:
        errors["base"] = "must_be_email"
        return info, errors

    # noinspection PyBroadException
    # now that input validation has succeeded, proceed with auth attempt
    try:
        info = await validate_auth(hass, user_input)
    except CannotConnect:
        errors["base"] = "cannot_connect"
    except InvalidAuth:
        errors["base"] = "invalid_auth"
    except UnknownAuth:
        errors["base"] = "unknown"

    return info, errors


async def validate_auth(
    hass: core.HomeAssistant, data: Mapping[str, Any]
) -> None:  # dict[str, str]:
    """Actually test the user input allows us to connect."""

    LOGGER.debug("_validate_input")
    build_equinox = BuildEquinox(
        username=data[CONF_USERNAME],
        password=data[CONF_PASSWORD],
        websession=async_get_clientsession(hass),
    )

    try:
        async with async_timeout.timeout(API_TIMEOUT):
            LOGGER.debug("Initialize connection")
            valid_auth = await build_equinox.async_sign_in()
    except (TimeoutError, aiohttp.ClientError, TypeError) as error:
        LOGGER.error(error)
        raise CannotConnect("Unable to connect.") from error
    except BuildEquinoxAuthError as error:
        LOGGER.error(error)
        raise InvalidAuth(
            "Username or password incorrect. Please check your credentials."
        ) from error
    except Exception as error:
        LOGGER.exception("Unexpected exception")
        LOGGER.error(error)
        raise UnknownAuth("An unknown error occurred") from error

    if valid_auth:
        LOGGER.debug("Got BE instance, obtaining devices")
        devices = await build_equinox.async_get_devices()

        # Return info that you want to store in the config entry.
        # maybe we don't need to return the BE object ...
        info = {
            "title": f"Build Equinox - {data[CONF_USERNAME]}",
            "serial": ",".join(devices),
            #    "build_equinox": build_equinox,
        }
        LOGGER.debug(info)
        return info
    else:
        raise BuildEquinoxAuthError("Auth did not return a successful response.")


class BuildEquinoxFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle config flow(s) for Build Equinox."""

    # Must be cloud polling until an EnOcean integration is made
    VERSION = 1
    CONNECTION_CLASS = config_entries.CONN_CLASS_CLOUD_POLL

    LOGGER.debug("In data entry flow")

    def __init__(self) -> None:
        """Initialize."""
        self._errors = {}

    async def _show_config_form(self, user_input):  # pylint: disable=unused-argument
        """Show the configuration form to edit location data."""
        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=self._errors
        )

    async def async_step_user(
        self, user_input: Optional[dict[str, Any]] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Step: User.

        User initiates flow via user interface or when discovered and the discovery step is not defined
        """

        LOGGER.debug("async step user")
        self._errors = {}

        if user_input is not None:
            LOGGER.debug("Got user input")
            # validate_input calls validate_auth, which returns info, errors
            # info contains: title, serial
            info, self._errors = await async_validate_input(self.hass, user_input)
            if info:
                LOGGER.debug("Got info ... checking unique_id")
                # info["serial"] is dict.keys()
                for serial in info["serial"]:
                    await self.async_set_unique_id(serial)
                    self._abort_if_unique_id_configured()

                LOGGER.debug("Serial is unique, creating entry")
                # This returns the whole 'info' object, which contains build_equinox
                return self.async_create_entry(
                    title=f"Build Equinox - {info['serial']}",
                    data={
                        "user_input": user_input,
                        "instance": info,
                    },
                )

            LOGGER.debug("user input, but failed validation ... showing config form")
            return await self._show_config_form(user_input)

        LOGGER.debug("no user input ... showing config form")
        return await self._show_config_form(user_input)

    # async def async_step_reauth(self, user_input: Mapping[str, Any]) -> FlowResult:
    #     """Handle re-auth if login is invalid."""
    #     errors: dict[str, str] = {}
    #     LOGGER.debug("async_step_reauth")

    #     if user_input is not None:
    #         _, errors = await self._async_validate_input(user_input)

    #         if not errors:
    #             errors = {"base": "unknown"}
    #             if entry := await self.async_set_unique_id(self.unique_id):
    #                 self.hass.config_entries.async_update_entry(entry, data=user_input)
    #                 return self.async_abort(reason="reauth_successful")

    #         if errors["base"] != "invalid_auth":
    #             return self.async_abort(reason=errors["base"])

    #     return self.async_show_form(
    #         step_id="reauth",
    #         data_schema=STEP_USER_DATA_SCHEMA,
    #         errors=errors,
    #     )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Get/Enable options flow for this handler."""
        return BuildEquinoxOptionsFlowHandler(config_entry)


class BuildEquinoxOptionsFlowHandler(config_entries.OptionsFlow):
    """Options flow handler for Build Equinox."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize the options flow."""
        # self.config_entry = config_entry
        self._errors = None

    async def _show_options_form(self, user_input):  # pylint: disable=unused-argument
        """Show the options form to edit location and update interval. Step is always 'init'."""

        STEP_OPTION_DATA_SCHEMA = vol.Schema(
            {
                vol.Optional(
                    "update_interval",
                    default=self.config_entry.data["user_input"]["update_interval"],
                ): cv.positive_int
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=STEP_OPTION_DATA_SCHEMA,
            errors=self._errors,
        )

    async def async_step_init(
        self, user_input: Optional[dict[str, Any]] | None = None
    ) -> FlowResult:  # pylint: disable=unused-argument
        """Manage the options. First step is always init: https://developers.home-assistant.io/docs/config_entries_options_flow_handler#flow-handler."""

        LOGGER.debug("async set (options) init")
        self._errors = {}

        if user_input is not None:
            LOGGER.debug("Options flow user_input: %s", user_input)
            # value of data will be set on the options property of our config_entry

            # thanks to: https://community.home-assistant.io/t/config-flow-how-to-update-an-existing-entity/522442/7

            # We technically don't want to re-create the entity, just update the entity
            # return self.async_create_entry(
            #     title="Some options",
            #     data={
            #         "user_input": user_input,
            #     },
            # )

            # update the config entry instead of re-creating
            self.hass.config_entries.async_update_entry(
                self.config_entry, options=user_input
            )

            # return a blank config entry so the listener in __init__ can reload the integration
            return self.async_create_entry(title=None, data=None)

        return await self._show_options_form(user_input)
