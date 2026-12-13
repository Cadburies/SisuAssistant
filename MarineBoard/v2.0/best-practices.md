# Marine Board best practices

**Scope.** The board-level practices this project holds itself to: what we buy, what we check before a spin, and which document owns each answer.

**Relationship to the other files.** This file is the index. The rules themselves live in [`Documentation/Design-Rules/MarineBoard-Rules.md`](Documentation/Design-Rules/MarineBoard-Rules.md), one rule per heading, each with a reason and a named source. Where that file covers a topic, this file points at the section and does not restate it. Where it does not, the gap is added there, not here.

## 1. Parts we do not fit, and why

The consumer-electronics "never use" lists in `Documentation/Design-Rules/` are written for a product sold to strangers: pouch cells, 2G modems, uncertified mains supplies, AMOLED panels, Micro-USB. Most of it does not describe a private vessel controller.

What does survive translation to this board is narrower, and all three are now rules:

| Topic | Rule | Section |
| --- | --- | --- |
| Ceramic dielectric | X7R/X5R for bypass and bulk, C0G/NP0 for frequency-setting values. No Y5V, no Z5U | 3.5b, with the bias curve in 3.2 |
| Switching inductor | Shielded or semi-shielded, Isat above the regulator's peak limit plus ripple | 3.5c |
| Tantalum | Half rated voltage, a third on a surge-exposed rail, series resistance for inrush, or a polymer part | 3.5a |
| Linear regulator doing a big drop | Not on this board; see the dissipation arithmetic | 3.4 |

Parts confirmed absent from the current design and kept out on purpose: AMS1117-class LDOs, LM2596-class low-frequency bucks, ATmega-class MCUs, ESP8266, DHT sensors, HC-05/HC-06, Micro-USB, barrel jacks, photoresistors, bare pouch cells. The two bucks fitted are a TPS5430 and a SY8089, both switching, both with a shielded inductor and a published layout.

## 2. Before a spin

Checklist the rules already answer, in the order the schematic is built. Each line names the section that owns the answer, so the check is the document, not memory.

- Inlet: reverse polarity is a circuit, the board fuse coordinates with the vessel fuse, the TVS is a pulse clamp and not a regulator, inrush is sized on the input capacitor (2.1 to 2.4).
- Conversion: the switcher is copied from its datasheet including layout, the ceramic is derated on its own bias curve, the inductor is shielded and its saturation is checked (3.1 to 3.5c).
- Controllers: the 3V3 pin has no headroom, EN does not float, straps are GPIO0/3/45/46, ADC1 for measurements, the antenna keep-out is the radio (5.1 to 5.11).
- Pins that leave the board: system ESD on every touched conductor, one set of I²C pull-ups, level translation to the pin's VIH, flyback at the coil, connectors keyed and retained (6.1 to 6.5).
- Parts and supply: surface mount by default, authorized source, read the lifecycle line, a sensor is its datasheet (7.1 to 7.3).
- Not on this board: mains, a custom radio, a lithium pack, a phone display panel, Qi, USB 3 (8).

## 3. What this project does differently, and why

Three decisions that a generic checklist would get wrong here:

**A connector a person can touch gets system ESD, not the module's HBM rating.** The module's ±2000 V is factory HBM and CDM. A finger at a terminal block is IEC 61000-4-2. Different network, different current. Section 6.1.

**The daughter boards carry the load current, not the motherboard.** Field PWM, the relay contact and the watermaker outputs have their own fused 12 V terminal on the daughter. The motherboard inlet `+12V BAT` is `BAT_15V_5A` (unfused to F1); after F1 the copper is `VIN_15V_2A`. Field 10 A classes live on the alternator daughter, 15 A classes on the watermaker daughter (`motherboard.kicad_pro` / each daughter's `.kicad_pro`, #280).

**Board to board is a ribbon, not a stacked header.** The fuse holders sit inside the stack rectangle; a fixed-height header would foul them. The contract is [`daughter-interface.md`](daughter-interface.md), and both ends use the same footprint and pad grid.

## 4. Sources

Every rule above cites a manufacturer document, a standard, or a datasheet in `MarineBoard-Rules.md` section *Documents*. The note files in `Documentation/Design-Rules/` are prompts and are not cited. A claim that cannot be traced to one of the named documents is not a rule yet.
