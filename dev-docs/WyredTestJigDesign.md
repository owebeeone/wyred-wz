# Test jig for the ESP32-C5 and ESP32-S31 boards: design

*27 December 2026, sixth version: corrected after four rounds of review, and passed in the fifth
([consistency 1](./WyredTestJigDesign-ReviewConsistency.md), [2](./WyredTestJigDesign-ReviewConsistency-2.md),
[3](./WyredTestJigDesign-ReviewConsistency-3.md);
[safety 1](./WyredTestJigDesign-ReviewSafety.md), [2](./WyredTestJigDesign-ReviewSafety-2.md),
[3](./WyredTestJigDesign-ReviewSafety-3.md), [4](./WyredTestJigDesign-ReviewSafety-4.md), [5](./WyredTestJigDesign-ReviewSafety-5.md); what was done:
[1](./WyredTestJigDesign-RemPlan.md), [2](./WyredTestJigDesign-RemPlan-2.md),
[3](./WyredTestJigDesign-RemPlan-3.md), [4](./WyredTestJigDesign-RemPlan-4.md)).*

**Status: accepted by review as a draft design; the owner agreed to all four choices in section 11 on 27 December 2026.** Safety gave GO to this text (sha256
`40020279…adb82cc43`, before this status and the decisions in section 11 were written). Consistency gave GO to the fourth version (`525b53de…def06117`); the safety reviewer
checked the consistency of everything changed since. Four small points from round 5 (P3-10 to
P3-13) are open, to be settled before the circuit is drawn. The jig is not built. The two registration
holes of section 3 are in both ESP32 boards. Covers requirements R20, R23 and R31 of
[WyredRequirements.md](./WyredRequirements.md); the boards and their pads are in
[WyredEspBoardsResult.md](./WyredEspBoardsResult.md).

## 1. What was asked

| # | Asked for (27 December 2026) | Section |
|---|---|---|
| A1 | A jig board with pogo pins that match the test pads of the boards | 4, 5 |
| A2 | The jig is larger than the boards, and takes a bracket designed in AnchorSCAD, for easy orientation | 4, 8 |
| A3 | Registration for holes, and alignment of the USB-C connector | 3, 8 |
| A4 | The jig has a microcontroller that is the tester, and it is an ESP32 | 5 |
| A5 | It measures the 5 V and 3.3 V rails to ±1% | 6 |
| A6 | A set of LEDs, and perhaps an LCD of 1 to 2 inches, show the status | 5 |
| A7 | Operation will be automated, by Wi-Fi and a robot | 7 |

Everything else in this document is a choice made to meet these. The larger choices are in section 11.

**In words:** a board is laid in the jig, parts up. Two steel pins enter its two holes. A clamp presses it
onto 18 spring pins. The jig powers, programs and tests it, and shows and reports the result.

**Scope.** New: the jig board's wyred source, the bracket's AnchorSCAD source, part records, and the
tester's firmware. Reference only: AnchorSCAD, Espressif's libraries. Out of scope: the robot itself.

## 2. The board under test

Measured on the current layouts. x and y in mm from the corner at the left of the USB socket, seen from the
top.

| Feature | C5 | S31 |
|---|---|---|
| Outline | 25.4 x 48 | 25.4 x 56 |
| Test pads, 1.5 mm across | 18, x 7.9 to 17.5, y 14.0 to 29.2 | the same places |
| Registration holes, 2.1 mm, no copper within 0.5 mm | (5.2, 2.2), (20.2, 2.2) | the same places |
| USB socket shell | 8.94 wide, 3.31 high, middle at x 12.7, 0.3 past the edge | the same |
| Headers, on the back | plastic 2.54 high, pins end 8.54 below the board | the same, longer |
| Module's metal can | y 27.5 to 47.2, top 3.3 above the board | y 37.6 to 55.2, top 3.1 |
| Antenna past the far edge | 6.5 | 6 |

The back is bare apart from the test pads, the two headers and the four legs of the USB shell. The headers
are assumed to be soldered on before the test.

## 3. How it lines up

| Feature | Job | Play |
|---|---|---|
| Two 2.0 mm steel dowel pins with tapered tips, in the 2.1 mm holes | **Set the position.** Nothing else does | 0.05 mm all round |
| Funnel around the USB socket's shell | Keeps the plug's path straight | 0.4 mm a side |
| Side walls with a sloped lead-in | Catch a board that is set down up to 2 mm off | 0.3 mm a side below the slope |

- **The dowels stand in circuit boards, not in plastic.** They pass through two boards, the jig board and
  a guide board above it, which keeps them upright. A factory drills these holes in the same step as those
  for the spring pins, so the accuracy of the print does not matter.
- **The order of contact, as a board goes down.** Each guide acts before the next part can be harmed:

