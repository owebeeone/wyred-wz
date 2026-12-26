# Generating a whole board from wyred source: requirements, design and plan

*Status: DRAFT for Gianni's review, 2026-12-26. Phase 0 has started: step 0.2 is done
(results in §9) and 0.3 is drafted in
[WyredBoardGenerationFormats.md](./WyredBoardGenerationFormats.md). No product code is
built. The code samples are sketches to react to, not a settled syntax.*

*Later the same day: built for the RP2040 board. What exists, with its results, is in
[WyredBoardSourceDesign.md](./WyredBoardSourceDesign.md). This document keeps the wider plan.*

## 1. Goal

Everything needed to make a board is written in wyred source. One general process turns
it into a finished board, at the level of detail of the Easyduino RP2040 model we have
today: parts, tracks on every layer, solder mask, lettering, and exact 3D parts.

**The test that it is general:** replace the RP2040 with an ESP32-S3 in the source, run
the same process, and get a correct ESP32-S3 board, without changing any tool.

## 2. What changes in wyred's own rules

Wyred's documents currently say that layout "stays delegated forever"
(`WyredPlanPlacement.md`), that autorouting is not our job (`WyredForwardPlan.md`), and
that a solver is out of scope (`WyredPlanThreeBoards.md`). This design changes that:

| Subject | Before | Now |
|---|---|---|
| Placement | A person does it in KiCad; wyred checks it | Wyred generates it from declared rules |
| Routing | Out of scope | Wyred states the rules and runs an existing router. **We do not write a router** |
| Checking | Never trust the result; read the board back and compare | **Unchanged** |

Approving this document approves that change. It would be recorded in `DecisionLog.md`.

## 3. Requirements

The requirements, R1 to R41, and the delivery checks, D1 to D10, are in
[WyredRequirements.md](./WyredRequirements.md). This document says how to meet them.

## 4. What one real board contains

Measured from the Easyduino RP2040 file. This is what the source must be able to produce.

| Content | Amount | Where it should come from |
|---|---|---|
| Parts and pads | 65 components: 60 on top, 5 underneath | Circuit (R1) and parts (R2) |
| The two 20-pin headers | Underneath, one along each long edge | Placement rules (R4) |
| Outline, holes, layers | 21 × 51 mm, 4 mounting holes, 4 copper layers | Board (R3) |
| Tracks | 570 segments, 5 widths, and 88 vias of one size | Router, from routing rules (R5) |
| Copper areas | 6 areas and 1 keep-clear zone | Routing rules (R5) |
| Lettering | 48 texts: 9 on top, 39 underneath | Mostly **derived**, see below |

**Most lettering needs no authoring.** The 39 texts underneath label 41 of the 43 header
pins (GP0, GND, VBUS and so on). Wyred already knows which signal is on which pin, so
these can be generated, and they can never disagree with the wiring. Only the title,
"RST", "BT", "Debug" and the pin numbers are choices.

**Rules can beat copying.** The original's header rows are 17.907 mm apart, and its
designer left a note in the file: "it should be 700 mils, I noticed the mistake too
late". A declared spacing of 17.78 mm would have prevented that.

## 5. The process

```text
 WYRED SOURCE  circuit · parts · board · placement · routing · lettering
      │
 1 COMPILE     check the source, choose pins ............. netlist        (exists)
 2 RESOLVE     attach real pads, sizes and part rules .... physical parts (partly)
 3 COMBINE     merge all rules, report conflicts ......... board rules    (new)
 4 PLACE       choose position, side and rotation ........ layout         (new)
 5 ROUTE       draw tracks, vias and copper areas ........ layout         (existing router)
 6 LETTER      add labels where they fit ................. layout         (new)
 7 WRITE       make the KiCad board ...................... .kicad_pcb     (partly)
 8 CHECK       design rules, wiring, placement ........... pass or fail   (partly)
      │                    │
      │                    └─ fail: adjust and go back to 4
 9 DELIVER     factory files, parts list, 3D model        (mostly exists)
```

