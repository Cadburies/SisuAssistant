"""STALE - DO NOT REGENERATE.
The .kicad_sch beside this file has been hand-edited in KiCad (sheet grouping,
added parts, refdes changes). Running draft_sch.py over it would overwrite that
work. Per the convention below, the .kicad_sch is now the source.
Kept only as a readable net table. Delete it when it stops being useful.

Net table for the watermaker daughter board (#270).

Read by MarineBoard/v2.0/kicad-skills/scripts/draft_sch.py. Each part:
    (ref, "Lib:Symbol", value, footprint, (x, y) in mm on the sheet, {pin: net or None})

Sources, in order:
  MarineBoard/v2.0/Documentation/Spectra-Replacement-Plan.md  §3.2-3.5, §4.1
  MarineBoard/v2.0/daughter-interface.md                      §2 pins, §4 power

Scope note. This draws the board the plan describes as far as the information at
hand allows: input protection, the 5 V sensor rail, the I2C expander and ADC,
the boost-pump and valve high-side switches, the three dry-contact speed relays,
the pulse and opto inputs, the hardware watchdog, and the I2C ribbon. The EZO-EC
carrier is a module on Qwiic, so it appears as a connector, not as parts. Every
value that depends on a measurement rather than a datasheet is called out in
#270 rather than guessed here.
"""

PAPER = "A3"
TITLE = {
    "title": "Sisu watermaker daughter board",
    "date": "2026-12-12",
    "rev": "0.1 draft",
    "company": "Sisu",
    "comment 1": "Spectra replacement, per Spectra-Replacement-Plan.md 3.2-3.5",
    "comment 2": "Generated from draft_nets.py. Draft: see #270 before production.",
}

# --- footprints --------------------------------------------------------------
R0402 = "Resistor_SMD:R_0402_1005Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
R2512 = "Resistor_SMD:R_2512_6332Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
SMA = "Diode_SMD:D_SMA"
SMB = "Diode_SMD:D_SMB"
SMC = "Diode_SMD:D_SMC"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
SOT23_5 = "Package_TO_SOT_SMD:SOT-23-5"
SOT23_6 = "Package_TO_SOT_SMD:SOT-23-6"
SOP4 = "Package_SO:SOP-4_3.8x4.1mm_P2.54mm"
TSSOP24 = "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm"
TSSOP10 = "Package_SO:TSSOP-10_3x3mm_P0.5mm"
VSON8 = "Package_SON:VSON-8-1EP_3x3mm_P0.65mm_EP1.65x2.4mm"
TSDSO14 = "Package_SO:Infineon_PG-TSDSO-14-22"
TO263_7 = "Package_TO_SOT_SMD:TO-263-7_TabPin4"
TB2 = "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0"
TB3 = "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5"
SH4 = "Connector_Wire:SolderWire-0.5sqmm_1x04_P4.0mm_D1.8mm_OD3.0mm_Relief"
GH10 = "Connector_Generic:Conn_02x10_Odd_Even"
FUSE_SMD = "Resistor_SMD:R_1206_3216Metric"

