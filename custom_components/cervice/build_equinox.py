import aiohttp
import asyncio
from .cerv import CERV
from .const import LOGGER
from json import loads
from typing import Any, Optional
from urllib import parse as urlparse

# TODO ServiceCall replace filter
# TODO ServiceCall replace UV
# TODO BinarySensors?
# TODO set preset mode


class BuildEquinox:
    """Simple Web Connector.

    Sleep is due to: https://github.com/aio-libs/aiohttp/issues/4549
    """

    def __init__(
        self,
        username: str,
        password: str,
        websession: Optional[aiohttp.ClientSession] | None = None,
        proxies: Optional[dict] | None = None,
        ssl: Optional[bool] | None = None,
    ) -> None:
        """Init docstring."""
        self._email = username
        self._password = password
        self._websession = websession
        self._proxies = proxies
        self._ssl = ssl
        self._url = "https://buildequinox.com/cervice"
        self._headers = {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
            "Origin": "https://buildequinox.com",
            "Referer": "https://buildequinox.com/cervice/",
        }
        self._devices = {}

    def __str__(self):
        """Enable toString() for object."""
        return "Build Equinox Object"

    async def ensure_session(self) -> aiohttp.ClientSession:
        """Ensure that we have an aiohttp ClientSession."""
        if self._websession is None:
            # connector = aiohttp.TCPConnector(limit=5)
            # self._websession = aiohttp.ClientSession(connector = connector)
            self._websession = aiohttp.ClientSession()
        return self._websession

    @property
    def _login_data(self) -> str:
        """Prettily formatted data for the login flow."""
        return f"try=login&email={urlparse.quote(self._email)}&pass={urlparse.quote(self._password)}"

    def _get_headers(self, fn_kwargs) -> dict[str, str]:
        """Extract the headers element from fn_kwargs, removing it if it exists.

        ~~and updating with self.auth_header.~~
        """
        try:
            headers = fn_kwargs["headers"]
        except KeyError:
            headers = {}
        else:
            del fn_kwargs["headers"]
        # headers.update(self.auth_header)
        return headers

    # async def async_request(self, http_method: str, url: str, **kwargs):
    #     """Perform an arbitrary request using the aiohttp library asynchronously"""
    #     session = await self.ensure_session()
    #     headers = self._get_headers(kwargs)
    #     return session.request(http_method, url, headers=headers, **kwargs).text()

    async def async_sign_in(self):
        """Authenticate to Build Equinox asynchronously using a POST with credentials.."""
        session = await self.ensure_session()

        login_data = self._login_data
        async with session.post(
            f"{self._url:s}/CERVLoginCheck_v2.php",
            data=login_data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as login:
            await asyncio.sleep(0.001)
            resp = await login.text()
            respJson = loads(resp)
            if respJson["Success"]:
                return True
            else:
                # raise "AuthError"
                return False

    async def async_get_devices(self):
        """Get sidebar Units for device data. With a logged-in session, this should return devices."""

        session = await self.ensure_session()
        async with session.post(
            f"{self._url:s}/CERVLoginCheck_v2.php",
            data="try=getSidebarUnits",
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as devicesResp:
            await asyncio.sleep(0.001)
            devices = await devicesResp.text()

            respJson = loads(devices)
            if (
                "Message" in respJson
                and respJson["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_get_devices()
                else:
                    raise "AuthError"
            else:
                # if respJson["Success"]:
                for device in respJson["Result"]:
                    # self._devices[device["CERVSerial"]] = {
                    #     "CERVName"          : device["CERVName"]        ,
                    #     "CERVSerial"        : device["CERVSerial"]      ,
                    #     "GatewaySerial"     : device["GatewaySerial"]   ,
                    #     "CERVCodeVersion"   : device["CERVCodeVersion"] ,
                    #     "TouchscreenVer"    : device["TouchscreenVer"]
                    # }
                    self._devices[device["CERVSerial"]] = CERV(device)

                return self._devices
            return False

    async def async_get_home_readings(self):
        """Get the current readings of the device."""

        session = await self.ensure_session()
        # async with self.ensure_session as session:
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data="dataType=c",
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as CERVDataResp:
            await asyncio.sleep(0.001)
            CERVData = await CERVDataResp.text()

            respJson = loads(CERVData)
            if (
                "Message" in respJson
                and respJson["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_get_home_readings()
                else:
                    raise "AuthError"
            else:
                # respJson = loads(CERVData)
                # Endpoint returns a dictionary for each device
                # need a type check for array
                # for device in respJson:
                serial = respJson["CERVSerial"]
                if serial:
                    try:
                        await self._devices[serial].set_data(respJson)
                        return True
                    except Exception as e:
                        LOGGER.error(f"Error retrieving data for {serial}: {e}")
                else:
                    LOGGER.warning(
                        f"No serial from response when attempting to update data"
                    )
                # raise ("No serial from response when attempting to update data.")

                # tfi/tfo   == temperature in/out
                # RHfi/RHfo == relative humidity in/out
                # tti/tto   == temp to in/out
                # 'Modes'   == 0 = recirc-cool, 1 = vent-cool, 2 = free-cool, 3 = recirc-heat, 4 = vent-heat, 5 = free-heat, 6 = vent setpoint, 7 = off, 8 = Assess, 11 = Recirculation
                # HEATCOOL  == 0 = cool, 1 = heat
                # everything else is pretty explanatory, some datapoints are omitted

            # return self._data
            return False

    async def async_get_acc_readings(self):
        """Get the current readings of the accessory devices.

        This includes Wireless, AUX Out, AUX In, etc.
        """

        session = await self.ensure_session()
        # async with self.ensure_session as session:
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data="dataType=cAoutAinEn",
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as CERVDataResp:
            await asyncio.sleep(0.001)
            CERVData = await CERVDataResp.text()

            aae = loads(CERVData)
            if "Message" in aae and aae["Message"] == "You are not currently logged in":
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_get_acc_readings()
                else:
                    raise "AuthError"
            else:
                # aae = loads(CERVData)
                try:
                    serial = aae[0]["CERVSerial"]
                    await self._devices[serial].set_aae(aae)
                    return True
                except Exception as e:
                    LOGGER.error(f"Error retrieving data for {serial}: {e}")

            return False

    async def async_get_filter_readings(self):
        """Get the current readings of the filters."""

        session = await self.ensure_session()
        # async with self.ensure_session as session:
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data="dataType=cFilters",
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as CERVDataResp:
            await asyncio.sleep(0.001)
            CERVData = await CERVDataResp.text()

            filters = loads(CERVData)
            if (
                "Message" in filters
                and filters["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_get_filter_readings()
                else:
                    raise "AuthError"
            else:
                # filters = loads(CERVData)
                try:
                    # don't need ReplacementStyle since it is part of "c"
                    filterProps = [
                        "CurrentHours",
                        "ReplaceHours",
                        "LastReplaced",
                    ]
                    for filt in filters:
                        LOGGER.debug(f"working on filt: {filt}")
                        for prop in filterProps:
                            serial = filt["CERVSerial"]
                            filterType = filt["Type"]
                            name = f"{filterType}_{prop}"
                            # This should really be in device.set_{} function
                            self._devices[serial]._data[name] = filt[prop]
                    return True
                except Exception as e:
                    LOGGER.error(
                        f"Error retrieving data for {serial} ... filters: {filters} ... {e}"
                    )

            return False

    async def async_get_uv_readings(self):
        """Get the current readings of the UV bulb."""

        session = await self.ensure_session()
        # async with self.ensure_session as session:
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data="dataType=cUV",
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as CERVDataResp:
            await asyncio.sleep(0.001)
            CERVData = await CERVDataResp.text()

            cUV = loads(CERVData)
            if "Message" in cUV and cUV["Message"] == "You are not currently logged in":
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_get_uv_readings()
                else:
                    raise "AuthError"
            else:
                try:
                    # don't need ReplacementStyle since it is part of "c"
                    uvProps = [
                        "CurrentHours",
                        "ReplaceHours",
                        "LastReplaced",
                    ]
                    for uv in cUV:
                        for prop in uvProps:
                            serial = uv["CERVSerial"]
                            uvType = uv["Type"]
                            name = f"{uvType}_{prop}"
                            # This should really be in device.set_{} function
                            self._devices[serial]._data[name] = uv[prop]
                    return True
                except Exception as e:
                    LOGGER.error(f"Error retrieving data for {serial}: {e}")

            return False

    async def async_pending(self, serial, property, originalValue):
        """For a particular property, occasionally send 'pending' until the value has changed."""

        session = await self.ensure_session()
        data = "dataType=pending"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as confirmChange:
            # need to wait for server to process, and for the unit to check-in
            await asyncio.sleep(30)
            try:
                confirmedChange = await confirmChange.text()
            except Exception as e:
                pass

            confirmedChange = loads(confirmedChange)
            # check not authed
            if (
                "Message" in confirmedChange
                and confirmedChange["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    return await self.async_pending(serial, property, originalValue)
                else:
                    raise "AuthError"
            # check if property changed, and return if so
            # if CoolSetpt, need to also check HeatSetpt and vice versa
            elif self._devices[serial]._data[property] != originalValue or (
                property in ["CoolSetpt", "HeatSetpt"]
                and (
                    self._devices[serial]._data["CoolSetpt"] != originalValue
                    or self._devices[serial]._data["HeatSetpt"] != originalValue
                )
            ):
                LOGGER.debug(
                    f"Confirmed property changed from {originalValue} to {self._devices[serial]._data[property]}."
                )
                return True
            # pending 'could' return a dict or list of values awaiting to be changed, if the response is empty
            # the change should be accepted
            elif len(confirmedChange) == 0:
                LOGGER.debug(f"Got empty response {confirmedChange} from pending.")
            else:
                LOGGER.debug(
                    f"Try pending again. Property is {self._devices[serial]._data[property]} and origValue is {originalValue} and pending is: {confirmedChange}"
                )
                return await self.async_pending(serial, property, originalValue)

            return False

    async def async_set_humidity(self, serial, devIndex, humidity, fanIntlock=2):
        """Set the humidity value.

        Setting values takes a while before updates are seen ...

        Serial of the device
        devIndex of the device
        Humidity to target
        Fan Interlock (2 == yes)
        """

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=set_Aout&dataRow%5BCERVSerial%5D={serial}&dataRow%5BAO_DevIndex%5D={devIndex}&dataRow%5BAO_Function%5D=4&dataRow%5BAO_FanIntlock%5D={fanIntlock}&dataRow%5BAO_SenLink%5D=255&dataRow%5BAO_Val%5D={humidity}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setHumResp:
            await asyncio.sleep(0.001)
            setHum = await setHumResp.text()

            try:
                setHum = loads(setHum)
            except Exception as e:
                pass

            if (
                setHum
                and "Message" in setHum
                and setHum["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_humidity(
                        serial, devIndex, humidity, fanIntlock=2
                    )
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(
                    f"Set {serial} hum on devIndex{devIndex} to {humidity}% with fanIntLock {fanIntlock}"
                )
                return True

            return False

    async def async_set_target_temperatures(self, serial, temp_low, temp_high):
        """Set the cooling setpoint value.

        Setting values takes a while before updates are seen ...
        """

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&updateVals%5BCoolSetpt%5D={temp_high}&updateVals%5BHeatSetpt%5D={temp_low}&updateVals%5BheatCoolEnabled%5D=3"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setTempResp:
            await asyncio.sleep(0.001)
            setTemp = await setTempResp.text()

            try:
                setTemp = loads(setTemp)
            except Exception as e:
                pass

            if (
                setTemp
                and "Message" in setTemp
                and setTemp["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_target_temperatures(temp_low, temp_high)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set temp to {temp_low} and {temp_high}")
                # return True

            # return False

        return await self.async_pending(
            serial, "CoolSetpt", self._devices[serial]._data["CoolSetpt"]
        )

    async def async_set_vent_manual(self, serial, time=15):
        """Set the manually triggered vent time.

        Setting values takes a while before updates are seen ...

        Serial of the device
        time in minutes, 15,30,45,60,75,90,105,120
        """

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&updateVals%5BTriggerVentTime%5D={time}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setVentResp:
            await asyncio.sleep(0.001)
            setVent = await setVentResp.text()

            try:
                setVent = loads(setVent)
            except Exception as e:
                pass

            if (
                setVent
                and "Message" in setVent
                and setVent["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_vent_manual(time)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set vent to {time}")
            #     return True

            # return False

        return await self.async_pending(
            serial, "TriggerVentTime", self._devices[serial]._data["TriggerVentTime"]
        )

    async def async_set_co2_max(self, serial, co2_max):
        """Set the CO2 vent threshold."""

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&&updateVals%5Bco2Setpt%5D={co2_max}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setCO2Resp:
            await asyncio.sleep(0.001)
            setCO2 = await setCO2Resp.text()

            try:
                setCO2 = loads(setCO2)
            except Exception as e:
                pass

            if (
                setCO2
                and "Message" in setCO2
                and setCO2["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_co2_max(co2_max)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set co2_max to {co2_max}")
            #     return True

            # return False

        return await self.async_pending(
            serial, "co2Setpt", self._devices[serial]._data["co2Setpt"]
        )

    async def async_set_co2_control(self, serial, onOff):
        """Set the CO2 vent threshold."""

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&&updateVals%5BCO2Control%5D={onOff}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setCO2Resp:
            await asyncio.sleep(0.001)
            setCO2 = await setCO2Resp.text()

            try:
                setCO2 = loads(setCO2)
            except Exception as e:
                pass

            if (
                setCO2
                and "Message" in setCO2
                and setCO2["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_co2_control(onOff)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set co2 onOff to {onOff}")
            #     return True

            # return False

        return await self.async_pending(
            serial, "CO2Control", self._devices[serial]._data["CO2Control"]
        )

    async def async_set_voc_max(self, serial, voc_max):
        """Set the VOC vent threshold."""

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&&updateVals%5BvocSetpt%5D={voc_max}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setVOCResp:
            await asyncio.sleep(0.001)
            setVOC = await setVOCResp.text()

            try:
                setVOC = loads(setVOC)
            except Exception as e:
                pass

            if (
                setVOC
                and "Message" in setVOC
                and setVOC["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_voc_max(voc_max)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set voc_max to {voc_max}")
            #     return True

            # return False

        return await self.async_pending(
            serial, "vocSetpt", self._devices[serial]._data["vocSetpt"]
        )

    async def async_set_voc_control(self, serial, onOff):
        """Set the VOC vent threshold."""

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&&updateVals%5BVOCControl%5D={onOff}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as setVOCResp:
            await asyncio.sleep(0.001)
            setVOC = await setVOCResp.text()

            try:
                setVOC = loads(setVOC)
            except Exception as e:
                pass

            if (
                setVOC
                and "Message" in setVOC
                and setVOC["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_voc_control(onOff)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set voc onOff to {onOff}")
            #     return True

            # return False

        return await self.async_pending(
            serial, "VOCControl", self._devices[serial]._data["VOCControl"]
        )

    async def async_set_schedule_hold(self, serial, scheduled_mode):
        """Set the scheduled mode hold.

        Turn off scheduling (== 0)
        and
        set force mode.
        """

        # fail to Home
        if scheduled_mode == "Away":
            numeric = 1
        elif scheduled_mode == "Sleep":
            numeric = 2
        else:
            numeric = 0

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = f"dataType=w&updateVals%5BschedulingEnabled%5D=0&updateVals%5BschedulingForceMode%5D={numeric}"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as forceModeResp:
            await asyncio.sleep(0.001)
            forceMode = await forceModeResp.text()

            try:
                forceMode = loads(forceMode)
            except Exception as e:
                pass

            if (
                forceMode
                and "Message" in forceMode
                and forceMode["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_set_schedule_hold(scheduled_mode)
                else:
                    raise "AuthError"
            else:
                LOGGER.debug(f"Set scheduled_mode to {scheduled_mode}")
            #     return True

            # return False

        return await self.async_pending(
            serial,
            "schedulingForceMode",
            self._devices[serial]._data["schedulingForceMode"],
        )

    async def async_clear_schedule_hold(self, serial):
        """Clears the scheduled mode hold."""

        session = await self.ensure_session()
        # %5B == [
        # %5D == ]
        data = "dataType=w&updateVals%5BschedulingEnabled%5D=1&updateVals%5BschedulingForceMode%5D=255"
        async with session.post(
            f"{self._url:s}/grabCERVData.php",
            data=data,
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        ) as clearModeResp:
            await asyncio.sleep(0.001)
            clearMode = await clearModeResp.text()

            try:
                clearMode = loads(clearMode)
            except Exception as e:
                pass

            if (
                clearMode
                and "Message" in clearMode
                and clearMode["Message"] == "You are not currently logged in"
            ):
                # Need to sign in again
                if await self.async_sign_in():
                    # and try again
                    await self.async_clear_schedule_hold()
                else:
                    raise "AuthError"
            else:
                LOGGER.debug("Set scheduled_mode to clear")
            #     return True

            # return False

        return await self.async_pending(
            serial,
            "schedulingEnabled",
            self._devices[serial]._data["schedulingEnabled"],
        )

    async def async_logout(self):
        """Destroy session."""

        session = await self.ensure_session()
        await session.get(
            f"{self._url:s}/CERVLogout.php",
            headers=self._headers,
            ssl=self._ssl,
            proxy=self._proxies,
        )
        return True

    async def async_teardown(self):
        """Cleanup aiohttp."""
        await self.async_logout()
        await self._websession.close()
        return True
