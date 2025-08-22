"""Constants for Cervice Custom Component"""

from typing import Final
from logging import getLogger
from homeassistant.const import Platform

LOGGER = getLogger(__package__)

# Basic information
CLIENT: Final = "client"
DOMAIN: Final = "cervice"
DEFAULT_NAME = DOMAIN
NAME = "CERV-ICE"
ISSUE_URL = "https://github.com/rewardone/homeassistant-cerv-ice/issues"
VERSION = "1.0..0"

# Polling
API_TIMEOUT = 20

# Configuration and options
CONF_ENABLED = "enabled"

# Platforms
# Platform.BUTTON, Platform.SWITCH, Platform.BINARY_SENSOR
PLATFORMS = [Platform.BINARY_SENSOR, Platform.CLIMATE, Platform.SENSOR]

STARTUP_MESSAGE = f"""
-------------------------------------------------------------------
{NAME}
Version: {VERSION}
This is a custom integration!
If you have any issues with this you need to open an issue here:
{ISSUE_URL}
-------------------------------------------------------------------
"""