Each stage reads files and writes files. That is what makes stages replaceable and lets
several people or agents work at once.

### The loop between 4, 5 and 8

1. The placer finds positions that satisfy the rules and scores them.
2. The router tries to connect everything.
3. The checks score the result: unrouted connections, broken rules, track length, vias.
4. The placer tries again with that score, until it passes or reaches a set limit.

**Where an AI model helps.** It is good at judgement: which parts belong together, what
goes on which edge, why a layout keeps failing. It is weak at exact coordinates. So it
proposes **rules**, as an ordinary change to wyred source that a person can read, and the
placer works out the coordinates. A finished design builds without any AI model, which R8
needs.

### The saved layout

Placing and routing produce choices, not intent, so nobody writes 570 track segments by
hand. The result is saved in wyred's own layout file beside the source, with a
fingerprint of its inputs. Unchanged inputs reuse it. Changed inputs start from it, which
gives stability (R9). It is a record, like a lock file: deleting it loses nothing that
cannot be generated again.

### How rules combine

Weakest to strongest: **general defaults → factory limits → part → reusable circuit →
board → fixed positions**. A stronger rule may tighten a weaker one freely. Loosening one
must be written as an override with a reason. Factory limits can never be loosened.

## 6. What the source might look like

```python
class Easyduino(Module, intent="easyduino_rp2040"):
    v33 = rail("+3V3", 3.3)
    gnd = ground("GND")
    core = use(Rp2040Core)            # brings its flash, crystal and capacitors, and
    usb = use(UsbCPort)               # the rules for placing them
    left, right = use(Header20), use(Header20)

    shape = outline(width=21, height=51, corner=1)
    stack = layers(4, thickness=1.6, plane={"In1": "GND"}, mask="black")
    made_by = factory("standard_4_layer")

    usb_edge = edge("usb", side="north")                   # exists today
    pins_below = side(["left", "right"], "bottom")
    rows = parallel("left", "right", spacing=17.78, along="long_edges")

    usb_pair = pair("usb.dp", "usb.dm", impedance=90)
    title = label("Easyduino RP2040", side="top", near="core")
    pin_names = label_pins(["left", "right"], side="bottom")   # text comes from the wiring
```

### Swapping the processor

For the ESP32-S3 board, `Rp2040Core` becomes `Esp32S3Core`. That only works if the board
never names anything belonging to one chip. So every processor block offers the same set
of connections, and the board asks for those:

| Every core offers | RP2040 brings | ESP32-S3 module brings |
|---|---|---|
| Power in, and its own smaller supplies | 3.3 V, plus a 1.1 V supply and 12 capacitors | 3.3 V and a few capacitors |
| Program memory and clock | Flash chip, 12 MHz crystal | Nothing: both are inside the module |
| USB data | Two 27 ohm resistors | Direct pins |
| Reset and boot buttons | RUN and flash select | EN and GPIO0 |
| Debug connection | Two-wire debug | Its own debug pins, or USB |
| A **pool** of general pins, marked with abilities such as analogue input | 30 | Its own numbers and abilities |
| Placement rules | Capacitor and crystal distances | Antenna at an edge, no copper beside it |

The headers do not name `GPIO0`. Each header position states its job, such as "first
serial output" or "analogue 2", and the core says which of its pins does that job.
Positions with no special job take any free pin, and stage 1 already chooses those from
pools. The choice is then kept, so a position never changes its pin by accident. The labels
print whichever pin was chosen. Pins that only look free, such as those that decide how the
chip starts, are left out of the pool.

Changing the core may also mean changing the outline. That is a second line in the
board's source, and the build must say so when the parts do not fit (R11).

## 7. Modules