| Height of the board above its seat | What it meets |
|---|---|
| 12 to 9 mm | The slope of the walls brings it to within 0.3 mm |
| 8.5 mm | The header pins enter their slots, 1.4 mm clear on each side |
| 3.5 mm | The dowels enter their holes |
| 2.5 mm | The header plastic enters the slots, 0.48 mm clear on each side |
| 1.8 mm | The spring pins touch. **An unclamped board rests here** |
| 0 | The clamp has pressed it onto the guide board |

- **Turned round,** a board has no holes over the dowels. It stays 3.5 mm up at that end, and lies tilted. A height
  feeler near that end reads more than 2.6 mm, and the board is rejected before the clamp moves (section 7).
- **Upside down, the holes do fit,** because they lie symmetrically about the middle. Sensors reject such a
  board too: its header pins are not in the slots.

**Is it accurate enough?** The farthest pad is 27 mm from the holes, so twist counts most there. The
spring pin's tip must land on the pad, whose radius is 0.75 mm.

| Error at the farthest pad | mm |
|---|---|
| Worst case of all play, in both holes of the board and in the guide board | 0.56 |
| Simulated, half of all boards below | 0.13 |
| Simulated, 999 of 1,000 boards below | 0.43 |

The simulation, of 100,000 boards, uses: board holes 2.05 to 2.15 mm, dowels 1.997 mm, their holes in the
guide board 1.98 to 2.08 mm, with that play enlarged 1.6 times by tilt, and normal errors of 0.04 mm for the
drilling of each board and 0.07 mm for lean of the spring pin. The last three are estimates.

## 4. The stack

```text
      clamp pad               clamp pad
          v                       v
        [USB]=====================[ module can ]==    board under test, 1.6 mm
  ======+   +===^===^===^===^============+   +====    guide board, 1.6 mm: the shelf
        |||||   |   |   |   |            |||||        10 mm metal spacers
        header  |   |   |   | spring pins
        pins    |   |   |   |                         3.1 mm free
  ==============+===+===+===+=====================    jig board, 1.6 mm
     [foot]                                [foot]
```

- **The guide board is the shelf.** It is a second circuit board. The bare back of the board under test lies flat on
  it. The headers, plastic and pins, hang through two slots 3.5 mm wide. It has a hole for each spring pin,
  dowel and leg of the USB shell, and carries the two height feelers. In front of the socket it has a notch 16 mm
  wide that starts at the socket's edge, because the plug and its funnel reach below the top of the shelf. About 1.5 mm of board is left between the notch and the
  dowel holes; it is inspected for cracks and wear with the spring pins.
- **Heights do not depend on plastic.** 10 mm spacers + 1.6 mm guide board put the board's back 11.6 mm above the
  jig board. A common 16.5 mm spring pin, with 1.5 mm of tail below the jig board, rests 13.4 mm above it. It is
  therefore pressed in by 1.8 mm, of the 2.7 mm it has.
- **Two plain spring plungers** at (7.9, 40) and (17.5, 40) stand as high as the spring pins, on the bare back of both
  boards. Their tips are of plastic, because on the S31 one stands close to a track, and they join nothing. Without them a board would tip: the module is heavy, and probably puts the centre of mass beyond the last
  row of pads. With them, an unclamped board lies level.
- **Force:** 18 pins and 2 plungers of about 120 g give 24 N (2.4 kg). Pressed at the USB shell and the can, 38 mm apart, the
  board bends about 0.13 mm.
- **The clamp** presses on the USB shell and on the part of the can that both boards share, y 37.6 to 47.2. Soft
  pads take up the 0.2 mm between the cans. Its force is limited to 40 N.

The numbers follow from the length of the spring pin and are kept in one place in the source.

## 5. The jig board

About **110 x 100 mm**, four layers, parts on top and outside the guide board.

- **Spring pins:** 18, at the same x and y as the pads. The board lies face up above the jig, so the pattern
  is **not** mirrored. The positions come from `radio_board.py` and are not typed again. A test compares
  the finished boards pin by pin, both place and signal.
- **Holes:** four M3 in the corners for feet, four M3 for the bracket and guide board. One of these is out of
  line, so that the bracket cannot be mounted turned round.

