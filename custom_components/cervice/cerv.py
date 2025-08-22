"""Device class."""


class CERV:
    """Device class."""

    def __init__(self, device_metadata: dict) -> None:
        """Docstring."""
        self._serial = device_metadata["CERVSerial"]
        self._name = device_metadata["CERVName"]
        self._gateway = device_metadata["GatewaySerial"]
        self._code_version = device_metadata["CERVCodeVersion"]
        self._touch_version = device_metadata["TouchscreenVer"]
        self._data = {}

    async def set_data(self, respJson) -> dict:
        """Main dict of status data."""
        # tfi/tfo   == temperature in/out
        # RHfi/RHfo == relative humidity in/out
        # Unknown what tti/tto are
        # 'Modes'   == 0 = recirc-cool, 1 = vent-cool, 2 = free-cool, 3 = recirc-heat, 4 = vent-heat, 5 = free-heat, 6 = vent setpoint, 7 = off, 8 = Assess, 11 = Recirculation
        # HEATCOOL  == 0 = cool, 1 = heat
        # everything else is pretty explanatory, some datapoints are omitted
        datapoints = [
            "TouchscreenVer",
            "Tfi",
            "Tfo",
            "Tti",
            "Tto",
            "RHfi",
            "RHfo",
            "CO2",
            "VOC",
            "VOCOut",
            "PM_in",
            "PC_in",
            "PM_out",
            "PC_out",
            "Mode",
            "autoMode",
            "ForceMode",
            "ForceModeTime",
            "OperationMode",
            "freeCoolEconEnabled",
            "CoolSetpt",
            "coolSetpoint_Enabled",
            "HeatSetpt",
            "heatSetpoint_Enabled",
            "VentSetpt",
            "RecircPercentage",
            "MinVent",
            "TriggerVentTime",
            "OffTime",
            "TimeToDefrost",
            "BlowerStatus",
            "DefrostTime",
            "DefrostDutyCycle",
            "compPower",
            "compFreq",
            "fan1Duty",
            "fan2Duty",
            "fanspeed_normalDuty",
            "fanspeed_boostDuty",
            "fanspeed_recircModeDuty",
            "fanspeed_ventDuty",
            "fanBalance",
            "co2Setpt",
            "vocSetpt",
            "CycleTime",
            "CycleTimeMin",
            "ActiveSchMode",
            "scheduledVentMinimumTime",
            "scheduledVentCycleLength",
            "schedulingEnabled",
            "schedulingForceMode",
            "freeCoolEconOffset",
            "freeCoolEconAbsolute",
            "freeCoolEconEnabled",
            "VOC_Out_Enabled",
            "PMPC_Out_Enabled",
            "CO2Control",
            "VOCControl",
            "statusVent_CO2",
            "statusVent_VOC",
            "statusVent_HighOutdoorVOC",
            "statusVent_Beneficial",
            "statusVent_scheduledVentActive",
            "statusVent_PMIn",
            "statusVent_PCIn",
            "statusVent_HighOutPMPC",
            "DCVEnabled",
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
            "status_forceOn",
            "status_forceOff",
            "status_filterReturnStat",
            "status_filterFreshStat",
            "status_UVStat",
            "VentSwStatus",
            "VentSwLength",
            "ExtVentBtn",
            "extRelayBoard",
            "AuxDevType",
            "AuxSetpt",
            "AuxStatus",
            "Alert0",
            "Alert1",
            "Alert2",
            "Alert3",
            "TimeSinceLastPoint",
            "UV_ReplacementStyle",
            "filterFresh_ReplacementStyle",
            "filterReturn_ReplacementStyle",
            "Zones",
        ]

        for dp in datapoints:
            if respJson[dp]:
                # _devices is an array of device objects now, so update each devices data property
                self._data[dp] = respJson[dp]
            else:
                self._data[dp] = False

        # also add zone properties to make zone sensors more easily
        if respJson["Zones"]:
            # print("Got Zones")
            for zone in respJson["Zones"]:
                if zone["Name"] != 0:
                    zoneIndex = zone["ZoneIndex"]
                    zName = zone["Name"]
                    zFunction = zone["Function"]
                    zStatus = zone["Status"]

                    self._data[f"Zone{zoneIndex}_Name"] = zName
                    # print(
                    #     f"Adding Zone{zoneIndex} data: "
                    #     + str(self._data[f"Zone{zoneIndex} Name"])
                    # )
                    self._data[f"Zone{zoneIndex}_Function"] = zFunction
                    self._data[f"Zone{zoneIndex}_Status"] = zStatus

        # also add wireless / accessories ...
        # Type 2 == Active Circuit Transmitter
        # Function 3 == Vent While Active
        # if respJson["AAE"]:
        #     aae_properties = [
        #         "Name",
        #         "Type",
        #         "Function",
        #         "Zone",
        #         "ValTime",
        #         "ValT",
        #         "ValCO2",
        #         "Timer",
        #         "Status",
        #         "EnSignal",
        #         "Enabled",
        #     ]
        #     for aae in respJson["AAE"]:
        #         # print("Got AAE")
        #         # if it comes through 'c', it's important ... enrich later with cAoutAinEN
        #         if int(aae["Type"]) > 0 and int(aae["Function"]) > 0:
        #             aaeAin = aae["AoutAinEn"]
        #             aaeDevIndex = aae["DevIndex"]

        #             for prop in aae_properties:
        #                 index = f"AAE{aaeAin}-{aaeDevIndex}_{prop}"
        #                 # print(
        #                 #     f"Adding AAE{aaeAin}-{aaeDevIndex} data: "
        #                 #     + str(self._data[f"AAE{aaeAin}-{aaeDevIndex} Name"])
        #                 # )
        #                 self._data[index] = aae[prop]

        #                 # These are not the 'only' data points for these devices, but the only ones that can be obtained through 'c'
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_Type"] = aae["Type"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_Function"] = aae["Function"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_Zone"] = aae["Zone"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_ValTime"] = aae["ValTime"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_ValT"] = aae["ValT"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_ValCO2"] = aae["ValCO2"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_Timer"] = aae["Timer"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_Status"] = aae["Status"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_EnSignal"] = aae["EnSignal"]
        #                 # self._data[f"AAE{aaeAin}-{aaeDevIndex}_Enabled"] = aae["Enabled"]

        # print(f"home data: {self._data}")

    async def set_aae(self, respJson) -> dict:
        """Work on the list of aae device dicts."""

        # Function 0 == Remote Screen? has Type 6
        # Function 4 == DEHUM
        # Function 7 == ZONE DAMPER
        # Type 2 == ACT, Function 3 == VENT

        # let set_data handle the majority of properties
        aae_properties = [
            "Name",
            "Type",
            "Function",
            "Zone",
            "Description",
            "Enabled",
            "FanSpeed",
            "FanIntlock",
            "Hsetpt",
            "Csetpt",
            "VentSetpt",
            "DehumSetpt",
            "HumSetpt",
            "SensorSrc",
            "ValT",
            "ValRH",
            "ValVOC",
            "ValCO2",
            "ValTime",
            "Timer",
            "Status",
            "EnSignal",
            "Address",
        ]
        for aae in respJson:
            if int(aae["Type"]) > 0 or int(aae["Function"]) > 0:
                aaeAin = aae["AoutAinEn"]
                aaeDevIndex = aae["DevIndex"]

                for prop in aae_properties:
                    index = f"AAE{aaeAin}-{aaeDevIndex}_{prop}"
                    try:
                        self._data[index] = aae[prop]
                    except Exception as e:
                        print(e)

                if int(aae["DehumSetpt"]) > 0 and aae["Function"] == "4":
                    if aae["FanIntlock"] == "2":
                        fanInt = "runs with fan interlock"
                    else:
                        fanInt = "does not require fan interlock"
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Name"] = "DEHUM"
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Description"] = (
                        f"Dehumidifier, {fanInt}"
                    )
                elif int(aae["HumSetpt"]) > 0:
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Name"] = "HUM"
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Description"] = "Humidifier"
                elif aae["Function"] == "7":
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Name"] = "ZONE DAMPER"
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Description"] = (
                        f"Zone Damper for Zone {aae['Zone']}"
                    )
                elif aae["Type"] == "6" and aae["Address"] != "0":
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Description"] = (
                        "Remote Screen"
                    )
                elif aae["Type"] == "2":
                    action = ""
                    fanSpeed = ""

                    if aae["Function"] == "3":
                        action = "Vent"

                    if int(aae["FanSpeed"]) > 0:
                        fanSpeed = f"custom fan speed {aae['FanSpeed']}"
                    else:
                        fanSpeed = (
                            f"unit defined fan speed {self._data['fanspeed_boostDuty']}"
                        )
                    self._data[f"AAE{aaeAin}-{aaeDevIndex}_Description"] = (
                        f"ACT for Zone {aae['Zone']} performs {action} at {fanSpeed}"
                    )

        # print(f"acc data: {self._data}")

    @property
    def _zones(self) -> dict:
        """Zone dictionary broken out from self._data."""

        # datapoints = ["CERVSerial","ZoneIndex","Name","Description","Time","Function","Status","RowCRC"]
        return self._data["Zones"]

    @property
    def CO2(self) -> int:
        """CO2 value."""
        return self._data["CO2"]
