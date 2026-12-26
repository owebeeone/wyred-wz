# Datasheets checked for the Easyduino RP2040

*Status: all 11 files downloaded and checked, 2026-12-26. They are in
`/Volumes/projects/wyred-datasheets/`, outside git. The five records whose maker was wrong or
missing (J1, U1, D1, the LEDs and Y1) were corrected in `wyred-parts` on 2026-12-26.*

## 0. Result

**No pin or pad of the main parts disagrees with its datasheet.** Positions on the board were
compared, not only numbers. One thing could not be confirmed: which end of J6 is pin 1.

| Part | Pins and pads | Ratings and notes |
|---|---|---|
| U2 RP2040 | 57 of 57 pins agree. The pads equal the recommended footprint | The USB resistors are the 27 ohm it requires |
| U3 flash | 8 of 8 agree, in the UX package. The centre pad is not connected | 2.7 to 3.6 V. See the end-of-life note below |
| J1 USB socket | Both makers print the same board layout, and our pads match it. **Either fits** | The code still names the wrong maker |
| U1 regulator | **The maker numbers the pins differently:** input is 2 and output is 3. Ours are the other way round, which is the usual SOT-23 numbering. The legs are in the same places, so the board is right | 8 V input at most. The table gives 100 mA, though the front page says 250 mA |
| Y1 crystal | Pins 1 and 3 are the crystal, 2 and 4 are ground. Agrees | See below |
| D1 diode | Cathode to VSYS. Agrees | 1 A, 40 V |
| SW1, SW2 buttons | Joined pads agree. Pads within 0.06 mm | |
| J6 connector | Pad sizes and spacing agree. The drawing does not mark pin 1 | 0.7 A per pin |
| D2 to D4 LEDs | The drawing marks the cathode, and our cathode goes to ground. Their pads are a little smaller than our standard 0402 ones | About 0.5 to 0.7 mA through 1 kohm: lit, not bright |

To decide or watch:

1. **The crystal is outside Raspberry Pi's advice.** It has 80 ohm resistance at most, where they
   chose 50 at most and recommend one tested type, the Abracon ABM8-272-T3. It wants a 20 pF
   load. Ours is about 16 to 18 pF, counting 3 to 4 pF for the board. That is a frequency error
   of roughly 10 to 25 parts per million, which USB tolerates. Starting reliably is the
   greater concern, and only a test on hardware or the recommended crystal settles it.
2. **The regulator has little to spare.** The RP2040 may use about 50 mA in the measured
   example, leaving about 50 mA for anything on the 3.3 V header pins.
3. **Pin 1 of J6** needs checking against another JST drawing or a real part. The pads come from
   KiCad's own library. The factory must also place D2 to D4 the right way round.
4. **The parts database needs correcting:** the makers of J1 and U1, and names for D1, D2 and Y1.


## 1. Already found, from the supplier's own pages

The supplier codes in `wyred-parts` were copied from the original board's parts list. Each code
was looked up on lcsc.com and compared with the maker and number in our record.

| Part | Our record said | The code is | Consequence |
|---|---|---|---|
| J1, USB socket | G-Switch GT-USB-7010ASV, C2765186 | **SHOU HAN TYPE-C 16PIN 2MD(073)** | The pads were drawn for a different maker's socket. The drawings show that both fit. The G-Switch part is C2988369 |
| U1, 3.3 V regulator | Torex XC6206P332MR, C347376 | **UMW XC6206P332MR** | Another maker's version, whose ratings may differ. The Torex part is C5446 |
| U3, flash | Winbond W25Q16JVUXIQ, C2843335 | the same | Octopart lists it as end of life, with last orders in April 2026. LCSC still shows 19,264 |
| Y1, crystal | 12 MHz, C9002 | YXC X322512MSB4SI | Listed load is 20 pF. Our two 27 pF capacitors give 13.5 pF plus the board's own. Worked out in section 0 |
| D2 to D4, LEDs | colour not stated, C434448 | Yongyu SZYY0402W, white | White LEDs need 2.4 to 3.0 V, so from 3.3 V through 1 kΩ they will be lit but not bright |
| D1, diode | C8598 | JSCJ B5819W SL | The record can now name it |

The other codes match their records: C2040, C139797, C160389, and the resistors and capacitors.

## 2. Files downloaded: main parts