| Module | Job | State today |
|---|---|---|
| `wyred` | The language, and stage 1 | Works. Has five placement rules: near, keep-out, edge, thermal, separation. Needs board, side, alignment, routing and lettering words |
| `wyred-contract` | File formats between stages | Has no placement, board or layout format yet |
| `wyred-parts` | Stage 2 | 84 footprints, holding pad **names** only. Pad sizes and positions still come from KiCad's library |
| **`wyred-layout`** (new) | Stages 3, 4, 6, and running the whole process | Does not exist |
| `wyred-kicad` | Stages 5, 7, 9 | Exports the netlist and factory files. Its board builder uses invented pads |
| `wyred-harness` | Stage 8 | Checks placement rules, but cannot yet match them to a board wyred made |
| `wyred-3d` | The 3D model | Works. Reads the finished KiCad board. It had to learn the footprint names of boards made from source |

**One new repository** is enough to begin with. All KiCad and router knowledge stays in
`wyred-kicad`.

### Where heat and other analysis fits later

Every analysis has the same shape: read the layout and part data, return a **score** and
a list of **problems**, each with a place on the board. The loop does not care which
analysis it came from. Wire length is the first one. Heat, high-speed signals, cost and
interference are later ones.

To keep that open, two things are decided now: the layout file names the material and
thickness of every layer, and the parts database gets fields for heat data, separate
from a part's shape. (It has none today.) `WyredPhysicsResearchProgram.md` covers the physics itself.

## 8. What is needed now, and what can wait

**The test for "now": the RP2040 board or the ESP32-S3 board cannot be built without it.**
Everything else waits, but must have a place to plug in.

| Now | Later |
|---|---|
| Swappable processor blocks (§6) | A library of many processors |
| Copper-free areas that a part brings with it, for the antenna | Designing our own antenna |
| Test points and pin names in the source | Test fixtures and factory programming (R23) |
| Values and part numbers in the source | SPICE simulation (R22), which reads the netlist and so needs no layout |
| Rectangular outlines with rounded corners, and outlines from a file | Flexible boards, several boards in one panel |
| Placement rules for side, edge, near, align, order and keep-clear | Learning rules from existing boards |
| An existing router, with fixed widths per signal type | Our own critical-signal routing |
| Paired USB signals | Matched lengths for memory and faster links |
| Wire length and rule checks as scores | Heat, interference and cost as scores |
| Generated pin labels and title | Logos and decorative artwork |

## 9. Plan

Each phase ends in something you can look at. The first aim is a complete board through
the whole process, with positions fixed in source. The placer then replaces those fixed
positions. This finds format and file problems before the hardest part begins.

### Phase 0 — Answer the risky questions

*Milestone: we know the approach works before building on it. Small throwaway tests, run
in parallel.*

| Step | Question | Est. LOC |
|---|---|---|
| 0.1 | Remove the Easyduino's tracks and let Freerouting reconnect it. Does it finish, and pass KiCad's checks? *Needs your approval to download Freerouting* | 150 |
| 0.2 | Can a simple placer, given about 20 rules, place this board well enough to route? | 400 |
| 0.3 | Agree the new words (§6) and three file formats: board rules, layout, and placement | docs |

If 0.1 fails, we try another router or adjust the rules before going further. tscircuit's
open-source router (MIT licence) is a second candidate.

**Result of 0.2 (2026-12-26): promising.** A throwaway placer was given the parts, the
connections and hand-written rules. Eight parts (USB, both headers, debug pins, four
holes) were fixed at set coordinates, mostly taken from the original board. It placed the
other 57 without seeing their original positions. I wrote the rules after studying the
original, though, including which side the buttons and lights go on, and adjusted spacing
and distance limits between runs. So this shows that rules can *reproduce* a sensible
placement, not yet that they work on a board nobody has laid out. Files are in `scratch/placement-spike/`, which git ignores.

