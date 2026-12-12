"""STALE - DO NOT REGENERATE.
The .kicad_sch beside this file has been hand-edited in KiCad (sheet grouping,
added parts, refdes changes). Running draft_sch.py over it would overwrite that
work. Per the convention below, the .kicad_sch is now the source.
Kept only as a readable net table. Delete it when it stops being useful.

Net table for the v2.0 motherboard (#269), drawn by kicad-skills/scripts/draft_sch.py.

Source: the v1.10 one-sheet schematic (git 80ea4b3, motherboard/motherboard.kicad_sch),
minus the blocks that move to daughters (mother-daughter-plan.md §3), plus the corrections
in Technical Specs.md § Next spin and the daughter contract (daughter-interface.md).
References carry over from v1.10; new parts start at 50.

Once the owner edits a sheet by hand, that .kicad_sch is the source and this file is deleted.
"""

PAPER = "A3"
TITLE = {"title": "Sisu Marine Board v2.0 motherboard", "date": "2026-12-10", "rev": "2.0",
         "company": "Sisu", "comment 1": "Draft from draft_nets.py (#269)", "comment 2": "Daughter pinout: daughter-interface.md"}

C0402, C0805, R0402, R0805 = ("Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0805_2012Metric",
                              "Resistor_SMD:R_0402_1005Metric", "Resistor_SMD:R_0805_2012Metric")
ESD = ("Device:D_Zener", "ESD5Z3.3T1G", "Diode_SMD:D_SOD-523")  # pad 1 = cathode (onsemi ESD5Z style 1)
TP = ("Connector:TestPoint", "Diode_SMD:D_SOD-523")
TPFP = "TestPoint:TestPoint_Pad_D1.5mm"
PPTC = "Fuse:Fuse_1206_3216Metric"
XF = "LCSC:FUSE-TH_XF-506P"


def R(ref, val, a, b, fp=R0402):
    return (ref, "Device:R", val, fp, None, {"1": a, "2": b})


def C(ref, val, a, b, fp=C0402):
    return (ref, "Device:C", val, fp, None, {"1": a, "2": b})


def L(ref, val, a, b, fp="Inductor_SMD:L_0805_2012Metric"):
    return (ref, "Device:L", val, fp, None, {"1": a, "2": b})


def tp(ref, net):
    return (ref, "Connector:TestPoint", net, TPFP, None, {"1": net})


def esd(ref, net):
    return (ref, ESD[0], ESD[1], ESD[2], None, {"1": net, "2": "GND"})