# --- nets --------------------------------------------------------------------
# 12 V inlet, fused and reverse protected, then the sensors' own 5 V rail.
# I2C bus names follow daughter-interface.md 2 (SDA / SCL), not v1.9's S_GPIO+/-.
PARTS = [
    ("J1", "Connector_Generic:Conn_02x10_Odd_Even", "Ribbon 2x10 mate", "Connector_Generic:Conn_02x10_Odd_Even", None, {"1": "+3V3", "2": "+5V", "3": "GND", "4": "GND", "5": "SDA", "6": "SCL", "7": "GND", "8": "DAUGHTER_EN", "9": None, "10": None, "11": "GPIO8", "12": "GPIO7", "13": "GPIO9", "14": "GPIO10", "15": "GPIO11", "16": None, "17": None, "18": None, "19": "GPIO18", "20": "GND"}),
    ("H1", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("H2", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("H3", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("H4", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", None, {}),
    ("CN1", "Connector:Screw_Terminal_01x02", "12V IN", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "VIN_12", "2": "GND"}),
    ("F1", "Device:Polyfuse", "15A blade", "Resistor_SMD:R_1206_3216Metric", None, {"1": "VIN_12", "2": "VIN_F"}),
    ("Q1", "Transistor_FET:Q_PMOS_GDS", "P-FET reverse", "Package_TO_SOT_SMD:SOT-23", None, {"1": "GND", "2": "VIN_PROT", "3": "VIN_F"}),
    ("D1", "Device:D_TVS", "SMCJ18A", "Diode_SMD:D_SMC", None, {"1": "VIN_PROT", "2": "GND"}),
    ("C1", "Device:C", "10uF 35V", "Capacitor_SMD:C_1206_3216Metric", None, {"1": "VIN_PROT", "2": "GND"}),
    ("U1", "LCSC:TPS5430DDA", "5V buck", "LCSC:ESOP-8_L4.9-W3.9-P1.27-LS6.0-BL-EP-2", None, {"1": "5V_BOOT", "2": None, "3": None, "4": "5V_FB", "5": "5V_ENA", "6": "GND", "7": "VIN_PROT", "8": "5V_SW", "9": "GND"}),
    ("L1", "Device:L", "15uH", "Inductor_SMD:L_Bourns-SRN6045", None, {"1": "5V_SW", "2": "5V_SENS"}),
    ("D2", "Device:D_Schottky", "SS34", "Diode_SMD:D_SMA", None, {"1": "GND", "2": "5V_SW"}),
    ("C2", "Device:C", "22uF 16V", "Capacitor_SMD:C_1206_3216Metric", None, {"1": "5V_SENS", "2": "GND"}),
    ("R1", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "5V_FB", "2": "GND"}),
    ("R25", "Device:R", "100K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "VIN_PROT", "2": "5V_ENA"}),
    ("R2", "Device:R", "31K6", "Resistor_SMD:R_0402_1005Metric", None, {"1": "5V_SENS", "2": "5V_FB"}),
    ("F2", "Device:Polyfuse", "100mA", "Resistor_SMD:R_1206_3216Metric", None, {"1": "5V_SW", "2": "+5V"}),
    ("F3", "Device:Polyfuse", "100mA", "Resistor_SMD:R_1206_3216Metric", None, {"1": "+5V", "2": "5V_P1"}),
    ("F4", "Device:Polyfuse", "100mA", "Resistor_SMD:R_1206_3216Metric", None, {"1": "+5V", "2": "5V_P2"}),
    ("F5", "Device:Polyfuse", "100mA", "Resistor_SMD:R_1206_3216Metric", None, {"1": "+5V", "2": "5V_P3"}),
    ("F6", "Device:Polyfuse", "100mA", "Resistor_SMD:R_1206_3216Metric", None, {"1": "+5V", "2": "5V_P4"}),
    ("F7", "Device:Polyfuse", "100mA", "Resistor_SMD:R_1206_3216Metric", None, {"1": "+5V", "2": "5V_P5"}),
    ("U2", "Interface_Expansion:TCA9535PWR", "TCA9535", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", None, {"1": "EXP_INT", "2": "GND", "3": "GND", "4": "K1_IN", "5": "K2_IN", "6": "K3_IN", "7": "OUT_FLUSH", "8": "OUT_DIVERT", "9": "OUT_CONTACTOR", "10": "OUT_SPARE1", "11": "OUT_SPARE2", "12": "GND", "13": "IN_TANKLOW", "14": "IN_MANSEL", "15": "IN_SPARE", "16": "BP_IN", "17": None, "18": "WDOG_DEN", "19": None, "20": "WDOG_OK", "21": "GND", "22": "SCL", "23": "SDA", "24": "+3V3"}),
    ("U3", "Analog_ADC:ADS1115IDGS", "ADS1115", "Package_SO:TSSOP-10_3x3mm_P0.5mm", None, {"1": "GND", "2": None, "3": "GND", "4": "AIN0_PREFILTER", "5": "AIN1_SPARE", "6": "AIN2_SPARE", "7": "AIN3_BP_IS", "8": "+3V3", "9": "SDA", "10": "SCL"}),
    ("CN2", "Connector:Conn_01x04_Pin", "Qwiic EZO-EC", "Connector_Wire:SolderWire-0.5sqmm_1x04_P4.0mm_D1.8mm_OD3.0mm_Relief", None, {"1": "GND", "2": "+3V3", "3": "SDA", "4": "SCL"}),
    ("U22", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "BP_IN", "2": "WDOG_OUT_EN", "3": "GND", "4": "G6_OUT", "5": "+3V3"}),
    ("U4", "Sisu:BTS50015-1TAD", "BTS50015", "Package_TO_SOT_SMD:TO-263-7_TabPin4", None, {"1": "GND", "2": "G6_OUT", "3": "BP_IS", "4": "VIN_PROT", "5": "BP_OUT", "6": "BP_OUT", "7": "BP_OUT"}),
    ("R3", "Device:R", "1K", "Resistor_SMD:R_0603_1608Metric", None, {"1": "BP_IS", "2": "AIN3_BP_IS"}),
    ("R4", "Device:R", "1K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "AIN3_BP_IS", "2": "GND"}),
    ("CN3", "Connector:Screw_Terminal_01x02", "BOOST PUMP", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "BP_OUT", "2": "GND"}),
    ("D3", "Device:D_TVS", "SMBJ18A", "Diode_SMD:D_SMB", None, {"1": "BP_OUT", "2": "GND"}),
    ("U17", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "OUT_FLUSH", "2": "WDOG_OUT_EN", "3": "GND", "4": "G1_OUT", "5": "+3V3"}),
    ("U18", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "OUT_DIVERT", "2": "WDOG_OUT_EN", "3": "GND", "4": "G2_OUT", "5": "+3V3"}),
    ("U19", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "OUT_CONTACTOR", "2": "WDOG_OUT_EN", "3": "GND", "4": "G3_OUT", "5": "+3V3"}),
    ("U20", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "OUT_SPARE1", "2": "WDOG_OUT_EN", "3": "GND", "4": "G4_OUT", "5": "+3V3"}),
    ("U21", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "OUT_SPARE2", "2": "WDOG_OUT_EN", "3": "GND", "4": "G5_OUT", "5": "+3V3"}),
    ("U5", "Power_Management:BTS7004-1EPP", "BTS7004 flush", "Package_SO:Infineon_PG-TSDSO-14-22", None, {"1": "GND", "2": "G1_OUT", "3": "WDOG_DEN", "4": None, "5": None, "6": None, "7": None, "8": "OUT1", "9": "OUT1", "10": "OUT1", "11": None, "12": "OUT1", "13": "OUT1", "14": "OUT1", "15": "VIN_PROT"}),
    ("U6", "Power_Management:BTS7004-1EPP", "BTS7004 divert", "Package_SO:Infineon_PG-TSDSO-14-22", None, {"1": "GND", "2": "G2_OUT", "3": "WDOG_DEN", "4": None, "5": None, "6": None, "7": None, "8": "OUT2", "9": "OUT2", "10": "OUT2", "11": None, "12": "OUT2", "13": "OUT2", "14": "OUT2", "15": "VIN_PROT"}),
    ("U7", "Power_Management:BTS7004-1EPP", "BTS7004 contactor", "Package_SO:Infineon_PG-TSDSO-14-22", None, {"1": "GND", "2": "G3_OUT", "3": "WDOG_DEN", "4": None, "5": None, "6": None, "7": None, "8": "OUT3", "9": "OUT3", "10": "OUT3", "11": None, "12": "OUT3", "13": "OUT3", "14": "OUT3", "15": "VIN_PROT"}),
    ("U8", "Power_Management:BTS7004-1EPP", "BTS7004 spare1", "Package_SO:Infineon_PG-TSDSO-14-22", None, {"1": "GND", "2": "G4_OUT", "3": "WDOG_DEN", "4": None, "5": None, "6": None, "7": None, "8": "OUT4", "9": "OUT4", "10": "OUT4", "11": None, "12": "OUT4", "13": "OUT4", "14": "OUT4", "15": "VIN_PROT"}),
    ("U9", "Power_Management:BTS7004-1EPP", "BTS7004 spare2", "Package_SO:Infineon_PG-TSDSO-14-22", None, {"1": "GND", "2": "G5_OUT", "3": "WDOG_DEN", "4": None, "5": None, "6": None, "7": None, "8": "OUT5", "9": "OUT5", "10": "OUT5", "11": None, "12": "OUT5", "13": "OUT5", "14": "OUT5", "15": "VIN_PROT"}),
    ("CN4", "Connector:Screw_Terminal_01x02", "FLUSH", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "OUT1", "2": "GND"}),
    ("CN5", "Connector:Screw_Terminal_01x02", "DIVERT", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "OUT2", "2": "GND"}),
    ("CN6", "Connector:Screw_Terminal_01x02", "CONTACTOR", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "OUT3", "2": "GND"}),
    ("CN7", "Connector:Screw_Terminal_01x02", "SPARE1", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "GPIO7", "2": "GND"}),
    ("CN8", "Connector:Screw_Terminal_01x02", "SPARE2", "LCSC:CONN-TH_2P-P3.50_L7.4-W7.0", None, {"1": "OUT5", "2": "GND"}),
    ("K1", "Relay:SANYOU_SRD_Form_C", "SPEED 1-2", "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C", None, {"1": "K1_COIL", "2": "GND", "3": "K1_SPEED", "4": "VIN_PROT", "5": None}),
    ("K2", "Relay:SANYOU_SRD_Form_C", "SPEED 3-2", "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C", None, {"1": "K2_COIL", "2": "GND", "3": "K2_SPEED", "4": "VIN_PROT", "5": None}),
    ("K3", "Relay:SANYOU_SRD_Form_C", "PUMP3", "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C", None, {"1": "K3_COIL", "2": "GND", "3": "K3_SPEED", "4": "VIN_PROT", "5": None}),
    ("Q2", "Transistor_BJT:Q_NPN_BEC", "MMBT5551", "Package_TO_SOT_SMD:SOT-23", None, {"1": "R5_C", "2": "GND", "3": "K1_COIL"}),
    ("Q3", "Transistor_BJT:Q_NPN_BEC", "MMBT5551", "Package_TO_SOT_SMD:SOT-23", None, {"1": "R6_C", "2": "GND", "3": "K2_COIL"}),
    ("Q4", "Transistor_BJT:Q_NPN_BEC", "MMBT5551", "Package_TO_SOT_SMD:SOT-23", None, {"1": "R7_C", "2": "GND", "3": "K3_COIL"}),
    ("R5", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "K1_IN", "2": "R5_C"}),
    ("R6", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "K2_IN", "2": "R6_C"}),
    ("R7", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "K3_IN", "2": "R7_C"}),
    ("D4", "Device:D", "1N4148", "Package_TO_SOT_SMD:SOT-23", None, {"1": "K1_COIL", "2": "VIN_PROT"}),
    ("D5", "Device:D", "1N4148", "Package_TO_SOT_SMD:SOT-23", None, {"1": "K2_COIL", "2": "VIN_PROT"}),
    ("D6", "Device:D", "1N4148", "Package_TO_SOT_SMD:SOT-23", None, {"1": "K3_COIL", "2": "VIN_PROT"}),
    ("CN9", "Connector:Screw_Terminal_01x03", "SPEED CTRL", "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5", None, {"1": "K1_SPEED", "2": "K2_SPEED", "3": "K3_SPEED"}),
    ("CN10", "Connector:Screw_Terminal_01x03", "FLOW PRODUCT", "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5", None, {"1": "5V_P1", "2": "PULSE1_IN", "3": "GND"}),
    ("CN11", "Connector:Screw_Terminal_01x03", "FLOW BRINE", "LCSC:CONN-TH_3P-P3.50_L7.4-W10.5", None, {"1": "5V_P3", "2": "PULSE2_IN", "3": "GND"}),
    ("R8", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "5V_P1", "2": "PULSE1_IN"}),
    ("R9", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "5V_P3", "2": "PULSE2_IN"}),
    ("R10", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "5V_P2", "2": "PULSE1_IN"}),
    ("R11", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "5V_P4", "2": "PULSE2_IN"}),
    ("U10", "74xGxx:74LVC1G17", "74LVC1G17", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": None, "2": "PULSE1_IN", "3": "GND", "4": "GPIO9", "5": "+3V3"}),
    ("U11", "74xGxx:74LVC1G17", "74LVC1G17", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": None, "2": "PULSE2_IN", "3": "GND", "4": "GPIO11", "5": "+3V3"}),
    ("CN12", "Connector:Screw_Terminal_01x04", "OPTO IN", "LCSC:CONN-TH_4P-P3.50_L7.4-W14.0", None, {"1": "OPT1_IN", "2": "OPT2_IN", "3": "OPT3_IN", "4": "VIN_PROT"}),
    ("R12", "Device:R", "2K2", "Resistor_SMD:R_1206_3216Metric", None, {"1": "OPT1_IN", "2": "U12_LED"}),
    ("R13", "Device:R", "2K2", "Resistor_SMD:R_1206_3216Metric", None, {"1": "OPT2_IN", "2": "U13_LED"}),
    ("R14", "Device:R", "2K2", "Resistor_SMD:R_1206_3216Metric", None, {"1": "OPT3_IN", "2": "U14_LED"}),
    ("U12", "Isolator:PC817", "PC817", "Package_SO:SOP-4_3.8x4.1mm_P2.54mm", None, {"1": "U12_LED", "2": "GND", "3": "GPIO8", "4": "+3V3"}),
    ("U13", "Isolator:PC817", "PC817", "Package_SO:SOP-4_3.8x4.1mm_P2.54mm", None, {"1": "U13_LED", "2": "GND", "3": "IN_MANSEL", "4": "+3V3"}),
    ("U14", "Isolator:PC817", "PC817", "Package_SO:SOP-4_3.8x4.1mm_P2.54mm", None, {"1": "U14_LED", "2": "GND", "3": "IN_SPARE", "4": "+3V3"}),
    ("R15", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "+3V3", "2": "IN_TANKLOW"}),
    ("R16", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "+3V3", "2": "IN_MANSEL"}),
    ("R17", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "+3V3", "2": "IN_SPARE"}),
    ("CN13", "Connector:Screw_Terminal_01x05", "ANALOG IN", "LCSC:CONN-TH_5P-P3.50_L7.4-W17.5", None, {"1": "5V_P5", "2": "AN0_IN", "3": "AN1_IN", "4": "AN2_IN", "5": "GND"}),
    ("R18", "Device:R", "1K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "AN0_IN", "2": "AIN0_PREFILTER"}),
    ("R19", "Device:R", "1K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "AN1_IN", "2": "AIN1_SPARE"}),
    ("R20", "Device:R", "1K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "AN2_IN", "2": "AIN2_SPARE"}),
    ("D7", "Diode:BAV99", "BAV99", "Package_TO_SOT_SMD:SOT-23", None, {"1": "AIN0_PREFILTER", "2": "+3V3", "3": "GND"}),
    ("D8", "Diode:BAV99", "BAV99", "Package_TO_SOT_SMD:SOT-23", None, {"1": "AIN1_SPARE", "2": "+3V3", "3": "GND"}),
    ("D9", "Diode:BAV99", "BAV99", "Package_TO_SOT_SMD:SOT-23", None, {"1": "AIN2_SPARE", "2": "+3V3", "3": "GND"}),
    ("C3", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "AIN0_PREFILTER", "2": "GND"}),
    ("C4", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "AIN1_SPARE", "2": "GND"}),
    ("C5", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "AIN2_SPARE", "2": "GND"}),
    ("U15", "Sisu:TPS3431", "TPS3431", "Package_SON:VSON-8-1EP_3x3mm_P0.65mm_EP1.65x2.4mm", None, {"1": "+3V3", "2": "WDOG_CWD", "3": "+3V3", "4": "GND", "5": "GND", "6": "GPIO18", "7": "WDOG_OK", "8": "WDOG_OK", "9": "GND"}),
    ("R21", "Device:R", "20K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "WDOG_OK", "2": "+3V3"}),
    ("C6", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "WDOG_CWD", "2": "GND"}),
    ("J2", "Connector:TestPoint", "WDO heartbeats", "TestPoint:TestPoint_Pad_D1.5mm", None, {"1": "WDOG_OK"}),
    ("U16", "74xGxx:74LVC1G08", "74LVC1G08", "Package_TO_SOT_SMD:SOT-23-5", None, {"1": "DAUGHTER_EN", "2": "WDOG_OK", "3": "GND", "4": "WDOG_OUT_EN", "5": "+3V3"}),
    ("R22", "Device:R", "10K", "Resistor_SMD:R_0402_1005Metric", None, {"1": "WDOG_OK", "2": "+3V3"}),
    ("R23", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "EXP_INT", "2": "GPIO10"}),
    ("R24", "Device:R", "4K7", "Resistor_SMD:R_0402_1005Metric", None, {"1": "+3V3", "2": "SCL"}),
    ("D10", "Diode:BAV99", "BAV99", "Package_TO_SOT_SMD:SOT-23", None, {"1": "SDA", "2": "+3V3", "3": "GND"}),
    ("D11", "Diode:BAV99", "BAV99", "Package_TO_SOT_SMD:SOT-23", None, {"1": "SCL", "2": "+3V3", "3": "GND"}),
    ("C7", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "+3V3", "2": "GND"}),
    ("C8", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "+3V3", "2": "GND"}),
    ("C9", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "5V_BOOT", "2": "5V_SW"}),
    ("C10", "Device:C", "100nF", "Capacitor_SMD:C_0402_1005Metric", None, {"1": "+3V3", "2": "GND"}),
    ("LP1", "Mechanical:MountingHole", "Light pipe", "LCSC:NPTH_5.2mm", None, {}),
    ("#FLG01", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "+3V3"}),
    ("#FLG02", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "GND"}),
    ("#FLG04", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "VIN_12"}),
    ("#FLG05", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "VIN_PROT"}),
    ("#FLG06", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "5V_SW"}),
    ("#FLG07", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "BP_OUT"}),
    ("#FLG03", "power:PWR_FLAG", "PWR_FLAG", "", None, {"1": "+5V"}),
]

NOTES = [
    ((25.4, 17.78), "J1 LINK\n2x10 ribbon to the motherboard,\npin-for-pin per daughter-interface.md 2.\n<= 150 mm, inside the box."),
    ((76.2, 17.78), "WATCHDOG\nU15 TPS3431: WDI falling edge on WDOG_HEARTBEAT\nholds WDOG_OK high ~200 ms (CWD = NC preset).\nU16 ANDs it with DAUGHTER_EN -> WDOG_OUT_EN.\nThat enables all six 74LVC1G08 output gates."),
    ((175.26, 17.78), "OUTPUT GATING - read this first\nEvery driver IN is one expander bit AND WDOG_OUT_EN.\nBTS7004/BTS50015 DEN is DIAGNOSE, not enable.\nDAUGHTER_EN low, no heartbeat, or no expander bit\nall leave the output OFF in hardware."),
    ((25.4, 200.66), "SAFE STATE\nBoth pumps off, flush and diversion de-energised,\nmain contactor open, speed relays open.\nDiversion de-energised = product to reject."),
    ((25.4, 240.66), "DRAFT - DO NOT FABRICATE\nBoost-pump and valve currents, shunt values,\nPTC ratings and the watchdog timeout all need\nmeasuring first. See issue #270."),
]