| # | Part | Source | Size | What to check |
|---|---|---|---|---|
| 1 | U3 flash, Winbond | [winbond.com](https://www.winbond.com/resource-files/w25q16jv%20spi%20revh%2004082019%20plus.pdf) | 1.71 MB | Pins of the USON-8 package, supply range |
| 2 | U1 regulator, UMW | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/8ec152f6a55cfad03e18463bcd9821c4.pdf) | 1.66 MB | Pins, maximum input, current, heat, capacitors |
| 3 | J1 socket, SHOU HAN | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/2d53d8d8199c9dd6666d9bc9ac7c3a1e.pdf) | 1.58 MB | Pads and pegs against our footprint |
| 4 | J1 socket, G-Switch | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/a1d5a66cf718dd88763ab794dba802b2.pdf) | 0.92 MB | The same, to choose between the two |
| 5 | U2, RP2040 datasheet | [datasheets.raspberrypi.com](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf) | about 5.1 MB, as listed | All 57 pins, supplies, limits |
| 6 | U2, hardware design guide | [datasheets.raspberrypi.com](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf) | about 19 MB, as listed | Capacitors, crystal, flash, USB |
| 7 | Y1 crystal, YXC | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/a84bd8d530dd46e4b0f6d0ee59d8a89c.pdf) | 0.51 MB | Pins, load, resistance |
| 8 | D1 diode, JSCJ | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/4ac2c059be7c462694ab0715ce987a85.pdf) | 0.75 MB | Polarity, voltage drop, current |
| 9 | D2 to D4 LEDs, Yongyu | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/9cf77a5549c7aa7e39a5551c0d3b89e7.pdf) | 0.44 MB | Polarity, voltage, current |
| 10 | SW1, SW2, Alps Alpine | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/0d81285c392e478b95c7e9b3b68f85ec.pdf) | 0.67 MB | Which pads are joined, footprint |
| 11 | J6 connector, JST | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/e03a82bcc66e3c3589917313e54d45e2.pdf) | 0.15 MB | Pin order, footprint |

**Total: 11 files, 24 MB as downloaded.**

## 3. Not needed now

Resistors and capacitors: 4 more files, about 24 MB. The supplier pages already give the values
and power ratings. The capacitors' voltage ratings can be read from the same pages.

## 4. Where they are kept

`wyred-parts` keeps facts and where each came from, not the files. Datasheets are copyrighted, so
the files stay in a local folder outside git. Each record should name the document, its
revision and its web address.

## 5. Files for the C5 and S31 boards

| File | What | Version | Source | Size |
|---|---|---|---|---|
| `espressif-esp32-c5.pdf` | ESP32-C5 chip datasheet | v1.5 | [documentation.espressif.com](https://documentation.espressif.com/esp32-c5_datasheet_en.pdf) | 0.84 MB |
| `espressif-esp32-c5-wroom-1.pdf` | C5-WROOM-1 module datasheet | v1.3 | [documentation.espressif.com](https://documentation.espressif.com/esp32-c5-wroom-1_wroom-1u_datasheet_en.pdf) | 1.60 MB |
| `espressif-hardware-design-esp32-c5.pdf` | C5 hardware design guide | 2026-12-14 | [docs.espressif.com](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c5/esp-hardware-design-guidelines-en-master-esp32c5.pdf) | 2.73 MB |
| `espressif-esp32-c5-devkitc-1-schematic.pdf` | C5-DevKitC-1 schematic | V1.2 | [dl.espressif.com](https://dl.espressif.com/dl/schematics/SCH_ESP32-C5-DevkitC-1_V1.2_20250211.pdf) | 0.24 MB |
| `espressif-esp32-s31.pdf` | ESP32-S31 chip datasheet | pre-release v0.6 | [documentation.espressif.com](https://documentation.espressif.com/esp32-s31_datasheet_en.pdf) | 1.77 MB |
| `espressif-esp32-s31-wroom-1.pdf` | S31-WROOM-1 module datasheet | pre-release v0.5 | [documentation.espressif.com](https://documentation.espressif.com/esp32-s31-wroom-1_wroom-1u_datasheet_en.pdf) | 2.99 MB |
| `espressif-hardware-design-esp32-s31.pdf` | S31 hardware design guide | 2026-12-14 | [docs.espressif.com](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s31/esp-hardware-design-guidelines-en-master-esp32s31.pdf) | 2.26 MB |
| `espressif-esp32-s31-function-coreboard-1-schematic.pdf` | S31 CoreBoard-1 schematic (WROOM-3 module) | V1.0 | [dl.espressif.com](https://dl.espressif.com/schematics/esp32-s31-function-coreboard-1-schematics.pdf) | 1.00 MB |

**Total: 8 files, 13.4 MB, downloaded 2026-12-26.**

Three more, for the parts both boards share:

| File | What | Version | Source | Size |
|---|---|---|---|---|
| `ti-tlv62569.pdf` | TI TLV62569 switching regulator | SLVSDG1C | [ti.com](https://www.ti.com/lit/ds/symlink/tlv62569.pdf) | 1.36 MB |
| `sunlord-wpn252012h.pdf` | Sunlord WPN252012H coils | WPN09150000 rev 01 | [e2e.ti.com](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/WPN252012H-Series.pdf) | 0.43 MB |
| `lrc-lesd5d5.0ct1g.pdf` | LRC LESD5D5.0CT1G surge diode | Rev. O | [datasheet.lcsc.com](https://datasheet.lcsc.com/datasheet/pdf/bbbd7bdeb4524bf824625ed8cadb10d6.pdf) | 1.02 MB |

**Total: 3 files, 2.8 MB, downloaded 2026-12-26.** The Sunlord copy comes from TI's forum, not from
Sunlord. Compare it with Sunlord's own before ordering.