def flag(n, net):
    return (f"#FLG{n:02d}", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": net})


POWER = [
    ("CN1", "Connector_Generic:Conn_01x02", "DB125-3.5-2P", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "GND", "2": "+12V BAT"}),  # same size as the other two-screw terminators (U4/U7/U9/U13 style)
    ("D50", "Device:D_TVS", "SM8S18CAHE3", "", None, {"1": "+12V BAT", "2": "GND"}, {"MPN": "SM8S18CAHE3", "Manufacturer": "MCC"}),
    C("C42", "0.1uF 50V", "+12V BAT", "GND"),
    ("D14", "Device:D_Schottky", "SS56", "Diode_SMD:D_SMA", None, {"1": "VIN_RP", "2": "+12V BAT"}),  # 5 A class
    ("F1", "Device:Fuse", "5A", XF, None, {"1": "VIN_RP", "2": "VIN_FUSED"}),  # 5 A class (current design)
    ("D6", "Device:D_Zener", "SMBJ18A", "Diode_SMD:D_SMB", None, {"1": "VIN_FUSED", "2": "GND"}),
    C("C19", "0.1uF 50V", "VIN_FUSED", "GND"),
    L("L2", "22uH", "VIN_FUSED", "VIN_FILT", "IND-SMD_L10.2-W10.0"),  # smaller 10.2x10.0 mm shielded 22 µH (LCSC:C883073 for 6A version); current for the 5 A class
    C("C15", "47uF 35V", "VIN_FILT", "C15_ESR", "Capacitor_SMD:C_1206_3216Metric"),
    R("R11", "200m", "GND", "C15_ESR", "Resistor_SMD:R_0201_0603Metric"),
    L("L3", "BLM21PG121SN1D", "VIN_FILT", "VIN_BUCK"),
    C("C16", "4.7uF 50V", "GND", "VIN_BUCK", "Capacitor_SMD:C_1206_3216Metric"),
    L("L4", "BLM21PG121SN1D", "VIN_BUCK", "+12V"),
    C("C13", "10uF 50V", "+12V", "GND", C0805),
    C("C14", "0.1uF 50V", "+12V", "GND"),
    ("U3", "Regulator_Switching:TPS5430DDA", "TPS5430DDA", "Package_SO:TI_SO-PowerPAD-8_ThermalVias", None,
     {"1": "U3_BOOT", "2": None, "3": None, "4": "VSENSE", "5": "BUCK_ENA", "6": "GND", "7": "VIN_BUCK", "8": "SW_5V", "9": "GND"}),
    R("R56", "61.9k 1%", "VIN_FUSED", "BUCK_ENA"),
    R("R57", "10k 1%", "BUCK_ENA", "GND"),
    C("C18", "10nF", "SW_5V", "U3_BOOT"),
    ("D7", "Device:D_Schottky", "LMBR340FT1G", "Diode_SMD:D_SOD-123F", None, {"1": "SW_5V", "2": "GND"}),
    L("L5", "CDRH104RNP-150NC", "SW_5V", "5V_BUCK", "LCSC:IND-SMD_L10.2-W10.0"),
    R("R10", "10k", "VSENSE", "5V_BUCK"),
    R("R12", "3k24", "GND", "VSENSE"),
    ("C20", "Device:C_Polarized", "220uF 10V", "LCSC:CAP-SMD_BD6.3-L6.6-W6.6-FD", None, {"1": "5V_BUCK", "2": "GND"}),
    L("L6", "BLM21PG121SN1D", "5V_BUCK", "5V_FILT"),
    ("F2", "Device:Fuse", "1A", XF, None, {"1": "5V_FILT", "2": "5V_FUSED"}),
    ("D4", "Device:D_Schottky", "SS14", "Diode_SMD:D_SMA", None, {"1": "+5V_VCC", "2": "5V_FUSED"}),
    tp("TP2", "+12V"), tp("TP3", "+5V_VCC"), tp("TP6", "VSENSE"), tp("TP7", "BUCK_ENA"),
    ("H1", "Mechanical:MountingHole", "MountingHole", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("H2", "Mechanical:MountingHole", "MountingHole", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("H3", "Mechanical:MountingHole", "MountingHole", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("H4", "Mechanical:MountingHole", "MountingHole", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    flag(1, "GND"), flag(2, "VIN_BUCK"), flag(3, "+12V BAT"),
]

RAIL_3V3 = [
    ("U1", "Sisu:SY8089A1AAC", "SY8089A1AAC", "Package_TO_SOT_SMD:TSOT-23-5", None,
     {"1": "U1_EN", "2": "GND", "3": "SW_3V3", "4": "+5V_VCC", "5": "U1_FB"}),
    R("R3", "10k", "+5V_VCC", "U1_EN"),
    R("R4", "100k", "U1_FB", "+3.3V", R0805),
    R("R8", "22.1k 1%", "GND", "U1_FB", R0805),
    C("C6", "22pF", "U1_FB", "+3.3V"),
    L("L1", "1uH 3.3A", "SW_3V3", "+3.3V", "Inductor_SMD:L_1008_2520Metric"),
    C("C8", "22uF 16V X7R", "GND", "+5V_VCC", C0805),
    C("C5", "0.1uF", "+5V_VCC", "GND"),
    C("C4", "22uF 16V X7R", "GND", "+3.3V", C0805),
    C("C2", "0.1uF", "GND", "+3.3V"),
    C("C3", "0.1uF", "+3.3V", "GND"),
    ("F5", "Device:Polyfuse", "0.35A hold", PPTC, None, {"1": "+3.3V", "2": "+3V3_OUT"}),
    ("F6", "Device:Polyfuse", "0.35A hold", PPTC, None, {"1": "+3.3V", "2": "+3V3_DTR"}),
    ("F7", "Device:Polyfuse", "0.5A hold", PPTC, None, {"1": "+5V_VCC", "2": "+5V_DTR"}),
    tp("TP4", "+3.3V"),
    flag(4, "+5V_VCC"), flag(5, "+3.3V"),
]

ESP32 = [
    ("U8", "RF_Module:ESP32-S3-WROOM-2", "ESP32-S3-WROOM-2-N32R16V", "RF_Module:ESP32-S3-WROOM-2", None, {
        "1": "GND", "2": "ESP_3V3", "3": "RESET", "4": "GPIO4", "5": "CAN_TX", "6": "CAN_RX", "7": "GPIO7",
        "8": "TMP1_GPIO", "9": None, "10": None, "11": "GPIO18", "12": "GPIO8", "13": "USB_D-", "14": "USB_D+",
        "15": None, "16": None, "17": "GPIO9", "18": "GPIO10", "19": "GPIO11", "20": "GPIO12", "21": "GPIO13",
        "22": "GPIO14", "23": "WD_HEARTBEAT", "24": None, "25": None, "26": None, "27": "BOOT", "28": None,
        "29": None, "30": None, "31": "GPIO38", "32": None, "33": "SDA_MCU", "34": "SCL_MCU", "35": None,
        "36": "U0RXD", "37": "U0TXD", "38": "BUZZ", "39": "LED", "40": "GND", "41": "GND"}),
    L("L7", "BLM21PG331SN1D", "ESP_3V3", "+3.3V"),
    C("C24", "0.1uF", "GND", "ESP_3V3"),
    C("C25", "10uF", "ESP_3V3", "GND", C0805),
    R("R27", "10k", "+3.3V", "RESET"),
    C("C34", "0.1uF", "GND", "RESET"),
    ("Reset1", "Switch:SW_Push", "Reset", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", None, {"1": "GND", "2": "RESET"}),
    R("R28", "10k", "+3.3V", "BOOT"),
    C("C35", "0.1uF", "GND", "BOOT"),
    ("Flash1", "Switch:SW_Push", "Flash", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", None, {"1": "GND", "2": "BOOT"}),
    ("J1", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "LCSC:USB_C_Receptacle_HCTL_HC-TYPE-C-16P-01A", None, {
        "A1": "GND", "A4": "VBUS", "A5": "USB_CC1", "A6": "USB_DP_C", "A7": "USB_DM_C", "A8": None, "A9": "VBUS",
        "A12": "GND", "B1": "GND", "B4": "VBUS", "B5": "USB_CC2", "B6": "USB_DP_C", "B7": "USB_DM_C", "B8": None,
        "B9": "VBUS", "B12": "GND", "S1": "GND"}),
    R("R1", "5.1k", "GND", "USB_CC1"),
    R("R2", "5.1k", "GND", "USB_CC2"),
    R("R5", "33R", "USB_DM_C", "USB_D-"),
    R("R6", "33R", "USB_DP_C", "USB_D+"),
    ("D2", "Device:D_TVS", "H5VL10B", "Diode_SMD:D_SOD-882", None, {"1": "USB_DM_C", "2": "GND"}),
    ("D3", "Device:D_TVS", "H5VL10B", "Diode_SMD:D_SOD-882", None, {"1": "USB_DP_C", "2": "GND"}),
    C("C1", "10uF", "VBUS", "GND", C0805),
    C("C7", "0.1uF", "VBUS", "GND"),
    ("D1", "Device:D_Schottky", "SS14", "Diode_SMD:D_SMA", None, {"1": "+5V_VCC", "2": "VBUS"}),
    ("D5", "LED:WS2812B-2020", "WS2812B-2020", "LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm", None,
     {"1": None, "2": "GND", "3": "LED_DIN", "4": "LED_VDD"}),
    R("R34", "100R", "LED_DIN", "LED"),
    ("D21", "Device:D", "1N4148W", "Diode_SMD:D_SOD-123", None, {"1": "LED_VDD", "2": "+5V_VCC"}),
    C("C40", "0.1uF", "GND", "LED_VDD"),
    ("D16", "Device:LED", "KT-0603R", "LED_SMD:LED_0603_1608Metric", None, {"1": "PWR_LED_K", "2": "+3.3V"}),
    R("R33", "470R", "PWR_LED_K", "GND"),
    ("BUZZER1", "Sisu:KLJ-4020", "KLJ-4020", "LCSC:BUZ-SMD_L4.0-W4.0-P3.50-L", None, {"1": "+3.3V", "2": "BUZZ_K"}),
    ("D17", "Device:D_Schottky", "SS14", "Diode_SMD:D_SMA", None, {"1": "+3.3V", "2": "BUZZ_K"}),
    ("Q3", "Sisu:MMBT5551", "MMBT5551", "Package_TO_SOT_SMD:SOT-23", None, {"1": "Q3_B", "2": "GND", "3": "BUZZ_K"}),
    R("R44", "1k", "Q3_B", "BUZZ"),
    R("R43", "10k", "Q3_B", "GND"),
    tp("TP8", "U0TXD"), tp("TP9", "U0RXD"), tp("TP1", "GND"),
    flag(6, "ESP_3V3"), flag(7, "LED_VDD"),
]

CAN = [
    ("U11", "Sisu:SN65HVD230", "SN65HVD230DR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", None,
     {"1": "CAN_TX", "2": "GND", "3": "+3.3V", "4": "CAN_RX", "5": "CAN_VREF", "6": "CANL_X", "7": "CANH_X", "8": "GND"}),
    C("C28", "0.1uF", "GND", "+3.3V"),
    C("C30", "4.7uF", "GND", "+3.3V", C0805),
    C("C27", "0.1uF", "GND", "CAN_VREF"),
    C("C26", "47nF", "CANH_X", "GND"),
    C("C29", "47nF", "CANL_X", "GND"),
    ("L8", "Sisu:DLW21SN900SQ2L", "DLW21SN900SQ2L", "LCSC:FILTER-SMD_4P-L2.0-W1.2-BL_DLW21H", None,
     {"1": "CANH", "2": "CANH_X", "3": "CANL_X", "4": "CANL"}),
    ("D10", "Sisu:PESD1CAN", "PESD1CAN", "Package_TO_SOT_SMD:SOT-23", None, {"1": "CANL", "2": "CANH", "3": "GND"}),
    ("JP1", "Connector_Generic:Conn_01x02", "CAN Bus Term", "Connector_PinHeader_1.27mm:PinHeader_1x02_P1.27mm_Vertical", None,
     {"1": "CANL_X", "2": "CAN_TERM"}),
    R("R21", "120R", "CAN_TERM", "CANH_X", R0805),
    ("U7", "Connector_Generic:Conn_01x03", "DB125-3.5-3P", "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5", None, {"1": "CANH", "2": "CANL", "3": "GND"}),
]

BATTERY = [
    ("U2", "Sensor_Energy:INA226", "INA226", "LCSC:VSSOP-10_3x3mm_P0.5mm", None, {
        "1": "GND", "2": "GND", "3": None, "4": "SDA_MCU", "5": "SCL_MCU", "6": "+3.3V", "7": "GND",
        "8": "INA_VBUS", "9": "INA_VINM", "10": "INA_VBUS"}),
    C("C12", "0.1uF", "INA_VBUS", "GND"),
    C("C11", "0.1uF 50V", "GND", "INA_VINM"),
    C("C9", "0.1uF", "INA_VINM", "INA_VBUS"),
    R("R7", "10R", "SH+", "INA_VBUS", R0805),
    R("R9", "10R", "INA_VINM", "SH-", R0805),
    ("U4", "Connector_Generic:Conn_01x02", "DB125-3.5-2P", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "SH-", "2": "SH+"}),
    ("JP2", "Jumper:SolderJumper_2_Open", "VSENSE_CN1", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", None,
     {"1": "+12V BAT", "2": "SH+"}),
    ("JP3", "Jumper:SolderJumper_2_Open", "SHUNT_SHORT", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", None,
     {"1": "SH+", "2": "SH-"}),
]

IO = [
    R("R24", "120R", "SDA", "SDA_MCU", R0805),
    R("R19", "120R", "SCL", "SCL_MCU", R0805),
    R("R25", "10k", "SDA", "+3.3V"),
    R("R20", "10k", "SCL", "+3.3V"),
    esd("D13", "SDA"), esd("D11", "SCL"),
    ("CN3", "Sisu:SM04B-SRSS-TB", "Qwiic SM04B-SRSS-TB", "LCSC:CONN-SMD_4P-P1.00_SM04B-SRSS-TB-LF-SN", None,
     {"1": "GND", "2": "+3V3_OUT", "3": "SDA", "4": "SCL", "5": "GND", "6": "GND"}),
    R("R14", "120R", "TMP1", "TMP1_GPIO", R0805),
    R("R15", "10k", "TMP1", "+3.3V"),
    esd("D9", "TMP1"),
    ("U13", "Connector_Generic:Conn_01x03", "1-Wire", "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5", None, {"1": "+3V3_OUT", "2": "TMP1", "3": "GND"}),
    ("U9", "Connector_Generic:Conn_01x03", "Aux power", "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5", None, {"1": "+3V3_OUT", "2": "+5V_VCC", "3": "GND"}),
]

DLINES = [("GPIO38", 9), ("GPIO4", 10), ("GPIO8", 11), ("GPIO7", 12), ("GPIO9", 13), ("GPIO10", 14),
          ("GPIO11", 15), ("GPIO12", 16), ("GPIO13", 17), ("GPIO14", 18), ("GPIO18", 19), ("DAUGHTER_EN", 8)]
J2 = {"1": "+3V3_DTR", "2": "+5V_DTR", "3": "GND", "4": "GND", "5": "SDA", "6": "SCL", "7": "GND", "20": "GND"}
J2.update({str(pin): f"J_{net}" for net, pin in DLINES})
DAUGHTER = [
    ("J2", "Connector_Generic:Conn_02x10_Odd_Even", "Daughter 2x10 female", "LCSC:Socket_2x10_P2.54mm_Vertical_HeaderGrid", None, J2),
    ("U50", "Sisu:TPS3813K33-Q1", "TPS3813K33-Q1", "Package_TO_SOT_SMD:SOT-23-6", None,
     {"1": "WD_HEARTBEAT", "2": "GND", "3": "+3.3V", "4": "+3.3V", "5": "GND", "6": "WD_OK"}),
    C("C50", "0.1uF", "+3.3V", "GND"),
    R("R50", "100k", "WD_HEARTBEAT", "GND"),
    R("R51", "100k", "WD_OK", "+3.3V"),
    ("U51", "74xGxx:74LVC1G175", "74LVC1G175", "Package_TO_SOT_SMD:SOT-363_SC-70-6", None,
     {"1": "WD_HEARTBEAT", "2": "GND", "3": "+3.3V", "4": "DAUGHTER_EN", "5": "+3.3V", "6": "WD_OK"}),
    C("C51", "0.1uF", "+3.3V", "GND"),
] + [R(f"R{60 + i}", "220R", net, f"J_{net}") for i, (net, _) in enumerate(DLINES)] \
  + [esd(f"D{60 + i}", f"J_{net}") for i, (net, _) in enumerate(DLINES)] + [
    C("C52", "1uF", "+3V3_DTR", "GND"),
    C("C53", "1uF", "+5V_DTR", "GND"),
]

SHEETS = [
    {"name": "power", "title": "Power in, 12 V filter, 5 V buck", "parts": POWER, "notes": []},
    {"name": "rail_3v3", "title": "3.3 V rail and outlet fuses", "parts": RAIL_3V3, "notes": []},
    {"name": "esp32", "title": "ESP32-S3, USB, buttons, LED, buzzer, UART pads", "parts": ESP32, "notes": []},
    {"name": "can", "title": "CAN / NMEA 2000", "parts": CAN, "notes": []},
    {"name": "battery_monitor", "title": "Battery monitor INA226", "parts": BATTERY, "notes": []},
    {"name": "io", "title": "I2C, Qwiic, 1-Wire, aux power", "parts": IO, "notes": []},
    {"name": "daughter", "title": "Daughter connector and watchdog", "parts": DAUGHTER, "notes": []},
]

ROOT_NOTES = [
    ((25.4, 160), "v2.0 motherboard draft (#269). Daughter pinout: daughter-interface.md.\n"
                  "Moved to daughters: field driver, RPM, ENBL, relay, 4-20 mA loops, CN2, U5, U6, U12, CN4.\n"
                  "Next spin fitted here: #239 inlet TVS D50 + Q3 MMBT5551, #240 R56/R57/TP7,\n"
                  "#243 C4/C8 0805, R8 22.1k, C6 22pF, #246 F5-F7, #247 TP8/TP9; decisions D4 watchdog U50 (2.5 s), D6 jumpers JP2 + JP3.\n"
                  "Deferred: #242 USB inrush/VBUS clamp, #243 L1 DCR, #244 CAN isolation (owner decision),\n"
                  "D50 footprint (DO-218AB, none in the library yet)."),
]
