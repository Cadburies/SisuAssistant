# NMEA network plan for the ESP32 boards

Plan written 2026-12-31 for issue #347. Nothing in it is built. It answers three owner questions: which data the ESP32 boards should put on SeaTalkNG and MQTT, how the boards can back each other up, and whether a mesh makes sense for where each board sits.

A board puts data on SeaTalkNG only when the helm should still see it with Wi-Fi or HA down, and only when no instrument already sends it. Every board keeps its main path over SisuIoT Wi-Fi to HA through the ESPHome API. HA republishes the alternator data and the saloon house voltage to MQTT and Signal K, as today.

## What goes on SeaTalkNG

| Quantity                                                | Source                                       | PGN                               | Decision                        |
| ------------------------------------------------------- | -------------------------------------------- | --------------------------------- | ------------------------------- |
| Fresh water tanks, fuel after #273                      | Levels board `.43`, forward                  | 127505 Fluid Level                | Yes, first                      |
| Alternator voltage, current, temperature                | Alternator boards `.41`, `.42`               | 127506 DC type alternator, 127508 | Yes                             |
| House bank voltage, current, state of charge            | BMV-702 through the CCGX                     | 127508, 127506 from the GX        | Yes, from the GX only           |
| Engine RPM, coolant, oil pressure, alternator potential | YDEG-04 on each Yanmar                       | 127488, 127489, 127508            | Live since #25, never duplicate |
| Engine-room air temperature                             | Alternator boards, second DS18B20            | 130316, source engine room        | Optional, see engine rooms      |
| Freezer temperature                                     | Freezer `.44`, relayed by the saloon display | 130316, source freezer            | Optional                        |
| Watermaker state, salinity, pressures, flows            | Watermaker board, forward port cabin         | 130567 Watermaker status          | Optional, status only           |
| House voltage at each board                             | Every Marine Board                           | None                              | Stays off SeaTalkNG             |

**Tanks.** Helm displays read 127505 straight off the bus. The CCGX and VRM need one N2K device per tank, because section 5.5 of the GX manual says one function reporting several fluid levels is not supported. Each tank device needs class 75 Sensors with function 150 Fluid Level, or class 80 General with function 190 Transducer or 170 Sensor.

**Alternators.** Each board announces itself as class 35 Electrical Generation with function 141 DC Generator, the identity the E-MAAX used. It sends 127506 with the DC type set to alternator, and voltage, current and temperature in 127508. Section 5.11 of the GX manual asks for that before a GX lists an N2K alternator. The GX only displays those values and uses them in no calculation, so GX support is a bonus. 127751 DC Voltage/Current is optional; the E-MAAX sent it too. Battery instances 0 and 1 are taken, see the checks below.

**House bank.** The CCGX's NMEA 2000-out function, added in Venus OS v2.40, puts the BMV-702 on the bus as its own device with its own instance. The CCGX has one VE.Can port and it is isolated. Connecting it to SeaTalkNG takes Victron's VE.Can to NMEA 2000 cable and a SeaTalkNG adapter, no firmware. An ESP never sends house state of charge, per `.ai_context/sources.md` rule 5.

**House voltage per board.** 127508 carries one voltage per battery instance, so the location readings stay in Signal K and HA, per `.ai_context/naming.md` §3.2.

## Paths and backups

```mermaid
flowchart LR
  subgraph fwd [Forward]
    LVL[Levels .43]
    WMB[Watermaker board]
  end
  subgraph er [Engine rooms]
    ALT[Alt boards .41 / .42]
    YDEG[YDEG-04 x2]
  end
  subgraph aft [Cockpit table]
    FRZ[Freezer .44]
    LILY[LilyGo .47]
  end
  subgraph panel [Saloon panel]
    SAL[Saloon display .45]
    GX[CCGX + BMV-702]
  end
  STNG[(SeaTalkNG)]
  LVL -.->|ESP-NOW| WMB
  WMB -->|127505 tanks| STNG
  ALT -->|127506 + 127508| STNG
  YDEG -->|engine PGNs, live| STNG
  GX -->|N2K-out house bank| STNG
  FRZ -.->|ESP-NOW, live| LILY
  FRZ -.->|ESP-NOW| SAL
  SAL -->|130316 freezer| STNG
  STNG --> HELM[OL43 / Axiom]
  STNG --> YDWG[YDWG-02]
  YDWG -->|SisuIoT Wi-Fi| SK[Signal K]
```

- The diagram leaves out each board's main path over SisuIoT Wi-Fi to HA. That path does not change.
- SeaTalkNG is the helm's backup. The OL43 gauges, the Axiom and the CCGX read it with no Wi-Fi, HA or F8, which is risk R23.
- SeaTalkNG is not a Signal K backup during a SisuIoT outage, because the YDWG-02 reaches Signal K over SisuIoT too. It does get around the weak engine-room Wi-Fi of R15 and around HA Green, because Signal K reads the YDWG stream directly for PGNs the kernel ingest does not own. Before relying on that, check that the YDWG's NMEA 0183 server passes 127505, 127506 and 127508.

## By location

### Engine rooms

