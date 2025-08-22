"""Exceptions."""

from homeassistant import exceptions

# Default messages
AUTH_EXPIRED_MESSAGE = "Authentication expired.  Re-authenticate and retry."
AUTH_FAILURE_MESSAGE = "Error authenticating."
NOT_AUTHED_MESSAGE = "Not authenticated.  Authenticate first and retry."


class BuildEquinoxError(RuntimeError):
    """Parent class for all Build Equinox exceptions."""


class BuildEquinoxAuthError(BuildEquinoxError):
    """Exception authenticating."""

    def __init__(self, msg=AUTH_FAILURE_MESSAGE, *args):
        super().__init__(msg, *args)


class BuildEquinoxAuthExpiringError(BuildEquinoxError):
    """Authentication expired and needs to be refreshed."""

    def __init__(self, msg=AUTH_EXPIRED_MESSAGE, *args):
        super().__init__(msg, *args)


class BuildEquinoxNotAuthedError(BuildEquinoxError):
    """Shark not authorized."""

    def __init__(self, msg=NOT_AUTHED_MESSAGE, *args):
        super().__init__(msg, *args)


class BuildEquinoxReadOnlyPropertyError(BuildEquinoxError):
    """Tried to set a read-only property."""

    pass


class CannotConnect(exceptions.HomeAssistantError):
    """Error to indicate we cannot connect."""


class ConfigEntryAuthFailed(exceptions.HomeAssistantError):
    """Error to indicate config entry auth failed."""


class InvalidAuth(exceptions.HomeAssistantError):
    """Error to indicate there is invalid auth."""


class UnknownAuth(exceptions.HomeAssistantError):
    """Error to indicate there is an uncaught auth error."""
