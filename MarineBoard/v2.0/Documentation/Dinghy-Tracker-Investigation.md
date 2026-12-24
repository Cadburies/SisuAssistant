# Dinghy tracker investigation

**Status:** desk research for #319, 2026-12-24. Nothing bought, nothing flashed, nothing sent to anyone. A build gets its own issue.
**Why:** Frik wants a small tracker on the dinghy, a Highfield with a Honda BF30, so he can see where it is from Sisu or from ashore. It has to work in the BVI and USVI now and down the Windward Islands in hurricane season ([requirement update, 2026-12-19](https://github.com/Cadburies/SisuAssistant/issues/319#issuecomment-7870060994)). He pointed at NoModem, which runs an LTE phone stack on a bare ESP32-S3.
**Source:** the NoModem README as read on 2026-12-24, the BVI Telecommunications Act 2006, the TRC's Spectrum Management Framework 2018, ITU-R M.585-10, maker datasheets, and the SIM, band and satellite research in the [2026-12-19 comment](https://github.com/Cadburies/SisuAssistant/issues/319#issuecomment-7870259204), cited here as *comment §N*. Links are under *Sources*. *Inference* marks a conclusion that no source states.

## Recommendation

Build the tracker from an off-the-shelf ESP32 board with a certified LTE Cat-1 modem and GNSS: the LilyGO T-A7670G S3 with GPS, about $35. Run it on a roaming IoT SIM, 1NCE first and Hologram as the second to try (comment §7), in an IP67 box with its own battery. The A7670G covers nearly every LTE band used along the route (section 2.3 names the gaps), and 1NCE charges $14 once for 500 MB over 10 years. Skip LTE-M and NB-IoT boards: no network in the BVI or the Windwards apart from Martinique lists either, and the USVI and Martinique listings are unverified. If a field test shows cell gaps that matter, add SPOT Trace (about $12 a month) as the satellite fallback.

NoModem is not an option today. On a public network it may only receive. Most BVI bands are outside its radio's range, and it is built for one frequency at a time. Section 4 lists what would have to change.

## 1. NoModem: what it does and does not do

### The project's claims (README, read 2026-12-24)

- It drives the ESP32-S3's 2.4 GHz Wi-Fi radio as a software-defined radio (esp-sdr) and runs the LTE stack, built from srsRAN 4G parts, on the chip's two cores. An app gets an ordinary ESP-IDF network interface with UDP, TCP and DNS.
- "No SIM card" means a SoftSIM, a SIM profile file from Monogoto (tested) or Onomondo. The profile holds the SIM's keys, lives in RAM and has to be loaded again after every reset.
- Transmitting is "test lab only". LTE frequencies are licensed, and transmitting without the operator's permission is "illegal almost everywhere". Every build ships with transmission off, and the README asks AI agents to decline the transmitting parts when the target is a real operator network.
- The proven runs (24 of 24 signed in, got an IP address and exchanged DNS, UDP and TCP) used a lab cell on the operator's core network, never a public tower, and an older version of the code. The current 10 MHz code has run only on the author's own test cell, over a cable.
- The radio reaches about 1840 to 2780 MHz. Band 1 works as a phone. Band 7 works partly, with 20 MHz cells only. Bands 2, 23, 25, 30 and 65 are "in reach, not tried yet". Bands 3, 4, 66 and 70 transmit below the radio's range, and bands 5, 8, 12, 13, 20, 28 and 71 sit below 1000 MHz. The TDD bands 33 to 41 are not written yet.
- One frequency per build at 10 MHz. Signing in to any cell without per-cell tables is "built, being tested". The one-minute link limit "is gone; long runs are being tested", but links "can end at any time" and the library reconnects by itself.
- Uplink takes 0.4 to 2 s per small packet. The MTU is 80 bytes, so UDP payloads stay at 52 bytes or less. The radio owns CPU core 1 while connected.
- IPv6, SMS, roaming and power saving are on the "not yet" list.
- The cell scanner only receives and runs on any ESP32-S3. The README says receiving "is allowed in most countries; check your local rules".
- Licence AGPL-3.0: the source of anything built on it must be published, even when it is only used over a network. The repository was created on 2026-12-17, and the author tests "in short slots in an academic lab".

### Our inferences

- A tracker has to transmit. On a public network that needs the operator's permission, which rules NoModem out for Sisu before any technical question comes up.
- Even with permission, most BVI bands are out of reach. Of the bands the TRC lists, two fall inside the radio's range: band 2, which nobody has tried, and CCT's band 41/38, which is TDD and not written yet (section 2.3). The Windwards' 700 MHz networks stay out of reach whatever the software does, because the limit is the radio.
- A position report (time, latitude, longitude, battery) fits in 52 bytes, so the small MTU and the slow uplink would not stop a tracker.
- One frequency per build and no roaming mean the tracker loses service when the dinghy reaches a cell on another frequency, until the per-cell work lands.
- With no power saving, every report is a full sign-in with the radio receiving at 88–91 mA and transmitting at up to 340 mA (ESP32-S3 datasheet), plus one core kept busy. That is no better than a modem module, and nobody has measured it.
- NoModem is a week-old research project. It is impressive work, and it is not a product to bolt to a dinghy.

## 2. Answers to the open questions

### 2.1 Data without a physical SIM

A SoftSIM is still a paid subscription. Monogoto lists $1 per SIM and $0.35 a month, with per-MB rates its page did not show for the Caribbean (comment §1). I found no separate SoftSIM price, so using that price for a SoftSIM is a guess. Onomondo publishes no readable country rates. Monogoto lists Flow, Digicel and CCT in the BVI, depending on the SIM identity, and neither provider lists the USVI (comment §1). So a SoftSIM for the BVI exists on paper. The radio and the law block NoModem, not the SIM.

### 2.2 Legality

**BVI.** The Telecommunications Act 2006, s.19(1): "no person shall use the spectrum without a frequency authorisation granted by the Commission". The Act's definition of telecommunications includes reception. Regulations can exempt part of the spectrum (s.19(10)). Under s.22 the Commission, with the Minister's approval, can exempt a ship not registered in the BVI that operates under an authority issued elsewhere. The TRC's Spectrum Management Framework 2018 says no licence-exempt regulations had been made. It planned to limit unlicensed use of 902–928 MHz to 915–928 MHz and to keep 868 MHz closed to unlicensed use. I found no later licence-exempt regulation, which does not prove there is none.

- NoModem transmitting on a BVI operator's band needs that operator's authorisation. Not an option.
- The receive-only scanner falls inside the Act's definition, and no exemption is published. Ask the TRC before running it on board.
- A certified Cat-1 modem on a roaming SIM is a terminal on an operator's network, the way every phone works (inference). The TRC consulted on equipment type approval in 2022 and 2023, so check the A7670G's approvals against what it adopted.
- LoRa: 915–928 MHz is the slice the TRC meant to leave licence-free. With no regulation made, ask the TRC first.
- AIS: a transmitter on a craft that belongs to a parent ship needs its own MMSI in the format 98MIDXXXX, registered against the parent ship's MMSI by the flag administration (ITU-R M.585-10, *Assignment of identification to craft associated with a parent ship*), and the station needs a licence. An AIS man-overboard beacon carries a 972 identity (M.585-10, *Devices using a freeform maritime identity*) and announces a person in the water, so it cannot stand in for a tracker.

**USVI.** FCC rules apply. LoRa at 902–928 MHz is licence-free under 47 CFR 15.247. The LTE bands are licensed to carriers, and 47 U.S.C. 301 forbids transmitting without a licence, so NoModem has the same problem there.

**Windward Islands.** Each island has its own regulator. Not researched island by island.

### 2.3 Carriers and bands

The TRC's framework (2018) lists the spectrum each BVI operator holds:

| LTE band                | Uplink / downlink (MHz) | Holder (TRC)       | NoModem phone mode             | A7670G                   |
| ----------------------- | ----------------------- | ------------------ | ------------------------------ | ------------------------ |
| 17 (700 MHz)            | 704–716 / 734–746       | Flow               | Below 1000 MHz, out of reach   | Inside band 12, see text |
| 13 (700 MHz)            | 776–787 / 746–757       | Digicel            | Below 1000 MHz, out of reach   | Yes                      |
| 5 (850 MHz)             | 824–846.8 / 869–891.8   | CCT, Flow          | Below 1000 MHz, out of reach   | Yes                      |
| 8 (900 MHz)             | 892–915 / 937–960       | CCT                | Below 1000 MHz, out of reach   | Yes                      |
| 3 (1800 MHz)            | 1710–1725 / 1805–1820   | Digicel            | Uplink below the radio's range | Yes                      |
| 4 (AWS-1)               | 1725–1755 / 2125–2155   | Digicel, Flow      | Uplink below the radio's range | Yes                      |
| 2 (1900 MHz)            | 1850–1910 / 1930–1990   | CCT, Digicel, Flow | In reach, not tried            | Yes                      |
| 41 or 38 (2500 MHz TDD) | 2572–2602               | CCT                | TDD not written yet            | Yes (TDD)                |
| 22 or 42 (3500 MHz)     | 3475–3500 / 3575–3600   | CCT                | Too high (3400 MHz and up)     | No                       |

Which of these carry LTE today: Digicel 13 and 4, Flow 12/17 and 2, CCT 8 and 2, and Onomondo also lists CCT on 41 (comment §3, from Wikipedia and Onomondo). In the BVI, NoModem could reach band 2, which is untried, and CCT's band 41, which is TDD and not written yet. Down island and in the USVI (comment §3): Liberty runs 2, 4/66, 5, 12/17 and 30 in the USVI and Viya runs 41. Grenada, St Vincent, St Lucia and Dominica run 12/17 or 13, with band 2 in places. Martinique runs 3, 7 and 20, and Onomondo adds band 1 for Digicel FWI. So on the whole route, NoModem has shown phone mode only on bands that Martinique runs: band 1, and band 7 partly. Even those runs were in a lab.

The A7670G covers FDD bands 1, 2, 3, 4, 5, 7, 8, 12, 13, 18, 19, 20, 25, 26, 28 and 66 and TDD bands 34, 38, 39, 40 and 41 (LilyGO wiki). That covers every band above with three gaps. CCT's 3.5 GHz block is missing, but no source lists it as carrying LTE. Band 30 in the USVI is missing, and Liberty also runs 2, 4/66, 5 and 12 there. Band 17 is not on the list either, though it lies inside band 12's frequencies. Whether Flow's band 17 cells also announce band 12, so that a band 12 modem uses them, is unverified.

LTE-M and NB-IoT: no provider list or index shows either live in the BVI, Dominica, St Lucia, St Vincent or Grenada. Listings for two places conflict with the rest (comment §2). 1NCE marks LTE-M and NB-IoT for the USVI, and the GSMA map lists AT&T LTE-M for "Virgin Islands", while Wikipedia says AT&T is not in the USVI. Monogoto marks LTE-M verified on Digicel Martinique for one SIM identity only. Treat both as unverified. Do not count on 3G fallback either: Onomondo lists the Digicel BVI 3G switch-off for 31 March 2027.

### 2.4 Band and cell limits for a tracker

The 52-byte payload and the 0.4 to 2 s uplink would carry a position report. Dropped links are fine for a tracker that sends UDP and retries. The blockers are the bands (section 2.3) and the single frequency per build, which fails as soon as the dinghy moves to another cell. Section 4 has the full list.

### 2.5 Power and battery

| Part                     | State                                  | Current                | Source                                            |
| ------------------------ | -------------------------------------- | ---------------------- | ------------------------------------------------- |
| A7670 modem              | Sleep                                  | under 2.5 mA           | SIMCom A7670 hardware design V1.06                |
| A7670 modem              | Peak; the supply must deliver it       | 2 A                    | SIMCom A7670/SIM800/A7672 compatible design V1.02 |
| L76K GNSS                | Acquiring or tracking                  | 29 mA                  | Quectel L76K hardware design V1.0, table 2        |
| L76K GNSS                | Backup (keeps time and orbit data)     | 8 µA                   | same                                              |
| ESP32-S3 CPU             | Awake, radio off, 80 to 240 MHz        | 22–66 mA               | ESP32-S3 datasheet v2.2, table 5-9                |
| T-A7670X-S3 board        | Deep sleep                             | 314 µA                 | LilyGO, via comment §4                            |
| ESP32-S3 radio (NoModem) | Receiving / transmitting at full power | 88–91 mA / 340 mA peak | ESP32-S3 datasheet v2.2, table 5-7                |

Rough budget for a report every 10 minutes (inference, with assumed numbers): GNSS on for about 12 s at 29 mA, then the modem awake for about 20 s at an average of 150 mA to sign in and send, with the ESP32-S3 awake through both, then everything off and the board in deep sleep. GNSS and modem take about 0.93 mAh per report, and the ESP32-S3 adds 0.2 to 0.6 mAh for its 32 s. That makes 1.1 to 1.5 mAh per report, 160 to 220 mAh a day for 144 reports, plus 7.5 mAh of deep sleep: about 170 to 225 mAh a day. One 18650 cell (the board has a holder; about 2,500 mAh usable, an assumption) would last 11 to 15 days. A report every 5 minutes halves that. The 150 mA average is the weakest number here, so measuring one report cycle on the bench comes first in the build.

NoModem would need the S3 radio receiving through a full sign-in for every report, at 88–91 mA plus the CPU, with no power saving. Nobody has published a figure per report.

Charging: a small solar panel on the box, or a 12 V to 5 V supply if the BF30 has a charging output (not checked). Keep the tracker's own battery either way, so cutting the dinghy's battery does not silence it.

### 2.6 GPS

The L76K needs 30 s for a cold start without assistance, 5.5 s with AGNSS and 2 s for a hot start (Quectel). A hot start needs the module's backup supply kept up between fixes, at 8 µA. The A7670G has no GNSS of its own. The S3 board's GPS version (SKU H799) adds an external Quectel L76K, as does the T-A7670G R2 (LilyGO's T-A7670X-S3-Standard guide; comment §4). The same guide lists battery and solar ADC pins on the S3 board.

### 2.7 Enclosure, mounting and theft

- An IP67 box (IEC 60529: dust-tight, and survives immersion to 1 m for 30 minutes) in a UV-stable plastic such as polycarbonate or ASA. Add a vent membrane, so heating and cooling do not pump salt air past the seal.
- Battery and antennas inside the box. The only way in is one gland or sealed connector for the charging lead, from a panel outside the box or a 12 V feed. Check the cell's charging temperature limit against a closed box in the sun.
- Mount it out of sight, inside the console or under a seat, screwed rather than stuck. Plastic or fibreglass over it is fine. Metal over it blocks GNSS and LTE.
- Theft: its own battery keeps it reporting when the dinghy's battery is cut. Alerts for a dinghy that moves when it should be still belong to the build issue (firmware and HA).

### 2.8 Antennas

- The LTE antenna has to cover 700 MHz for bands 12, 13 and 17 as well as 1700 to 2700 MHz. Check the supplied antenna's bands on arrival.
- GNSS needs a clear view of the sky, with the patch facing up.
- The WROOM-1U connector serves the ESP32's own radio. It matters for NoModem, whose radio is the Wi-Fi radio (the README suggests a WROOM-1U with a wide-band antenna for the scanner), and for Wi-Fi or ESP-NOW range to Sisu. A modem board's LTE antenna connects to the modem, so the WROOM-1U does not help it.

### 2.9 Where the position shows

- HA: as a device tracker, on the HA map and in the phone app ashore.
- Signal K: its data model keeps other vessels next to `self`, as it does for AIS targets ([Signal K data model](https://signalk.org/specification/1.7.0/doc/data_model.html)). The dinghy can appear there as a second vessel, and Sisu Nav can draw it.
- The tracker reports over the internet, so the build issue has to choose the endpoint and its authentication and run the cyber-check review (`AGENTS.md` rule 14).

## 3. Comparison

| Option                                           | Cost: hardware + running                      | Coverage from Sisu and ashore                                                      | Power                                      | Effort                          | Legality                                     |
| ------------------------------------------------ | --------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ | ------------------------------- | -------------------------------------------- |
| NoModem on an ESP32-S3                           | About $5 + SoftSIM (price not published)      | One frequency per build; BVI: band 2 untried, band 41 TDD not written              | No power saving                            | Research code; we would test it | Transmitting needs the operator's permission |
| Cat-1 board + roaming SIM (T-A7670G S3 with GPS) | About $35 + $14 per 10 years (1NCE)           | Nearly every band on the route (section 2.3)                                       | About 170–225 mAh/day at 10 min (estimate) | Firmware + endpoint to write    | Certified modem on an operator network       |
| LTE-M / NB-IoT board (T-SIM7080G S3)             | $34–36 + IoT SIM                              | None listed in the BVI or Windwards bar Martinique; USVI and Martinique unverified | Lowest of the cellular options             | Same as Cat-1                   | Same as Cat-1                                |
| LoRa from the dinghy to Sisu                     | About $108 for two T-Beam Supreme boards      | Line of sight to Sisu only                                                         | Low (inference)                            | Gateway on Sisu                 | BVI: ask the TRC; USVI: 47 CFR 15.247        |
| Wi-Fi, ESP-NOW or BLE to Sisu                    | About $54 for one T-Beam Supreme (with GNSS)  | Alongside and close by only                                                        | Low (inference)                            | Low                             | 2.4 GHz; no BVI exemption published          |
| Sentinel BM-50 (cellular boat monitor)           | €699 bundle + €150/year from year 2           | BVI and Windwards; Martinique on request; USA listed, USVI not named               | Not checked                                | Install, no code                | Commercial product                           |
| SPOT Trace                                       | $80–130 + $11.95/month, 12-month term         | Globalstar; Caribbean coverage not checked                                         | 4 AAA lithium cells                        | None                            | Certified product                            |
| ZOLEO or inReach Mini 3                          | $199 or $350–450 + $26–30/month               | Global (Iridium)                                                                   | inReach: up to 350 h at 10 min             | None                            | Certified products                           |
| RockBLOCK 9603 + ESP32                           | $302 + $17/month + about $576/month at 15 min | Global (Iridium)                                                                   | Transmit peaks, supercapacitor             | Medium                          | Certified module                             |
| AIS tracker (em-trak I100-X)                     | $743 + $254 programming kit                   | VHF line of sight to Sisu and shore receivers                                      | Five days on battery, or $74 power cable   | Low, plus MMSI paperwork        | Own 98MID MMSI + station licence             |

Prices: the SIMs, SPOT Trace, ZOLEO, inReach and RockBLOCK from comment §1, §5 and §6 (checked 2026-12-19). The T-Beam Supreme from Rokland's store, Sentinel from its pricing page and country list, and em-trak from its 2026 retail price list (checked 2026-12-24). The Cat-1 power figure is the estimate in section 2.5. The low power of LoRa and ESP-NOW is our inference, not a measurement.

Sentinel is a boat monitor, not a dinghy tracker. It was checked for coverage and price only; whether it runs on a dinghy's power is unknown. Its country page puts the French West Indies, Martinique included, under coverage on request.

AIS for the dinghy is legal with its own 98MID MMSI and a station licence, and it would show on Sisu's AIS with no internet at all. It is the dearest option to buy, about $1,000 with the programming kit, and has no subscription. It runs five days on its own battery, or from the dinghy's battery or a solar panel through a $74 power cable (em-trak). It still does not suit this job: it reaches only as far as VHF line of sight, needs its own MMSI and licence, and broadcasts the dinghy's position to every receiver in range.

## 4. What would make NoModem an option

- Lawful transmitting: the operator's permission, and whatever approval the TRC, or the FCC in the USVI, asks of a terminal. Today the project supports lab use only.
- Bands: phone mode proven on band 2, and TDD written for CCT's band 41/38. Bands 3, 4, 5, 8, 13 and 17 stay out of reach because of the radio, so BVI coverage would be band 2 and band 41 cells only, and the 700 MHz networks down island would never work.
- Signing in to any cell and roaming, instead of one frequency per build.
- Power saving, and a measured current for one report.
- Runs on public networks, with permission, beyond the author's lab.

The scanner could list the band 2 and band 4 cells around Sisu now, because both downlinks sit inside its tuning ranges, after asking the TRC (section 2.2). The tracker choice does not need it, because the TRC's table already names the bands.

## 5. Still unverified

- USVI coverage for each SIM, and USVI LTE-M (comment §8).
- Which networks each SIM can use down island, and real coverage at anchorages and between islands.
- Whether Flow's band 17 cells announce band 12.
- The A7670G's type approval for the BVI and the other islands.
- The current of one real report cycle. The 150 mA average is an assumption.
- A charging output on the BF30.
- Globalstar's Caribbean coverage for SPOT Trace.
- Each Windward island's rules for LoRa and trackers.
- Any BVI licence-exempt regulation made after 2018.

## Sources

- [NoModem README](https://github.com/jonathanmuller/NoModem), read 2026-12-24
- [BVI Telecommunications Act No. 10 of 2006](https://laws.gov.vg/sites/default/files/2025-10/Telecommunications%20Act%20No.%2010%20of%202006.pdf)
- [TRC Spectrum Management Framework 2018](https://www.trc.vg/wp-content/uploads/2020/12/SMF-2018-Final-Doc-Post-Consultation-050318-TRK-004.pdf)
- TRC type approval consultations, [first (2022)](https://www.trc.vg/wp-content/uploads/2022/02/First-consultation-on-Type-Approval-Regulatory-Framework-VI-270122-01-22.pdf) and [second (2023)](https://www.trc.vg/wp-content/uploads/2023/01/2023_01_23_Second_consultation_on_Type_Approval_Framework-003.pdf)
- [ITU-R M.585-10 (04/2026)](https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.585-10-202604-I!!PDF-E.pdf)
- [47 CFR 15.247](https://www.ecfr.gov/current/title-47/section-15.247)
- [47 U.S.C. 301](https://www.law.cornell.edu/uscode/text/47/301)
- [ESP32-S3 datasheet v2.2](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf)
- [SIMCom A7670 Series Hardware Design V1.06](https://github.com/Xinyuan-LilyGO/LilyGo-Modem-Series/blob/main/datasheet/A76XX/A7670%E7%B3%BB%E5%88%97%E7%A1%AC%E4%BB%B6%E8%AE%BE%E8%AE%A1%E6%89%8B%E5%86%8C_V1.06.pdf) (Chinese, in LilyGO's repository): sleep current under 2.5 mA
- [SIMCom A7670 & SIM800 & A7672 Series Compatible Design V1.02](https://www.rbtronic.com.ua/simcom/LTE/A7672/A7670_SIM800_A7672_Series_Compatible_Design_V1.02.pdf)
- [Quectel L76K Hardware Design V1.0](https://files.waveshare.com/upload/d/db/Quectel_L76K_Hardware_Design_V1.0.pdf)
- [LilyGO T-A7670X wiki](https://wiki.lilygo.cc/products/t-sim-series/t-a7670/)
- [LilyGO T-A7670X-S3-Standard guide](https://github.com/Xinyuan-LilyGO/LilyGo-Modem-Series/blob/main/docs/en/esp32s3/a7670x-s3-standard/README.MD)
- [Rokland: LilyGO T-Beam Supreme, 915 MHz, L76K](https://store.rokland.com/products/lilygo-t-beam-supreme-esp32-s3-lora-development-board-sx1262-915mhz-gps-l76k-or-u-blox), $53.97
- Sentinel [pricing](https://www.sentinelmarine.net/pricing) and [country list](https://www.sentinelmarine.net/faq/in-which-countries-is-sentinels-service-available)
- [em-trak retail price list 2026](https://em-trak.com/wp-content/uploads/2026/11/em-trak-retail-updated-price-list-2026.pdf)
- [Signal K data model 1.7.0](https://signalk.org/specification/1.7.0/doc/data_model.html)
- IEC 60529, degrees of protection provided by enclosures (IP code)
- [#319 research comment, 2026-12-19](https://github.com/Cadburies/SisuAssistant/issues/319#issuecomment-7870259204), with its own sources for SIM coverage and prices, LTE bands, boards and satellite plans