| | Original placement | Placed from rules |
|---|---|---|
| Errors in KiCad's check, tracks removed | 4 (hole too close to a pad) | 0 |
| Estimated length of signal wiring (box around each signal's pins) | 661 mm | 587 mm |
| Time | a person's work | 45 seconds, best of 8 starts |

What it does **not** show is that the result can be routed; that is step 0.1. Both
boards are exported and ready for a router. What it taught:

- **Room to route must be a rule.** With only the legal gap between parts, it packed them
  tightly round the processor. Clearance alone is not enough.
- **Most rules can travel with parts.** Capacitors beside supply pins and crystal parts
  beside the crystal are the same on any RP2040 board.
- **KiCad caught what the placer missed.** The first run used too small a gap and had 22
  errors. This is why R14 asks for an independent check.
- **It is still a rough placement.** Parts crowd the right of the processor, and the
  buttons moved down the board, because no rule said otherwise.

**Result of 0.1 (2026-12-26): it works, but not every time.** Freerouting 2.6.0, run
without internet access. All counts are KiCad's, using the original board's own rules.

| Placement | Inner layers | Straight from the router: unconnected / errors | After the repair loop |
|---|---|---|---|
| Rules, board 1 | Allowed | 1 / 3 | **0 / 0** |
| Rules, boards 2, 3, 4 | Allowed | 2 / 0, 5 / 1, 10 / 4 | Not tried |
| Rules, board 1 | Ground and power only | 2 / 1 | 0 / 1 |
| Rules, board 2 | Ground and power only | 6 / 0 | 5 / 0 |
| Rules, board 3 | Ground and power only | 3 / 2 | **0 / 0** |
| Original | Allowed | 2 / 5 | Not tried |
| Original | Ground and power only | 5 / 6 | Not tried |

Four of the original's errors are its own: a hole too close to a pad.

What it taught:

- **Never believe the router's own count.** It reported a perfect board that had three errors.
- **The repair loop earns its place:** remove only what KiCad rejects, route again, then join
  cut-off ground areas with vias, using a smaller via where space is tight.
- **Try several placements** and keep one that passes. No single one is reliable.
- **Rules the router needs from us:** which layers may carry signals, ground vias, solid
  joints on USB shell pins, room round the processor, and limits for crystal and USB tracks.
- **"Passes the checks" is not "good".** The first passing board put half its tracks through
  the ground layer, and no check minded.

Test T1 in the requirements asks for three out of three. It is not met yet.

**First joined board (2026-12-26).** A KiCad board was written from wyred's own files, and
KiCad was used only to fill and check it.

| Came from | What |
|---|---|
| The wyred circuit (`easyduino_corpus`) | 61 parts, their values, all 224 connected pins |
| The parts database | Every pad, hole and outline, for 15 footprints |
| A layout file | Positions, tracks, vias, areas and lettering, from the routed rules board |
| A table, by part name | Which footprint each part uses |

Result: 0 errors, 1 warning. Copper, mask, paste and holes are the same as the board KiCad
made. All 227 numbered pins are wired as on the real board. A circuit with two LED signals
swapped is refused, and so is one where wyred chose different processor pins.

**What it does not show.** The tracks were routed on a board with the original's signal
names, then matched to wyred's signals. The table of footprints came from the original board
file, because the circuit cannot name a part yet; that needs the part-identity proposal.
The board outline, copper areas and lettering also still come from the original. The trial
is in `scratch/placement-spike/from-wyred/`.

**Next, in this order:** footprints named by the circuit (after approval), the outline and
areas written in wyred source, then routing the wyred-made board directly.

### Phase 1 — A complete board from wyred source, positions fixed

*Milestone: the Easyduino RP2040, at "exact" detail in the viewer, with no KiCad board as
input. Steps 1.1 to 1.5 can run in parallel after 0.3.*

| Step | Goal | Where | Est. LOC |
|---|---|---|---|
| 1.1 | Full pad geometry in the parts database, with source and licence | `wyred-parts` | 450 |
| 1.2 | Describe the RP2040 circuit in wyred, and check it against the real board (steps 2.1–2.3 of the three-board plan) | `wyred-examples` | 500 + 300 |
| 1.3 | New words for board, side, position, routing and lettering | `wyred` | 450 |
| 1.4 | Combine rules, find conflicts, record the reason for each | `wyred-layout` | 400 |
| 1.5 | Write a real KiCad board: pads, outline, layers, rules, copper areas | `wyred-kicad` | 500 |
| 1.6 | Run the router and read its result into the layout file | `wyred-kicad` | 350 |
| 1.7 | Lettering: pin labels from the wiring, titles, keeping clear of pads | `wyred-layout` | 350 |
| 1.8 | One build command, with every check and a deliberately broken example of each | `wyred-layout`, `wyred-examples` | 400 |

### Phase 2 — Placement from rules

*Milestone: remove the fixed positions, and the board still builds and passes.*

| Step | Goal | Where | Est. LOC |
|---|---|---|---|
| 2.1 | Placement words: align, order, group; part rules such as "capacitor beside its supply pin" | `wyred`, `wyred-parts` | 400 |
| 2.2 | The placer: legal positions, then improvement by score, repeatable from a seed | `wyred-layout` | 500 |
| 2.3 | The place, route and check loop, starting from the saved layout | `wyred-layout` | 350 |
| 2.4 | Match placement rules to boards wyred made, in the independent checker | `wyred-harness` | 250 |

### Phase 3 — The ESP32-S3 test

*Milestone: a second board from the same tools, unchanged.*

| Step | Goal | Est. LOC |
|---|---|---|
| 3.1 | ESP32-S3 part, supporting circuit and placement rules, including the antenna area | 450 |
| 3.2 | The board, by changing the core in the source. List every tool change that proved necessary: the target is none | 100 |

**Which ESP32-S3.** Measured against the files we have (2026-12-26):

| Option | Fits the 21 x 51 mm board? | Antenna | Real board to compare with |
|---|---|---|---|
| **WROOM-1 module, wider board (proposed)** | No: pads are 19 mm across, and the space between the header pads is 16.2 mm | In the module | **Yes: the Easyduino ESP32-S3, 26 x 64 mm, 4 layers, 35 parts** |
| Bare chip | The body does: 7 x 7 mm, like the RP2040. The pins differ | We must add and tune one | Watchy v3 uses this chip |

The first option wins because its designer has already built it and reports it working, so
it can be our answer key, as the RP2040 board is. Two cautions: that board has a second
USB socket and a USB-to-serial chip, which a plain swap would not produce, so parts will
differ. And building the wrong size first, to see a clear "does not fit" error, is a good
test of R11.

### Phase 4 — AI help and the first analysis

*Milestone: a new board from a conversation, and proof that analysis plugs in. The steps
are independent.*

| Step | Goal | Est. LOC |
|---|---|---|
| 4.1 | An AI model proposes rule changes when the loop stalls; a person approves them | 400 |
| 4.2 | A simple heat estimate, through the interface in §7 | 400 |

## 10. Risks

- **Placement quality is the biggest unknown.** This board is small and dense. Step 0.2
  is there to find out early.
- **An autorouter may give a working but ugly board.** The checks decide what is
  acceptable. Looks can be judged by you in the viewer.
- **It will not match the original track for track,** and should not. The goal is an
  equally detailed board that passes its checks.
- **Passing the checks does not prove the board works.** Pin tables still need checking
  against datasheets, and the board still needs bring-up.

## 11. How this fits the three-board plan

`WyredPlanThreeBoards.md` copies each original's layout to reach hardware soonest. This
plan generates the layout instead. They share the parts database, the pin check, real
footprints and the RP2040 description. Copying a layout remains the fallback if
generation takes too long.

## 12. Decisions for you

1. **Approve the change in §2:** wyred generates placement and drives a router.
2. **Allow Freerouting to be downloaded** for step 0.1. It is free and open source.
3. **ESP32-S3 form:** proposed: the WROOM-1 module on a wider board (Phase 3 explains why).
   Not needed until Phase 3.
4. **A new repository, `wyred-layout`,** when Phase 1 begins.
5. **Are KiCad's part libraries acceptable as a source?** Proposed: yes. Pads are imported
   once into our database with their licence. Detailed 3D models are used as they are.