**The tester is an ESP32-S3-WROOM-1.** The S3 can be a USB host, so it can program a board through D+ and D-
as a PC would. Espressif's [esp-serial-flasher](https://components.espressif.com/components/espressif/esp-serial-flasher)
2.2.0 lists both the C5 and the S31 as boards it can program, by USB and by serial, and has an
[example with an S3 as the host](https://components.espressif.com/components/espressif/esp-serial-flasher/examples/esp32_usb_cdc_acm_example).
wyred already has an ESP32-S3 core, but it was never checked against a datasheet; that comes first.

| Block | Does | New in wyred? |
|---|---|---|
| ESP32-S3-WROOM-1, 16 MB flash, 8 MB PSRAM | Runs the tests; holds the programs for the boards; Wi-Fi | Core exists, unchecked |
| 5 V input by USB-C, 3 A supply; TLV62569 regulator | Supplies the jig and the board under test | No |
| **Two switched feeds,** VBUS pad and plug, default off. Each has a limit of 100 mA or 1 A and blocks reverse current. [TPS2553](https://www.ti.com/product/TPS2553) is a candidate: 75 mA to 1.7 A, set by a resistor. That it also blocks while switched off must be confirmed | Supply the board under test. Gates make it impossible to have both on | Yes |
| **Hardware interlock** | Cuts both feeds when a clamp sensor opens or the emergency stop acts, without software | Yes |
| ADS1115 converter, three dividers of 10 kΩ and 5 kΩ | Measures VBUS, 5V, 3V3 and the sense ground (section 6) | Yes |
| INA226 with a 50 mΩ resistor, before the feeds | Measures the current of the board under test, up to 1.6 A | Yes |
| Test source, 0.2 V behind 1 kΩ or 100 Ω, switched to one line at a time; or 100 Ω to ground, to discharge the line | Finds open contacts and shorts before power | Yes |
| Voltage reference, 4.096 V, 0.1% | Checks the converter and dividers before every board (section 6) | Yes |
| **Three changeover relays,** one in each measuring line | Join the line either to its spring pin or to the reference. The contact leaves one before it touches the other, so **the reference can never reach a pin,** whatever the program does. The contacts must suit 0.3 mA | Yes |
| Two linear Hall sensors, one per height feeler, on two inputs of the S3's own converter | Read a magnet on the feeler (section 7) | Yes |
| Switched 3.3 kΩ load on the 5V and the 3V3 line | Finds a bad contact of the measuring pins | Small |
| USB switch, default disconnected | Joins the S3's USB to the pads, to the moving plug, or to nothing | Yes |
| EN and BOOT transistors | Pull these pins low; never drive them high | Small |
| 330 Ω and a surge diode in each other signal line | Protects both sides | No |
| Two 16-line port expanders on I²C | LEDs, sensors, JTAG lines: the S3 has too few pins for everything | Yes |
| LCD, 1.54 inch, 240 x 240, SPI | State, step, serial number, reason of a failure or refusal | Yes |
| LEDs: power, busy, **pass**, **fail**, fault | Readable by a person across the room or by a camera | No |
| Buttons: **Start,** **Clear,** and the switch for the mode | Work without a network | No |
| Connectors: sensors, clamp and plug drive, robot (section 7), serial port of the tester | | Partly |

- The S3 has one USB port, and it is used as the host. The tester's own program is therefore loaded by its
  serial connector the first time, and by Wi-Fi later.
- The jig drives nothing into a board that has no power, except the test source of step 1: 0.2 V and at most 2 mA.
- The relays rest at the spring pins. The test source, the switched load, the divider and the converter are on the common side of
  the relay, so every contact check includes the relay's own contact. Surge diodes are at the spring pins.
- While EN is low, all signal lines are inputs. Some of the pads are read by the chip at start-up.
- **The jig never burns an eFuse.** The flasher library can; that function is left out of the program.
- Pass and fail LEDs are at different places, not one two-colour LED.
- The clamp and plug drives have their own supply, which the emergency stop cuts.
- **Static electricity:** the jig's ground, the spacers and the gripper are earthed. Surfaces that touch a board
  are of dissipative plastic. VBUS, 5V and 3V3 have surge diodes too.

## 6. Measuring the rails to ±1%

The converter inside an ESP32 is not good enough for this, so the ADS1115 does it.

**What is measured.** Three rails: VBUS (5 V from the socket), "5V" on the header, and 3V3. "5V" comes after a
diode, so a good board reads about 4.7 V there. ±1% is the accuracy of the measurement. The limits for a
good board are separate, and wider. They are narrowed by the measurement error: 3V3 must be ±5% by the
circuit's source, 3.14 to 3.47 V, so the jig accepts 3.16 to 3.44 V.

**Where the error would come from.** At 0.5 A a spring pin of 50 to 100 mΩ loses 25 to 50 mV, which is 0.5 to
1.0% of 5 V. So a pin that carries the supply cannot measure it:

- **Ground.** All current returns through one GND pin. The other is the sense ground, and carries next to nothing:
  the dividers return to the jig's ground, not to it. The converter measures its voltage as a fourth input,
  and the program subtracts it. A dirty sense pin therefore does not shift the zero.
- **5V and 3V3 pins** carry only their divider, 0.3 mA, while the board has power.
- **VBUS** has one pad. When the plug supplies the board, the pad only measures. When the pad supplies it, the
  reading is valid only with EN held low and less than 10 mA flowing.

| Rail | Step 2: pad supplies, EN low | Step 6: pad supplies, radio on full | Step 8: plug supplies, radio on full |
|---|---|---|---|
| VBUS | **valid,** 0.8% | *indicative only* | **valid,** 0.6% |
| 5V | **valid,** 0.6% | **valid,** 0.6% | **valid,** 0.6% |
| 3V3 | **valid,** 0.6% | **valid,** 0.6% | **valid,** 0.6% |

Every stored reading carries this mark, its supply path and the current. If step 8 is skipped (section 7), VBUS
under load is stored as "not measured", and only the reading of step 2 counts.

| Error, worst case, 15 to 35 °C | 3.3 V | 5 V |
|---|---|---|
| ADS1115 gain, and its drift | 0.19% | 0.19% |
| Divider, 10 kΩ and 5 kΩ, 0.1%, 25 ppm/°C | 0.17% | 0.17% |
| Divider loaded by the converter's input, 4.9 MΩ | 0.07% | 0.07% |
| A dirty measuring pin of 10 Ω | 0.07% | 0.07% |
| Offset of both readings, and the subtraction | 0.03% | 0.02% |
| Ageing | 0.05% | 0.05% |
| **All added up** | **0.57%** | **0.56%** |

VBUS in step 2 has no divider contact error, but up to 10 mA through a supply pin of at most 1.7 Ω, which adds
0.34%: 0.83% in all.

The converter's figures are from [TI's datasheet](https://www.ti.com/document-viewer/lit/html/SBAS444E/GUID-880CCC45-BFA3-49B2-A53A-FA4605A33931)
at its ±2.048 V range; dividing by 3 keeps every rail inside it. The current's figures are from the
[INA226 datasheet](https://www.ti.com/lit/gpn/INA226): 0.1%.

**The contacts that measure and supply are checked on every board.** What a check cannot tell apart, the result says:

| Contact | Check | Limit |
|---|---|---|
| Both GND pins | Step 1, first: test source through one and back by the other | 10 Ω together |
| 5V and 3V3 **open** | Step 1: discharge, then 0.2 V through 1 kΩ, and read after 3 ms. The board's capacitors hold a joined line down; an open pin jumps up at once | Share of the 0.19 V that an open line reads: 5V below 55%, 3V3 below 25% |
| GND supply pin | Step 6: sense ground voltage / current | 0.2 Ω |
| 5V **worn** | Step 5: switch the 3.3 kΩ load on and off, and average 16 readings of each | falls by 7 mV at most, 5 Ω |
| 3V3 **worn** | The same | falls by 5 mV at most, 5 Ω |
| VBUS **open** | Step 2: feed on, but almost no current, and 0 V on 5V although its contact is proven | See below |
| VBUS **worn** | Step 6: VBUS minus 5V must stay below the diode's largest drop + 0.1 V. That bounds the pin at about 1.7 Ω | 1.7 Ω |

| Line | Capacitors on the board | After 3 ms, joined | After 3 ms, open |
|---|---|---|---|
| 5V | 10 µF | 27% (47% if they have lost half) | 100% |
| 3V3 | 44 µF | 7% | 100% |

A line with a short reads below 3% here and goes on to the test for shorts. A pin of 1 kΩ, from flux for example, reads about 59%
on 5V and 53% on 3V3, and is found on both. The two limits are set anew from the first boards. A rail that is too low in step 2, but not
0 V, is reported as "contact or board", since a smaller resistance is only found in step 5.

**VBUS has no capacitor on these boards,** so an open VBUS pin and a missing feed diode look the same from the pads. Where the
plug can be used, step 2 then goes on with step 2a, by the plug: if 5V appears, the pin is bad, else the diode. Where it
cannot, the reason is `VBUS contact or diode`. In the same way a missing 10 µF capacitor reads as an open 5V pin.

**The 12 signal pins** have no check of their own. A failure in steps 3 to 5 names the pin and says "contact or board".

**A contact failure is not a verdict on the board.** The run ends as `fail` with the reason `contact` and `board judged: no`;
the board is to be lifted out and tested again. **The robot's program must read this field,** or good boards land in the fail tray. **After three runs in a row that fail in the same step, or with a contact
reason,** the jig is not ready until it is checked, so a broken pin cannot send a whole batch to the fail tray.

The load is switched in step 5, not in step 2, because of the board's diode. In step 2 only 1 to 3 mA flow, and 1.4 mA more
raises the diode's own voltage by 10 to 30 mV, which would hide the pin. In step 5 the test program runs at a steady
load, radio off, of 50 mA or more:

| Pin | Good contact, 0.1 Ω | Diode or regulator adds | Bad contact, 10 Ω |
|---|---|---|---|
| 5V, 1.4 mA | 0.1 mV | about 1 mV | 14 mV |
| 3V3, 1.0 mA | 0.1 mV | below 1 mV, to be confirmed | 10 mV |

The readings of step 2 count only when these checks have passed.

**Proof.** Three checks, each for what it can judge:

| Check | When | Judges | Refuses to test if |
|---|---|---|---|
| Calibrated meter | When the jig is made, then yearly | The whole measurement, at three voltages. The correction is stored | None is stored, or it is too old |
| **Voltage reference** | Automatically, before every board. The relays take the measuring lines off the spring pins, so a board that arrives meanwhile touches open pins | Converter and dividers. Does not depend on the supply or on a board | A reading has moved by more than 0.3% since the calibration |
| **Golden board** of each type | Every 8 hours of running or 200 boards, and after a restart or update | Contacts, sensors and the whole sequence | It has not passed all steps that this mode performs. A skipped step 8 is written in its result |

The golden board's own limits allow for the supply and for temperature: VBUS 4.75 to 5.25 V; VBUS minus 5V within
0.1 V, and 3V3 within 1%, of the values stored for that board. Its chip's serial number (MAC) is stored with them,
so another board cannot take its place: a `golden` run fails on any other board, and a `production` run fails on a golden one.

**A new jig** gets its values in this order, with the right `maintain`:

1. A bench supply is clipped to test loops at the spring pins, with the calibrated meter. `POST /calibration/measure` makes the
   jig read, at three voltages, and `PUT /calibration` stores the correction. The feelers are read on gauges of 0, 1.8 and 3.2 mm.
   All this is done in the state `service` (section 7). The test loops are outside the nest sensor's view.
2. A chosen board is run with the purpose `enrol`. This needs step 1 but no golden board. It performs all steps and shows
   `enrolled`, never `pass`. The maintainer compares its rails with the meter and confirms it by `PUT /calibration`.
3. A golden run with that board. Now the jig is ready for production of that type.

## 7. Wi-Fi and the robot

**Two modes,** set by a switch at the jig, only in `empty`. `manual` is the default.

- **`robot`** needs a driven clamp. **The hand lever and the robot exclude each other:** the plug must have its own drive,
  or stay withdrawn. Then step 8 is skipped, and the result says "socket: not tested".
- **`manual`:** a person puts the board in, closes the hinged lid and presses Start. In step 8, and in step 2a if it is needed, the LCD asks
  for the lever in, and then back. After the test it shows the verdict and "open the lid". Each request waits 60 s, then the
  run ends in `fault`; opening the lid has no limit.

### Sensors

| Sensor | Sees |
|---|---|
| **Header beams,** two, one along each row of header pins, 6 mm above the jig board | Header pins hang in both slots: the board is the right way up |
| **Nest sensor,** optical, from below | Anything at all above the guide board, up to 20 mm |
| **Height feelers,** two, light plastic plungers against the bare back at (7.9, 9.5) and (17.5, 36), read to 0.2 mm by a magnet and a Hall sensor | Height of the back above the seat, near each end and on each side. "Resting" is 1.0 to 2.6 mm, "seated" below 0.3 mm, "free" above 4.5 mm |
| **Clamp** open, closed | Two switches |
| **Plug** back, in | Two switches |

| Situation | Header beams | Nest | Feelers, near / far | Means |
|---|---|---|---|---|
| No board | none | no | free / free | `empty` |
| No board, lid or clamp closed: the nest sensor sees its pads | none | yes | free / free | `empty`, not ready: "open the lid" |
| No board, a feeler stuck | none | no | not both free | `empty`, not ready: "feeler" |
| Resting on the spring pins, 1.8 mm up | both | yes | resting / resting | `loaded` |
| Clamped | both | yes | seated / seated | may be powered |
| Upside down, clamp open | none | yes | any | `fault` |
| Turned round: 3.5 mm up at the dowels, 1.8 mm at y 40 | both | yes | **3.2 mm** / resting | `fault` |
| Tilted, or not on the dowels | any | yes | not both resting | `fault` |
| Clamp opened again: 1.8 mm up | both | yes | resting / resting | board still there, never `empty` |

- The first row that matches counts.
- A wrong reading becomes a `fault` after 2 s. The time runs from the moment "robot clear" closes, or 5 s after the last
  change in `manual`, so a slow gripper or hand does not cause one.
- **Two boards on top of each other** look like one to these sensors. The clamp finds them: it cannot reach its "closed" switch,
  stops at 40 N or after 2 s, and the state is `fault`. No feed is on before "closed" and both feelers "seated".

### Wires to the robot

Both are loops that are closed when it is safe, so a broken wire reads as unsafe. Wi-Fi never replaces them.

- **"Safe to enter", from the jig.** The switches "clamp open" and "plug back", in series, with no software between.
- **"Robot clear", from the robot's controller.** Feeds the supply of the clamp and plug drives. If it opens, they stop.
- **The emergency stop** cuts the drives and both feeds. The drives hold their place without power, and are
  released by hand. Keeping people out of the robot's reach is the task of the cell, not of the jig.

### States

LEDs, LCD and Wi-Fi all show the same state. The state also carries `ready`, for each purpose, with the reasons:
a jig that is not ready blinks its fault LED and says why.

| Reason | Blocks `production` | Blocks `golden` | Way out |
|---|---|---|---|
| Golden board due for this type, or none enrolled | yes | **no,** if one is enrolled | A golden run that passes |
| No valid calibration, or reference check failed | yes | yes | Calibrate; repair |
| No package for this release | yes | yes | Load it |
| No batch set (`manual`) | yes | yes | Set it |
| 500 results waiting, or store faulty | yes | yes | Confirm results; repair |
| Update running | yes | yes | Wait |
| "Robot clear" open (`robot`) | yes | yes | The robot withdraws |
| Lid or clamp closed, no board | yes | yes | Open it |
| A feeler does not read "free" in an empty nest | yes | yes | Free or replace it |
| **Three runs in a row failed in the same step or by contact.** The count survives a restart | yes | **no** | Check the spring pins; then a golden run of that type that passes |

An `enrol` run is blocked by the same reasons as `golden`, except that no golden board need be enrolled. So neither a missing golden
board nor three failed runs can lock a new jig: `enrol` may be repeated until it succeeds, and then the golden run releases
production.

| State | Enters when | Leaves to |
|---|---|---|
| `empty` | No board, plug back | `loaded` |
| `loaded` | Board resting for 1 s, or seated under a closed lid in `manual`. **Every** entry gets the next loading number, also after a `fault`. | `testing` by a start; `empty` if it is taken out |
| `testing` | A start was accepted; in `manual`, with the lid closed | `releasing` or `fault` |
| `releasing` | Test over, feeds off, rails below 0.3 V, plug back, **result stored,** in this order. The verdict is shown. Now the clamp opens | `pass`, `fail` or `enrolled`; `fault` |
| `pass`, `fail`, or `enrolled` after an `enrol` run | Clamp open | `empty` when the board is taken out |
| `fault` | See below | `empty` or `loaded`, whichever the sensors show, by "clear" |
| `service` | Clear held for 3 s at the jig, in `empty`, ready or not. For calibration only. **Feeds and drives are off and stay off,** no run can start, and the board sensors are shown but not judged | `empty`, by Clear at the jig, once the nest is empty and the feelers are free; also after a restart |

One robot cycle: `empty` and "safe to enter" - robot places a board, withdraws, closes "robot clear" - `loaded` -
robot's controller sends the start - `testing`: clamp closes, both feelers read "seated", test runs, plug moves in and
out, result is stored - `releasing`: clamp opens - `pass` or `fail` and "safe to enter" - robot takes the board to that tray - `empty`.

**When something goes wrong,** in any state but `service`, where nothing can move or be fed. In every case the feeds go off first, by hardware where the interlock sees it.

| Event | `empty`, `loaded` | `testing` | `releasing` | `pass`, `fail` | `fault` |
|---|---|---|---|---|---|
| Emergency stop, or "robot clear" opens while a drive moves | `fault` | `fault`, run aborted | `fault`, result kept | `fault`, result kept | stays |
| Clamp or a feeler leaves "closed" or "seated" | no effect | `fault`, run aborted | **expected** | no effect | stays |
| Plug not back | `fault` | allowed in steps 2a and 8 only; else `fault`, run aborted | `fault`, result kept | `fault`, result kept | stays |
| Drive or step exceeds its time | - | `fault`, run aborted | `fault`, result kept; no limit for the lid | - | stays |
| Board taken out | `empty` | `fault`, run aborted | `empty`, result kept | `empty` | stays |
| Board wrong way round, upside down or tilted | `fault` | `fault`, run aborted | after the clamp is open: `fault`, result kept | `fault`, result kept | stays |
| Stop command, or Clear pressed | - | `fault` with the reason "stopped", run aborted | no effect | - | see below |
| Jig loses its power, then restarts | By the sensors: `empty`, else `fault` | `fault`, run aborted | `fault`, result kept | `fault`, result kept | `fault` |
| Wi-Fi lost | `manual` goes on | Run finishes | goes on | Result kept | stays |
| Step 1 reads about 4.1 V: a relay is stuck | - | `fault`, run aborted, reason "relay" | - | - | stays |
| Result cannot be stored | - | `fault`: never `pass` | - | - | stays |

An aborted run is stored as `aborted`, never as `pass`. "Result kept" means that the stored verdict stands. A board whose run
was aborted must be tested again from step 1.

**Clearing a fault.** The feeds are off. "Clear" first brings the plug back and then opens the clamp, so a plug left in does not
prevent it, and then takes the state that the sensors show. Drives move only with "robot clear" closed.
**After an emergency stop, a drive that ran out of time, or a restart, only the Clear button at the jig works,** because a
person may have a hand in it. Other faults can also be cleared over Wi-Fi.

### Interface

HTTPS with JSON. **Only a start begins a test:** the command in `robot` mode, the Start button in `manual`.

**The button uses the batch:** board type and release, set by `PUT /batch`. A new or restarted jig has none, and is not ready
until one is set. The LCD and `GET /state` always show it. A press of Start is a `production` run. Holding it for 3 s
is a `golden` run, for that run only. A maintainer can put `enrol` into the batch, also for one run. After a restart the
network is needed once, to set the batch. In `robot` mode each start names type, release and purpose itself, and the batch
is not used.

| Call | Does | Right |
|---|---|---|
| `GET /state` | State, `ready` and reasons, loading number, run number | run |
| `POST /runs` | Starts. Must give the loading number, the expected board type and release, and `purpose`: `production` (default), `golden`, or `enrol` (right `maintain`) | run |
| `GET`, `PUT /batch` | Type and release for the Start button, and `enrol` for one run. Set only in `empty` | run; `enrol` needs maintain |
| `GET /runs/<n>` | One result | run |
| `GET /runs?confirmed=false` | Results not yet confirmed | run |
| `POST /runs/<n>/confirm` | The server has it; the jig may delete it. Safe to repeat | run |
| `POST /runs/<n>/stop` | Ends a running test as `aborted`; the state becomes `fault` | run |
| `POST /fault/clear` | As the Clear button, where a person at the jig is not required; else 409 | run |
| `GET`, `PUT`, `DELETE /packages/<release>` | A board release's test program, final program and limits | maintain |
| `POST /calibration/measure` | Reads the three lines and the feelers now. Only in `service` | maintain |
| `GET`, `PUT /calibration` | Meter comparison, reference readings, golden boards and their values. Set in `service` or `empty` | maintain |
| `GET`, `PUT /firmware`, `POST /firmware/revert` | The tester's own program | maintain |

| `POST /runs` in | Reply |
|---|---|
| `loaded`, ready for this purpose, right loading number | 201, the run's number |
| Any state, in `manual` | 409, `manual mode` |
| Any other state or time, for a loading that already has a run | 200, **that** run's number. No second test |
| `loaded`, not ready for this purpose | 409 with the reasons |
| `loaded`, a loading number that is not the present one | 409, `wrong loading` |
| Any state but `loaded`, for a loading without a run | 409 with the state |

- **The loading number is what makes a start safe to repeat.** It is never used twice, also after a restart. A reply
  that was lost cannot start a second test, two clients cannot start two, and an old `pass` cannot be taken for
  the board in the jig. To test a board again, lift it out and put it back.
- **Wrong type:** if the chip is not of the expected type, the board fails.
- **Results are kept** in flash until confirmed. At 500 waiting, the jig is not ready until some are confirmed.
- **Every result has** board type, **board release and source stamp,** the chip's own serial number (MAC), run and
  loading number, all readings with their marks, versions and hashes of both programs and the limits, the jig's
  number, version and calibration date, and the time. The release comes with the start, and its package holds
  the source stamp. Which batch of parts a release was built from is a separate record (R31).
- **Time** comes from the network's time server. Without it the result says "time unknown" and gives running time.
- **Silence:** Wi-Fi is off during step 7, for at most 20 s. A client waits 30 s before it reports a lost jig.
- **First day:** Wi-Fi details and certificates are set by the serial connector, the mode by its switch. Then: `PUT /packages/<release>`,
  `PUT /batch`, the three steps for a new jig at the end of section 6, and the first board.
- **Access:** a separate network. Each client has its own certificate, with the right `run`, or `run` and `maintain`.
  No key travels in clear text or is kept in the source.
- **Packages and firmware are signed.** The jig refuses an unsigned or incomplete one, and any while not `empty`. It checks a
  package's hash before each use. The tester keeps two versions of its own program, and returns to the old one if the
  new one does not start. Every update makes the golden boards due.
- **Grip:** a suction cup on the module's can, 12 mm or less, since its smallest side is 15.8 mm; or fingers on
  the long edges, for which the side walls have gaps. The board goes straight down.

## 8. The bracket

Printed, designed in AnchorSCAD, from the anchors of the generated board models, so that a changed board moves
the bracket:

| Feature | Anchor |
|---|---|
| Side walls and gaps for fingers | the board's outline |
| USB funnel, and the rail of the moving plug | `edge` of J1 |
| Clamp pads | Height from `part` U2 and J1, `top`. Place on the can: the middle of the **overlap of both cans,** y 42.4, computed from their outlines and not from U2's middle, which includes the antenna |
| Screw holes | `hole` of the jig board |
| Holes and slots of the guide board | `pad` of TP1 to TP18, `hole`, `part` J3 and J4 |

- **The moving plug.** A USB-C plug on a short slide, in line with the socket. It tests the socket, which no pad
  can do, and supplies the board. It moves only with its feed off. A lever moves it at first, a drive later;
  section 7 says what this means for the robot.
- **For a person:** the clamp is a hinged lid. The lid works the "clamp" switches, and a plug in the robot's connector
  closes the "robot clear" loop. All other conditions are the same.
- The whole jig with each board is one AnchorSCAD model for the viewer. A check fails if any part of the jig
  overlaps a component of either board, with the clamp open or closed. It also compares the jig's
  own parts with each other, moves the plug from back to in, lowers a board that is 2 mm off to confirm the order of
  contact in section 3, and offers a board in all four orientations to compute what each sensor reads.

## 9. The test

"Feed" is where the board gets its 5 V. EN and BOOT are open unless stated.

| # | Step | Feed, limit | Finds |
|---|---|---|---|
| 1 | Ground pair; then 5V and 3V3 for open pins, through 1 kΩ; then VBUS, 5V and 3V3 for shorts, through 100 Ω. Fail below 20 Ω to ground | none | Contacts, shorts |
| 2 | EN held low. Measure the rails and the current | pad, 100 mA | Diode or VBUS contact; regulator; wrong parts |
| 2a | **Only if step 2 finds almost no current and 0 V on 5V, and the plug can be used.** Feed off, plug in, feed by the plug, EN low: is there 5V? Feed off, plug back. Then step 10 | plug, 100 mA | VBUS contact, or diode |
| 3 | Hold BOOT low, release EN; ask the chip who it is. Compare with the expected type | pad, 1 A | Module soldered; right type; serial number |
| 4 | Load the test program by USB through the pads | pad, 1 A | USB lines, flash |
| 5 | Run it: talk by serial; drive A and the four JTAG pads in turn and read them, and the reverse with B; switch the light's pin. At a steady load, check the 5V and 3V3 contacts | pad, 1 A | Serial, pins, the light's signal, contacts |
| 6 | Radio on full: measure 5V and 3V3, the current, and the VBUS and GND contacts | pad, 1 A | Supply under load |
| 7 | Radio: see an access point, signal inside limits; 5 GHz too on the C5 | pad, 1 A | Antenna, radio |
| 8 | Feed off. Plug in, feed on: board appears on USB. Radio on full: measure all rails. Feed off, plug back | plug, 1 A | Socket; VBUS under load |
| 9 | Load the final program and read it back. Restart; it must report its version and type by serial | pad, 1 A | The board as shipped |
| 10 | Feed off, store the result; then `releasing` | none | Traceability (R31) |

- **Step 1.** 0.2 V is too little to wake a chip. A 20 Ω short reads 33 mV and an open rail about 0.2 V. Good boards will show
  how high they read; the limit is then moved up. Through 100 Ω the capacitors charge in some 10 ms,
  so the reading waits 50 ms. A reading near 4.1 V means that a relay is stuck at the reference: a fault of the jig, not of the board.
- **Step 2.** With EN low the module sleeps, so a board that already holds a program passes as well. The regulator still
  runs. Its capacitors charge through the 100 mA limit in a few ms.
- **0 V on 3V3 in step 2** is now a fault of the board, since step 1 has proven the contact.
- **Any failure** turns the feed off, ends the test at step 10, and is reported with the step and the reading.
- **The final program** of each release must report its version and type by serial at start-up. That is a new demand on it.
- **Radio:** the access point stands at a fixed place. The jig's own radio is silent during step 7. The gripper and
  the metal of the clamp stay away from the antenna. The limits come from good boards, which are kept and listed;
  this is a comparison, not a measurement of radio performance.
- **Wear:** the jig counts its cycles. It asks for cleaning every 1,000, and for new spring pins at the maker's figure.
- **Not covered:** whether either light **shines** (step 5 sees only the signal, before the light and its resistor), the
  two buttons, the second direction of the plug, and the header pins without a pad.
- **Perhaps:** the light draws about 1 mA from the supply, which the INA226 may be able to see. To be tried on the first boards;
  until then it is not claimed.

## 10. Not known yet

- **The spring pin's current.** One pin carries VBUS and one the ground, up to 1 A. The maker's figure must allow it.
- **The spring pin.** The lengths are from [one seller's page](https://www.adafruit.com/products/2428) for the P75
  type, and the 120 g from [another's](https://RobotShop.com/products/75-series-push-pogo-pin-4-sided-point-17mm-long)
  for a similar pin. No maker's drawing was found. One exact part must be chosen before the layout.
- **The open-pin test** relies on the capacitors having most of their value at 0.2 V. The first boards must show it.
- **The feed switch** must block reverse current also while off. The datasheet is to be read for this before it is chosen.
- **The centre of mass** of a board with headers is an estimate; the plungers' place depends on it.
- **Wear.** For 1,000 boards, pins that can be pulled out of a socket are better than soldered ones. That changes
  the heights in section 4.
- **Pressing on the module's can.** Espressif's documents were not checked for a permitted force.
- **A plug's outer size.** The funnel starts at 14 x 8 mm; the USB-IF drawing has not been read.
- **The S31's datasheet is preliminary.** Its pins are taken as correct, as decided on 27 December.
- The first jig is checked by the marks that the spring pins leave on the pads.

## 11. Choices made

The owner agreed to all four on 27 December 2026.

| # | Question | Decision |
|---|---|---|
| 1 | Which ESP32 | **S3**: USB host, final datasheet. A C5 as tester would add 5 GHz, but program boards by serial only |
| 2 | Who moves the clamp | **The jig.** The robot is then free, and stays away from the antenna |
| 3 | Moving USB plug | **Yes, by hand first.** Until it has a drive, robot runs do not test the socket, nor VBUS under load |
| 4 | Spring pins | **In sockets,** once a part with a drawing is chosen |