An ESP32-S3 has one CAN controller, so each alternator board sits on one CAN bus. Pick SeaTalkNG over the Yanmar port. The YDEG-04s already copy the Yanmar data onto SeaTalkNG, so a board on SeaTalkNG hears RPM, coolant and oil pressure and can send its own data too. On the Yanmar port the board could only listen, the helm would never see its data, and it would be a homemade node on the engine's own bus, which is risk R16.

Each YDEG-04 sits at its engine and already has a SeaTalkNG cable, so a T-piece on that run is probably the shortest drop. Nobody has confirmed where the backbone runs.

On SeaTalkNG each alternator board can read the other board's 127508 for the shared house-current budget from #16 and #62, instead of getting it through HA. When that data stops, the board falls back to half the budget, as it does now when HA is down.

A second DS18B20 would give engine-room air temperature, but GPIO15 is the alternator-temperature bus. `alt_t` in `homeassistant/esphome/packages/marine_alternator.yaml` has no `address:`, and both sensors need one once the bus carries two devices. A fault on the air probe's cable would also take `alt_t` down, and a stale `alt_t` trips the #14 fault latch, which holds the field off. Weigh that before adding the probe.

### Saloon panel

The E-MAAX controller is coming out, which frees a hole in the panel next to the CCGX. Put a display with CAN there. The Waveshare 4.3B saloon display has CAN, RS-485, a 7 to 36 V input and opto-isolated digital inputs, and `homeassistant/esphome/saloon_display.yaml` uses none of them. Give it a SeaTalkNG drop and leave its built-in terminator switched off. It then becomes the ESP-NOW relay, and a backup readout that needs no Wi-Fi for the house bank, tanks, alternators and engines. A bigger screen elsewhere can stay a plain HA display.

The E-MAAX cables end at this panel too. The AT3 manual says its FCM, SCM and BCM modules connect over M8 and M12 communication cables, and that the FCM end is electrically isolated. Keep those cables out of the data path:

- The Marine Board CAN transceiver is not isolated, a choice made in #244. A private CAN link over an E-MAAX cable would tie the engine-room negative to the panel through one thin conductor that runs next to the field and phase leads. Nobody knows yet whether its cores are twisted or shielded.
- A private link would also take the panel display's only CAN port, so the display could not join SeaTalkNG.

Use a free E-MAAX cable as a spare, or for one alarm contact from an alternator board, such as alternator fault or field cut, into the display's opto-isolated input. That link is isolated and has no protocol to fail. Only if SeaTalkNG cannot reach an engine room, run a slow two-node CAN link over the cable, terminated at both ends and never joined to SeaTalkNG.

### Forward

The levels board goes next to the water tanks. The watermaker board will sit in the forward port cabin, where the owner says SeaTalkNG is within reach. One N2K node forward is enough. If a drop is near the tanks, the levels board sends 127505 itself. If not, it sends its levels over ESP-NOW to the watermaker board, which puts them on the bus.

NMEA 2000 has a watermaker PGN, 130567 Watermaker Input Setting and Status. It carries the operating state, salinity, filter, feed and system pressures, product and brine flow and run time. That is the optional NMEA 2000 status `MarineBoard/v2.0/Documentation/Spectra-Replacement-Plan.md` lists for the watermaker board's CAN port. Its value is on the helm displays, because HA already gets this data, from the Spectra WebSocket bridge today and from the board's ESPHome API later. Check that the Axiom and OL43 display 130567 before building it. Signal K has no watermaker path yet. If the board sends it, it sends status only and rejects 126208 command requests. Start and stop are machinery control under `.ai_context/safety.md` invariant 10, and they stay with HA and the board.

`homeassistant/esphome/waterlevels.yaml` labels the levels board Saloon in `loc_label` and `area_name`, so HA shows its house voltage as a saloon reading. When the board moves forward, rename it through the rule 3 cascade.

### Cockpit table

The freezer controller is a v1.9 Marine Board, so it has a CAN port, but the owner says no SeaTalkNG cable reaches the cockpit table. In practice it has Wi-Fi and ESP-NOW. It already talks to the LilyGo display over encrypted ESP-NOW, with peers limited to the two MACs. To put freezer temperature on SeaTalkNG, add the saloon display as a third peer and let it send 130316. That needs a new peer MAC key in `homeassistant/secrets.yaml` and `homeassistant/secrets.yaml.example`, which rule 4 keeps in step. If a drop ever reaches the table, the controller sends 130316 itself, after the v1.9 rework in check 2. Either way it is optional, and the ESPHome API to HA stays the freezer's main path.

## ESP-NOW instead of a mesh

ESP-NOW covers one hop. ESPHome's `packet_transport` over `espnow`, which the freezer pair already uses, lets one board read another board's sensors. ESPHome has no multi-hop mesh, and the ESP32-S3 has no Thread or Zigbee radio. So the "mesh" is a star: each board without a SeaTalkNG drop sends to the nearest board that has one.

