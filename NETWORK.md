# Sisu vessel network & infrastructure

**Version:** 1.7 · December 2026  
**Status:** Fixed vessel addressing (HA · TNAS · ESPs · lab bench)  
**Ops:** Agent access + human checklist → **`OPS.md`**  
**Stack split (2026-08-15, #51):** Kernel **Mosquitto + NMEA ingest** run on **HA Green** `.20` (official `core_mosquitto` + `logins:` for ingest/SK) — permanently. Signal K / Grafana / Influx run on **TerraMaster F8** `.21` (live 2026-09-16, #6).

**Router:** **GL.iNet Flint 3 (GL-BE9300)** Wi‑Fi 7  

Covers SSIDs, HA Green, TerraMaster F8 SSD Plus, ESP32 IoT, Signal K, NMEA 2000 / SeaTalkNG, helm displays, secrets, time-series storage, and **required GL-BE9300 actions**.

Related: `Technical Specifications.md`, `MarineBoard/v2.0/Technical Specs.md`, `.ai_context/naming.md`.

---

## 1. Goals

1. **All ESP32s** on **2.4 GHz SisuIoT** (ESP limitation).  
2. **Phones/laptops** stay on **Sisu** (Wi‑Fi 7) and open **HA** without joining SisuIoT — and still see live IoT.  
3. **HA Green** on **192.168.0.x** Ethernet next to **TNAS 192.168.0.21**.  
4. **ESPs** on **192.168.10.x** (SisuIoT).  
5. **MQTT kernel** on HA Green; **Signal K + Grafana** on TerraMaster F8 (Ethernet).
6. **NMEA 2000 / SeaTalkNG** for helm (e.g. Veratron OL43), independent of Wi‑Fi.
7. **NMEA 2000 CAN shield and ground (#244):** the drop-cable shield bonds to vessel ground at the **backbone** end only, never at the Marine Board. `U7` pin 3 is signal ground and the single CANH/CANL reference; no USB, 12 V return or sensor screen may tie to the CAN drop. The board is not isolated — see `MarineBoard/v2.0/Technical Specs.md` § CAN isolation and shield.

---

## 2. Physical / logical topology

```text
                    ┌──────────────────────────────────────┐
                    │  GL.iNet GL-BE9300 (Flint 3)         │
                    │  Wi‑Fi 7 router + switch             │
                    │                                      │
                    │  SSIDs:                              │
                    │   · Sisu      → 192.168.0.0/24       │
                    │   · Sisu-Guest (isolated)            │
                    │   · SisuIoT   → 192.168.10.0/24      │
                    │                                      │
                    │  MUST: route .0 ↔ .10 (see §3–§4)  │
                    └───┬──────────────┬───────────────┬───┘
                        │ Ethernet     │ Ethernet      │ 2.4 GHz SisuIoT
                        ▼              ▼               ▼
              ┌─────────────────┐  ┌────────────────┐  ┌──────────────────┐
              │ HA Green        │  │ TerraMaster    │  │ ESP32 nodes      │
              │ 192.168.0.20    │  │ F8 SSD Plus    │  │ .41 alt port     │
              │ HA Green        │  │ 192.168.0.21   │  │ .42 alt stbd     │
              │                 │  │                │  │ .43 levels       │
              │                 │  │                │  │ .44 freezer      │
              │                 │  │                │  │ .47 freezer disp │
              │ HA + ESPHome    │  │ SK · Grafana   │  │ Alts · Levels    │
              │ MQTT kernel     │  │ Influx         │  │ Freezer          │
              └────────┬────────┘  └───────┬────────┘  └────────┬─────────┘
                       │                   │                    │ N2K
                       ▼                   ▼                    ▼
              Browser on Sisu        KIP / Grafana        Raymarine · Veratron
              http://192.168.0.20    on 192.168.0.21      OL43 (helm)
```

---

## 3. SSID roles (GL-BE9300)

| SSID | Subnet | Band / clients | Internet | Role |
|------|--------|----------------|----------|------|
| **Sisu** | **192.168.0.0/24** | Wi‑Fi 7 capable phones/laptops + Ethernet LAN | Yes | Humans, HA browser, SK/Grafana UI |
| **SisuIoT** | **192.168.10.0/24** | **2.4 GHz** ESP32s | Yes | All IoT / ESPHome devices |
| **Sisu-Guest** | (guest) | Guests | Optional | **Fully isolated** from `.0` and `.10` |

### 3.1 “Stay on Sisu and still see IoT”

ESPs **cannot** usefully join Sisu if that SSID is Wi‑Fi 7–only for clients.  
Solution: **GL-BE9300 routes** `192.168.0.0/24` ↔ `192.168.10.0/24` with explicit firewall allows.

| From | Must reach | Why |
|------|------------|-----|
| Phone on **Sisu** (`.0`) | HA Green `:8123` | Open HA without SSID hop |
| HA Green (`.20`) | Each ESP on `.10` | ESPHome API (HA connects **to** devices) |
| HA Green / SK / phones | Green `192.168.0.20:1883` | MQTT kernel |
| Phone on **Sisu** | F8 `:3000` / Grafana | SK / trends |
| ESP on **SisuIoT** | DHCP, DNS, NTP; optionally HA | Connectivity / OTA via LAN |

If this is wrong: ESP shows “connected to Wi‑Fi” but HA shows **unavailable**.

### 3.2 Internet on SisuIoT

Allowed. Prefer DNS+NTP; OTA via HA/ESPHome on LAN. **Do not** port-forward MQTT, HA, Grafana, or ESP web to WAN.

---

## 4. GL.iNet GL-BE9300 (Flint 3) — required actions

Admin UI is typically `http://192.168.8.1` on stock firmware, or your LAN IP once re-addressed. Menu names vary slightly by TOS version; map the **intent** below.

### 4.1 Networks / SSIDs

| Action | Setting |
|--------|---------|
| Main / LAN Wi‑Fi | SSID **`Sisu`**, password per `secrets.yaml` (`sisu_wifi_*`) |
| Bands for Sisu | Enable Wi‑Fi 7 / multi-band as desired for phones/laptops |
| IoT Wi‑Fi | SSID **`SisuIoT`**, exactly `wifi_ssid` in `secrets.yaml`. **2.4 GHz only**, WPA2-PSK (not WPA3-only), not hidden, channel 1–11, 802.11b/g/n allowed. Password `wifi_password`. GL firmware 4.10 lists it as the IoT network (`iot2g`) |
| Guest | SSID **`Sisu-Guest`** — isolation **ON**, no access to LAN/IoT |
| SisuIoT isolation | **OFF** (or custom rules allowing HA + F8 only) |

**Renaming the SisuIoT SSID takes every IoT client offline (#344).** Each client stores the name: the ESPHome builds compile in `wifi_ssid`, and the YDWG-02 and DataHub keep the network they were set up on. A client skips a network with any other name, so the router logs nothing from it. The SSID was `Sisu-IoT` until NMEA stopped at 07:43 UTC on 15 Dec 2026. On 28 Dec the router's IoT SSID was `SisuIoT`; the owner kept that name, and the YDWG, saloon display and Victron GX were moved over. The DataHub followed on 30 Dec through its own hotspot.

To change the SSID, update `wifi_ssid` first, then move each client while it is still on the old name. ESPHome devices: OTA the rebuilt build, which keeps their `manual_ip`. YDWG-02 last before the rename: **Wi‑Fi Client** page, new name and password, **Connect!**. It switches at once, so rename the router straight after. If the router was renamed first, set it back to the old name for the switch-over: every client rejoins at its usual address. Then the DataHub, through its own `PW-Hub-…` hotspot (`http://10.10.10.1` → Settings → WiFi, pick the new SSID). That list only offers networks the DataHub can see at that moment, so with the router's single IoT SSID it can't move before the rename; a request naming an unseen SSID was not applied (30 Dec). Check a gateway's stream with `nc -d <ip> <port>`. Without `-d`, an `nc` whose stdin is empty (`< /dev/null`, a background job, an agent's shell) half-closes the connection, the YDWG drops it, and `nc` shows nothing even while the YDWG streams. If the YDWG rejoins but `nc -d 192.168.10.30 1456` stays silent, reboot it: power-cycle it, or send `POST /flash/reboot` from a logged-in web session (the Firmware Update page's only button flashes firmware). On 28 Dec it sent NMEA again only after a reboot.

Last resorts, once a client has lost the network: an ESPHome device's fallback hotspot (`ap_password`) accepts `http://192.168.4.1/wifisave?ssid=<SSID>&psk=<password>`, but the device then runs on DHCP (its address is in the router's client list) until the rebuilt build is installed. The YDWG-02 has no fallback hotspot; only a settings reset (paperclip) gets back in, and it wipes all its settings.

### 4.2 IP / DHCP (match vessel plan)

| Interface | Subnet | DHCP | Notes |
|-----------|--------|------|--------|
| **LAN / Sisu** | `192.168.0.0/24` | On | Gateway typically `192.168.0.1` |
| **SisuIoT** | `192.168.10.0/24` | On | Separate network/VLAN, **not** the same as LAN |

**Static DHCP reservations (GL UI: Clients / Static IP / DHCP):**

| Host | IP | Network |
|------|-----|---------|
| **HA Green** | **192.168.0.20** | Sisu LAN (fixed) |
| **TerraMaster F8 (TNAS)** | **192.168.0.21** | Sisu LAN (fixed) |
| Alternator Port | **192.168.10.41** | SisuIoT (ESPHome + DHCP reservation) |
| Alternator Starboard | **192.168.10.42** | SisuIoT |
| Water Levels | **192.168.10.43** | SisuIoT |
| Freezer controller (Marine Board v1.9, pending) | **192.168.10.44** | SisuIoT — free until fitted (the offline LilyGo still holds the old combined build at this IP) |
| Saloon Display (Waveshare ESP32-S3-Touch-LCD-4.3B) | **192.168.10.45** | SisuIoT — wall-mounted guest display (`saloon_display.yaml`, issue #63); reassigned from the retired T-Camera slot |
| Anchor Tension (spare LilyGo T8/T7) | **192.168.10.46** | Reserved, not yet flashed — load cell in transit (issue #34) |
| Freezer Display (LilyGo S3 AMOLED) | **192.168.10.47** | SisuIoT — display only. Draws the controller over ESP-NOW, and uses HA when that link is quiet (`freezer_display.yaml`, #221). Not flashed yet |

Plug HA Green and F8 into **GL-BE9300 LAN ports** (or a switch on LAN), **not** WAN.

Agent deploy / human-only router UI steps: **`OPS.md`**.

### 4.3 Firewall — must allow (Sisu boat)

Intent (what must work):

```text
# Humans on Sisu → HA UI
ACCEPT  src 192.168.0.0/24   dst 192.168.0.20   dport 8123  tcp

# HA → all ESPHome devices (API, OTA, web_server if used)  ★ most important
ACCEPT  src 192.168.0.20     dst 192.168.10.0/24

# LAN / F8 / phones → MQTT kernel on HA Green
ACCEPT  src 192.168.0.0/24   dst 192.168.0.20   dport 1883  tcp

# Optional: phones on Sisu → SK / Grafana / Sisu Nav on F8
ACCEPT  src 192.168.0.0/24   dst 192.168.0.21   dport 3000  tcp
ACCEPT  src 192.168.0.0/24   dst 192.168.0.21   dport 3001  tcp
ACCEPT  src 192.168.0.0/24   dst 192.168.0.21   dport 8088  tcp
ACCEPT  src 192.168.0.0/24   dst 192.168.0.21   dport 8443  tcp
ACCEPT  src 192.168.0.0/24   dst 192.168.0.21   dport 8087  tcp

# Optional: IoT → HA
ACCEPT  src 192.168.10.0/24  dst 192.168.0.20

# Guest stays isolated
REJECT  src guest            dst 192.168.0.0/24, 192.168.10.0/24
```

**Forwarding between LAN and IoT must be enabled.**  
Default “IoT = internet only, no LAN” templates **break HA**.

#### Step-by-step (GL.iNet GL-BE9300 / Flint 3 admin UI)

UI labels vary slightly by firmware; use the closest match.

**A. Log in**

1. On a phone/laptop on **Sisu** (or Ethernet), open `http://192.168.0.1` (or `http://192.168.8.1` if your LAN gateway differs — check Mac: `route -n get default`).
2. Log in as router admin.

**B. Confirm two networks exist**

1. **Network** / **Wireless** / **Multi-WAN** / **IoT** (wording varies):
   - Main LAN / Wi‑Fi **Sisu** → subnet **`192.168.0.0/24`**
   - Second Wi‑Fi **SisuIoT** → subnet **`192.168.10.0/24`**, **2.4 GHz**
2. If SisuIoT does not exist yet: create a second SSID / guest-like network, assign it **`192.168.10.0/24`**, disable “client isolation” if that checkbox exists.

**C. DHCP reservations (Clients)**

1. **Clients** (or **DHCP** / **Static IP**).
2. Find **Home Assistant Green** (MAC on the box / Ethernet).
3. Reserve / bind IP **`192.168.0.20`**.
4. Later: F8 → **`.21`**; ESPs → **`.41`–`.45`**.

**D. Allow traffic LAN ↔ IoT (critical)**

Do **one** of these, depending on menu:

**Option 1 — Network isolation / IoT firewall (simplest on many GL firmware builds)**

1. Open settings for the **SisuIoT** network (or **Guest / IoT**).
2. Turn **OFF**:
   - “Isolate from LAN” / “Block LAN access” / “Access intranet” = disabled isolation  
   i.e. **allow** IoT devices to talk to LAN **or** allow LAN to talk to IoT.
3. Prefer: **LAN can access IoT** (HA → ESPs). Optional: IoT access LAN.
4. Keep **Guest** fully isolated if you use **Sisu-Guest**.

**Option 2 — Explicit firewall / traffic rules**

1. **Firewall** → **Traffic rules** / **Access control** / **Port forwarding** is *not* what you want — look for **Traffic rules** or **Custom rules**.
2. Add rules (Allow / Accept):

| # | Name | Source | Destination | Ports | Proto | Action |
|---|------|--------|-------------|-------|-------|--------|
| 1 | LAN to HA UI | `192.168.0.0/24` | `192.168.0.20` | 8123 | TCP | Accept |
| 2 | HA to IoT | `192.168.0.20` | `192.168.10.0/24` | all | any | Accept |
| 3 | LAN to MQTT kernel | `192.168.0.0/24` | `192.168.0.20` | 1883 | TCP | Accept |
| 4 | LAN to SK (opt) | `192.168.0.0/24` | `192.168.0.21` | 3000 | TCP | Accept |
| 5 | LAN to Sisu Nav | `192.168.0.0/24` | `192.168.0.21` | 8088, 8443, 8087 | TCP | Accept |

3. Save / Apply. Reboot router only if it asks.

**E. What success looks like**

From Mac on **Sisu** (`192.168.0.x`):

```bash
curl -sS -o /dev/null -w "%{http_code}\n" http://192.168.0.20:8123/
# After an ESP is online on IoT:
ping -c 2 192.168.10.41    # or .45 saloon display — may be blocked (ICMP); API still OK
# From HA SSH (agent):
./scripts/ha-ssh.sh 'ping -c 2 192.168.10.45'
```

If HA cannot ping/connect to `192.168.10.x`, rule **#2** (or isolation off) is still wrong.

**F. Do not**

- Use “IoT = internet only” templates  
- Enable AP/client isolation on SisuIoT  
- Port-forward 8123/1883 to the public internet

### 4.4 What NOT to do on GL-BE9300

| Avoid | Why |
|-------|-----|
| Put HA Green only on SisuIoT (`192.168.10.x`) | Phones on Sisu need extra hops; worse UX |
| Client isolation on SisuIoT | Can block HA↔ESP even with “routing” |
| Guest-style IoT (WAN only, no LAN) | ESPHome integration fails |
| Expose 8123 / 1883 / 3000 to WAN | Security risk; use VPN if remote access needed |
| Rely on mDNS across `.0` and `.10` | Often fails cross-subnet — use static IPs in HA |

### 4.5 GL-BE9300 verification checklist

After config, from a phone on **Sisu** (`192.168.0.x`):

- [ ] Open `http://192.168.0.20:8123` (HA) — loads  
- [ ] HA → Settings → Devices: ESP nodes **online** (not unavailable)  
- [ ] From HA (or a laptop on Sisu), ping `192.168.10.41` (etc.) if ICMP allowed  
- [ ] HA MQTT connected to `192.168.0.20` (`core_mosquitto` + `logins:`)  
- [ ] Optional: `http://192.168.0.21:3000` Signal K from Sisu  

From an ESP on SisuIoT:

- [ ] IP in `192.168.10.0/24`  
- [ ] Can reach gateway / NTP  
- [ ] OTA from HA works  

### 4.6 Advanced (VLAN note)

If SisuIoT is implemented as a **VLAN** on Flint 3 (common), firewall **zones** must still forward **LAN → IoT** for HA and **LAN → LAN** for F8. Stock “IoT network” wizards sometimes default to **internet-only**; **change that** for Sisu. Prefer GUI zones first; SSH/UCI only if GUI cannot express the allows (see GL.iNet forum guides for GL-BE9300 IoT VLAN — adapt rules to **allow HA**, do not copy “isolate everything”).

**Confirmed at F8 bring-up (2026-09-16, #6):** the Zones/Forwardings (`lan⇒iot: accept`) and Traffic Rules tabs both already looked correct, yet F8 specifically got `EHOSTUNREACH` to `192.168.10.x` while HA Green (same LAN/zone) reached it fine — power-cycling the YDWG/DataHub cleared it, pointing at a stale router-side ARP/forwarding entry rather than a zone/rule misconfiguration. If this recurs: check GUI zones/rules first as this note says, but don't assume a config problem before trying a device power-cycle — L2/ARP staleness on a specific host's path is a real, distinct failure mode from a firewall policy gap.

---

## 4b. Host placement (recap)

| Host | IP | Network |
|------|-----|---------|
| **HA Green** | **192.168.0.20** | Sisu LAN Ethernet |
| **TerraMaster F8** | **192.168.0.21** | Sisu LAN Ethernet |
| Alt Port / Stbd / Levels / Freezer / Freezer display | **192.168.10.41 / .42 / .43 / .44 / .47** | SisuIoT |

**Do not** put HA on `192.168.10.x` if the goal is “phone on Sisu → HA without switching.”

---

## 4. Host roles

### 4.1 Home Assistant Green

| Item | Spec |
|------|------|
| Link | **Ethernet** to router (no onboard Wi‑Fi) |
| Runs | Home Assistant Core, ESPHome integration, automations |
| Does **not** need | Wi‑Fi secrets for itself |
| Access | `http://<ha-ip>:8123` from **Sisu** (and LAN) |

Green runs HA + the **MQTT kernel** (Mosquitto + ingest). Heavy history (SK / Influx / Grafana) runs on F8.

### 4.2 TerraMaster F8 SSD Plus

| Item | Spec |
|------|------|
| Link | **Ethernet** (use **10 GbE** if switch supports it; 1 GbE fine for SK) |
| CPU/RAM | Sufficient for Docker: SK + Grafana + Influx + backups |
| Runs (recommended) | **Signal K**, **Grafana + time-series DB**, optional git/backup shares (MQTT kernel stays on Green) |
| Storage | SSD array for Docker volumes, HA snapshots, long-term metrics |

**Commissioned and live (2026-09-16, #6)** — see `OPS.md` §7 for the full stack detail, bring-up gotchas, and NMEA connectivity notes.

**Signal K host network:** Ethernet on F8 — **not** “only on SisuIoT Wi‑Fi.”

### 4.3 ESP32 nodes

| Node | SSID | Also |
|------|------|------|
| Alternator Port / Starboard | **SisuIoT** | SeaTalkNG / NMEA 2000 (planned / partial) |
| Water levels | **SisuIoT** | — |
| Freezer (Marine Board controller + LilyGo display) | **SisuIoT** | AMOLED touch UI on the LilyGo over ESP-NOW (HA is a client on the boat); Flash button on the Marine Board |

Each may run `web_server` with **`local: true`** for bench/debug only. Primary UI = **HA on Sisu**.

---

## 5. Data paths

| Path | Flow | Notes |
|------|------|--------|
| Control / live state | ESP ↔ **HA API** | Primary; works if §3.1 routing is correct |
| Marine model | HA automations → **MQTT (Green)** → **Signal K (F8 / Mac)** | KIP, SK consumers |
| Helm gauges (Veratron) | Prefer **NMEA 2000** PGNs | Not browser-on-SisuIoT |
| Trending | HA / SK / MQTT → **Influx or Prometheus** → **Grafana (F8)** | §8 |
| Field safety (alts) | Local ESP PID | Independent of Wi‑Fi |

---

## 6. Secrets (one boat file)

**One** `homeassistant/secrets.yaml` (ESPHome symlink). HA Green does not use Wi‑Fi secrets.

Live file: **`homeassistant/secrets.yaml`** (gitignored). Template: **`secrets.yaml.example`**.

| Key | Vessel value | Consumers |
|-----|--------------|-----------|
| `wifi_ssid` | **SisuIoT** | All ESPHome (`!secret wifi_ssid`) |
| `wifi_password` | (vessel IoT password) | All ESP32s |
| `sisu_wifi_ssid` / `ha_wifi_ssid` | **Sisu** | Wi‑Fi 7 phones/laptops (not ESP YAML) |
| `sisu_wifi_password` / `ha_wifi_password` | (vessel main password) | Docs / rare non-ESP clients |
| `ap_password` | ESP fallback AP | ESPHome `ap:` |
| `ota_password` | OTA | ESPHome OTA |
| `mqtt_broker` | HA Green `192.168.0.20` | Kernel Mosquitto |

ESP YAML uses **only** SisuIoT via `wifi_*`. One secrets file for HA + ESPHome (symlink).  
F8 Docker/TOS may have separate service env files for MQTT users — not Wi‑Fi passwords.

---

## 7. Helm displays (Veratron OL43 and similar)

### 7.1 Intent

Replace faded **Yanmar** RPM/engine gauges and **Kus** fuel level instruments with **high-nits waterproof** glass such as **Veratron OL43** (or same class) at the helm.

### 7.2 How these displays usually get data

| Source | Fit for OL43-class |
|--------|---------------------|
| **NMEA 2000** | **Primary** — engine RPM, temps, fuel level PGNs, etc. |
| Signal K / browser | Not a substitute for a sunlight-readable marine gauge |
| ESPHome web UI | Not for helm; debug only |
| HA dashboard on a tablet | Possible secondary, not a drop-in gauge replacement |

So helm glass is an **N2K consumer**, not an SisuIoT Wi‑Fi client.

### 7.3 Data sources for gauges

| Gauge need | Preferred source today | Future on Sisu stack |
|------------|------------------------|----------------------|
| Engine RPM / temps / alarms | Yanmar via **Yacht Devices** (or similar) → N2K | Marine Board CAN gateway (later) |
| Fuel level (Kus replacement) | N2K fluid level PGN from sender/gateway | Levels/fuel on Marine Board → HA → MQTT → SK **and/or** N2K PGN TX when ready |
| House / alt electrical | Victron / alts → HA/SK; optional N2K DC PGNs later | `electrical.batteries.house.*`, alternators |

### 7.4 Architecture note

```text
Yanmar / senders / gateways ──N2K──► Veratron OL43 (helm)
                              │
                              ├──► Raymarine MFD
                              └──► (optional) SK via gateway on F8 USB-CAN

Sisu Marine Board alts ──Wi‑Fi──► HA ──MQTT──► SK (F8)
                      └──N2K TX (future)──► same backbone as OL43
```

Until Marine Board transmits standard PGNs, **keep Yacht Devices (or equivalent)** for engine-critical N2K so OL43 stays reliable.

### 7.5 Practical checklist for OL43

1. Confirm **N2K LEN**, drop cables, termination, power.  
2. Map **engine instance** (port = 0, stbd = 1) to match `naming.md`.  
3. Map **fuel tank instance** to Kus replacement senders / PGN 127505.  
4. Daylight: high-nits marine glass; mount IP rating per product.  
5. Do not depend on phone-on-Sisu for primary conning gauges.

---

## 8. Time-series & trending (Docker on F8)

**Live (F8 `192.168.0.21`, #6):** the HA → InfluxDB → Grafana pipeline is on the F8, not the Mac. `homeassistant/packages/trending_influxdb.yaml` (HA's `influxdb:` integration) writes alternators, engines, NMEA wind/nav, Victron battery+solar, tanks and watermaker into one InfluxDB measurement per entity_id (bucket `Sisu`); `homeassistant/grafana-provisioning/` (datasource + dashboards, file-provisioned) reads it back. Details + gotchas: `OPS.md` §7.

### 8.1 Goal

Long-term graphs: house voltage by location, alt current, tank levels, temps, charge stage — for drop/corrosion analysis and charge behaviour (Victron tail current). Also wind speed/angle, boat speed (SOG), and engine RPM trended together for polar-curve-style correlation (true wind/polar math needs TWS/TWA + heading, not computed yet — raw apparent-wind + SOG + RPM trend is what's live today).

### 8.2 Recommended stack (2026)

| Role | Recommendation | Why |
|------|-----------------|-----|
| **Dashboards** | **Grafana** | Best marine/ops UI, alerts, multi-source |
| **Metrics DB (HA-centric)** | **InfluxDB 2.x** (or **InfluxDB 3** if you standardize new) | First-class HA Influx integration; simple for entity history |
| **Metrics DB (ops/Prometheus style)** | **Prometheus** + **Grafana** | Pull metrics; great if you add node_exporter on F8 |
| **HA short history** | HA recorder (default/SQLite or MariaDB on F8 share) | Days–weeks; not multi-year at high res |
| **Long-term / downsample** | Influx retention + continuous queries / Prometheus recording rules | Keep SSDs healthy |

**Default Sisu choice:**

```text
HA Green  ──(Influx integration)──►  InfluxDB (Docker on F8)
MQTT / SK ──(telegraf or SK plugins)──►  InfluxDB
                                   └──►  Grafana (Docker on F8)
```

**Grafana is the right dashboard layer.** Pair it with a real TSDB; do not use Grafana alone as storage.

### 8.3 Alternatives (when to pick them)

| Stack | Use when |
|-------|----------|
| **Grafana + InfluxDB** | **Default** — HA entities, easy start |
| **Grafana + Prometheus + Loki** | You want host logs + metrics, more “SRE” style |
| **Grafana + VictoriaMetrics** | Heavier metric volume, Prometheus-compatible, efficient |
| **Grafana + TimescaleDB (Postgres)** | Strong SQL + relational joins; more ops care |
| **Home Assistant History / Statistic graphs only** | Short term only; weak for multi-year house-voltage compare |
| **Signal K chart plugins only** | Fine for underway; weaker for long electrical forensics |

### 8.4 What's actually stored (live, not examples)

Full entity list is derivable — grep `homeassistant/packages/trending_influxdb.yaml`'s `include`/`exclude` globs, or `homeassistant/grafana-provisioning/dashboards/*.json` for what's actually plotted. Summary:

| Series | Source | Use |
|--------|--------|-----|
| Alternator current/voltage/power/temp/field-duty/charge-stage, port+stbd | Marine Board (ESP) → HA | Charge behaviour, BMS tail, wiring drop |
| House voltage per engine-room sense point + delta | ESP / HA | Corrosion / drop analysis |
| Battery SoC/voltage/current/power, solar power, inverter/AC/DC loads | **Victron Color Control/Cerbo GX** direct MQTT (`packages/victron_gx.yaml`, issue #27) → HA | Solar **is** live today — see `energy_victron_stubs.yaml` for what's still a stub (cell voltages, daily yield) |
| Engine RPM/coolant/oil/boost/fuel/hours, port+stbd | Signal K REST (`signalk_engines.py`, issue #25) → HA | Helm history; needs the SK engine bridge online to populate |
| Boat speed (SOG), apparent wind speed/angle, heading, COG, depth | NMEA 0183 (YDWG/DataHub) → HA | Wind/speed/RPM correlation (polar-style); true wind not computed yet |
| Fresh water aft/fwd %, watermaker status/running/flushing/alarm | ESP + Spectra WS → HA | Tank trends, watermaker ops |

Align series names with `.ai_context/naming.md` where possible.

### 8.5 Deployment sketch (F8 Docker)

```text
HA Green 192.168.0.20
└── core_mosquitto     :1883   (kernel; logins: from secrets)

F8 SSD Plus
├── signalk            :3000   (subscribes to Green :1883)
├── influxdb           :8086
├── grafana            :3001
├── sisu-nav-api       :8088   (chart + AIS + windex; Follow me is :8443)
├── tileserver-gl      :8087
└── volumes on SSD pool (retention policies!)
```

HA: Settings → Add-ons/integrations → **InfluxDB** → host = F8 IP.  
Phones on **Sisu**: open `http://<f8-ip>:3001` for Grafana; Sisu Nav `:8088` (Follow me `:8443`); HA still `:8123` on Green.

---

## 9. Vessel IP plan (actual)

| Network | Subnet | Who lives here |
|---------|--------|----------------|
| **Sisu** (Wi‑Fi 7 + Ethernet LAN) | **192.168.0.0/24** | Phones, laptops, **TNAS**, **HA Green** |
| **SisuIoT** (2.4 GHz) | **192.168.10.0/24** | All **ESP32** nodes |

### 9.1 Where to put Home Assistant Green

**Put HA Green on Sisu LAN `192.168.0.20` (Ethernet), same side as TNAS `192.168.0.21` — not on SisuIoT.**

See §2–§4 for full rationale and **GL-BE9300** firewall rules.

### 9.2 Secrets (MQTT broker)

```yaml
mqtt_broker: "192.168.0.20"   # HA Green kernel Mosquitto
```

ESP Wi‑Fi: `wifi_ssid: "SisuIoT"` only.

---

## 10. Failure modes

| Failure | Still works | Degraded |
|---------|-------------|----------|
| SisuIoT AP down | Local alt PID if already running; N2K helm | HA offline entities; OTA |
| HA Green down | ESP local control; N2K gauges | No setpoints UI; no MQTT republish |
| F8 down | HA + ESP live state | No SK/KIP/Grafana/MQTT history |
| Internet down | Full local boat LAN | No cloud; OTA from LAN still OK |

---

## 11. Implementation checklist

### GL-BE9300

- [ ] SSIDs: **Sisu**, **SisuIoT** (2.4 GHz), **Sisu-Guest** (isolated)  
- [ ] LAN `192.168.0.0/24`, IoT `192.168.10.0/24`  
- [ ] Firewall allows in §4.3 (especially **HA → 192.168.10.0/24**)  
- [ ] No SisuIoT client isolation that blocks HA  
- [x] DHCP reservations: HA `.20`, F8 `.21`, ESPs `.41–.44`, lab `.49` — user-confirmed durable post-reboot 2026-08-10 (#5)  
- [ ] HA Green + F8 on **LAN ports**, not WAN  

### Verification & services

- [ ] Phone on **Sisu**: HA UI loads; ESP entities online  
- [ ] HA MQTT → `192.168.0.20` (`core_mosquitto` + `logins:`)  
- [ ] F8 Docker: Signal K + Influx + Grafana (MQTT kernel stays on Green)  
- [ ] ESP secrets: `wifi_ssid: SisuIoT` only  
- [ ] Helm: Veratron OL43 on N2K before removing Yanmar/Kus gauges  

---

## 12. Related files

| File | Content |
|------|---------|
| `Technical Specifications.md` | System roles, firmware, safety |
| `MarineBoard/v2.0/Technical Specs.md` | PCB GPIO / connectors |
| `.ai_context/naming.md` | Entity / SK / N2K names |
| `.ai_context/data_flow.md` | HA ↔ MQTT ↔ SK |
| `homeassistant/secrets.yaml` | Live secrets (not committed) |
| `homeassistant/automations.yaml` | MQTT republish |