Set the SisuIoT 2.4 GHz channel to 6. `NETWORK.md` allows channels 1 to 11. A freezer board that cannot reach the router parks its radio: `park_radio` in `homeassistant/esphome/freezer_marineboard.yaml` turns Wi-Fi off and moves ESP-NOW to channel 6, while the boards still on the router stay on the router's channel. Unless the router uses channel 6, the board that just lost Wi-Fi cannot reach the others, and that is the moment it needs ESP-NOW.

Measure the bow-to-stern range before relying on a link that long.

## Checks before any board transmits

1. No CAN firmware exists yet, per `MarineBoard/v2.0/mother-daughter-plan.md`. Use a proven NMEA 2000 library as an ESPHome external component, so address claim, product information and fast-packet transfer come from tested code rather than hand-built `canbus` frames.
2. On v1.9 boards, remove C26 and C29, the 47 nF parts, and check the CAN edges on a scope before the board joins any backbone. Never make one a backbone end until that check passes. Both rules come from `MarineBoard/temp-fix-v1.9.md` and #294.
3. Bench-test every new transmitter, the saloon display included, on a spare SeaTalkNG segment in listen-only mode first. That is risk R16 and `.ai_context/safety.md` invariant 9.
4. #244 chose a non-isolated transceiver and says to revisit that when a second CAN node joins. Measure the ground offset between each engine room and the backbone before the first alternator board goes on.
5. Plan the instances from a live device list. The YDEG-04s send their starter batteries as battery instance 0 for port and 1 for starboard, so the house bank and both alternators need other numbers.
6. Keep one name per quantity in Signal K, per rule 11. Alternators reach Signal K today over MQTT as `electrical.alternators.<side>`, while N2K 127508 would land at `electrical.batteries.<n>`. Tanks are not in Signal K yet. N2K 127505 would land at `tanks.freshWater.<n>`, while `.ai_context/naming.md` §7 plans `tanks.freshWater.aft` and `.fwd`. Settle each name before the first board transmits. Either drop the N2K copy in Signal K, or move the MQTT name onto the N2K path through the rule 3 cascade.
7. CAN stays out of the safety loop. The hard ceilings and cutoffs run on each board from its own sensors, per `.ai_context/safety.md` invariant 7.

## Stale context to fix with the first CAN issue

- `.ai_context/safety.md` invariant 9 names GPIO43/44 for CAN. Those were the v1.00 pins. v1.9 and v2.0 use GPIO5 TX and GPIO6 RX, per the pin table in `MarineBoard/v2.0/Technical Specs.md`.
- `.ai_context/naming.md` §1, §3.1, §12 and §13 give the house bank N2K battery instance 0, and §3.1 gives a start bank instance 1. The YDEG-04s already use 0 and 1 for the port and starboard starter batteries, per `homeassistant/python_scripts/signalk_engines.py`.

## Order of work

1. List every device on the bus from the YDWG-02 and trace where the backbone runs. Then write the instance plan into the four `.ai_context/naming.md` sections listed above.
2. Turn on NMEA 2000-out on the CCGX and connect its VE.Can port to SeaTalkNG.
3. Put the tanks on 127505, on the bench first, then aboard after the tank calibration in #2.
4. Put the alternators on 127506 and 127508 after the shadow commissioning in #11.
5. Add the panel display's drop and the ESP-NOW relays, and set the router to channel 6.

## Owner decisions

- Where the backbone runs, in particular whether it reaches the engine rooms, the saloon panel and the forward cabins.
- Which display goes in the E-MAAX hole.
- How many E-MAAX cables reach the panel, and their conductor size, twist and shielding.

## Sources

- Repo context: `.ai_context/sources.md`, `.ai_context/data_flow.md` for the YDEG-04 engine data from #25, `.ai_context/naming.md`, `.ai_context/safety.md`, `.ai_context/risks.md` for R15, R16 and R23, `MarineBoard/v2.0/Technical Specs.md` § CAN, `MarineBoard/temp-fix-v1.9.md`, `MarineBoard/v2.0/Documentation/Freezer-Replacement-Plan.md` and `NETWORK.md`.
- [Victron GX manual](https://www.victronenergy.com/upload/documents/CCGX/140558-CCGX__Venus_GX__Cerbo_GX__Cerbo-S_GX_Manual-pdf-en.pdf), section 4.5 for the isolated VE.Can port, 5.5 for N2K tank senders, 5.11 for N2K alternators and 14.8 for NMEA 2000-out.
- [Venus OS v2.40 release notes](https://www.victronenergy.com/blog/2019/12/11/venus-os-v2-40-nmea2000-out-solar-irradiance-and-more), which added NMEA 2000-out.
- [canboat PGN 130567](https://github.com/canboat/canboat/blob/master/database/pgns/130567-watermakerInputSettingAndStatus.yaml), the watermaker status PGN from the 2013 NMEA 2000 amendment.
- [Waveshare ESP32-S3-Touch-LCD-4.3B](https://docs.waveshare.com/ESP32-S3-Touch-LCD-4.3B) for the display's CAN, RS-485, power input and isolated inputs.
- [ESPHome packet transport](https://esphome.io/components/packet_transport) and its ESP-NOW platform.
- E-MAAX AT3 manuals: the complete system user manual for the module cables and FCM isolation, and the USI manual for the AT3's NMEA 2000 identity and PGNs.
