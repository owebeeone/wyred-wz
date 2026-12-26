# Wyred requirements

*Status: DRAFT for Gianni's approval, 2026-12-26. This is the one list of requirements for
the revamp. How they are met is in
[WyredBoardGenerationDesign.md](./WyredBoardGenerationDesign.md). Figures marked
"measured" were taken from the files in this workspace on this date.*

## 1. Goal

**Create working electronic boards faster than any other way, by describing them.**

Everything about a product is written in wyred. A general process turns it into a finished
board. Wyred is for our own use, not a product competing with other tools, so it owns
what is special (the language, the rules, the checked parts) and borrows the rest (KiCad,
a router, a circuit simulator).

## 2. What we deliver

**For any wyred design: a finished board, at the detail of the Easyduino RP2040 model on
screen today.** That means every row here:

| # | Detail | Accepted when |
|---|---|---|
| D1 | Every part, real size and place | No part is a placeholder |
| D2 | Exact 3D shape of each part | The maker's or KiCad's model is used, or the part is listed by name as simplified |
| D3 | Real pads and holes | Same as the part's published footprint |
| D4 | Tracks and copper on every layer, inner ones too | Every connection is made; copper area is within 1% of KiCad's own |
| D5 | Solder mask with its openings and colour | Matches KiCad's own to within 0.1% |
| D6 | Lettering: title, version, pin names, part marks | Pin names agree with the wiring; none lies over a pad |
| D7 | Outline, thickness, holes, slots | Same as the source says |
| D8 | Anchors on every part, pin and hole | A case can be attached by name in AnchorSCAD |
| D9 | Factory files and parts list | KiCad's checks report no errors, and every accepted warning is listed |
| D10 | It works | A built board passes its own test plan |

The model on screen meets D1 to D8 when it **starts from a finished KiCad board**. The
work is to reach the same result **starting from wyred source**.

### What "any" covers

"Any" needs a limit, or it can never be finished. Proposed for the first version:

- **In:** rigid boards of 1 to 4 layers, parts on both sides, surface-mount and
  through-hole, USB 2, radio **modules**, battery and power boards up to the MPPT's class.
- **Not yet:** flexible boards, fast memory, chips with ball contacts, our own antennas,
  mains voltage.
- Outside the limit, the build says so and stops. It never quietly produces a poor board.

### How we prove it

| Board | What it proves | Wiring in wyred today |
|---|---|---|
| Easyduino RP2040, 21 x 51 mm | Small and dense | Yes, 61 parts (26 Dec) |
| ESP32-S3 version, about 26 x 64 mm | Swapping the processor changes only the source | A first version. It compiles, but would not work yet |
| Watchy v3, 34 x 46 mm | Odd outline, battery, display | Yes, 82 parts |
| MPPT 2420 HC, 100 x 100 mm | High current, tall parts, large copper areas | Yes, 169 parts |
| **A new board with nothing to copy** | That it is really general. The keyboard dongle is a good candidate | No |

The first four have a real board to compare with. **Only the last one proves "any"**,
because the tools cannot have been shaped around its answer. Tools may not be changed for
a single board; a change needs two boards that want it.

## 3. Requirements

"State" is today's position: **works**, **partly**, or **missing**.

### Describing a product

| # | Requirement | State |
|---|---|---|
| R1 | **Circuit:** what the board does, its supplies, connections and pin choices | Works |
| R2 | **Parts:** pads, outline, mask openings, 3D shape, ratings and ordering codes | Partly |
| R3 | **Board:** outline, thickness, layers, holes, colours, factory limits | Missing |
| R4 | **Placement:** side, edge, what goes near what, order, alignment, areas to keep clear | Partly: 5 rules |
| R5 | **Routing:** widths, spacing, paired signals, which layers carry power and ground | Missing |
| R6 | **Lettering:** title, version, pin labels, part marks | Missing |
| R10 | **Rules live where they belong.** A part's needs travel with the part; the board adds or overrides | Missing |
| R15 | **Overrides are allowed, in source,** and stay visible | Partly |
| R25 | **Blocks can be swapped.** The board asks for abilities, never for one chip's pin names | Partly: pin pools exist |
| R26 | **Short to write.** Most parts come from rules, not from the author | Works: 68% of Watchy and 75% of MPPT parts |

### Building it

| # | Requirement | State |
|---|---|---|
| R7 | **No hidden inputs.** No reference KiCad board is read, and nothing is fixed by hand afterwards. A track the router cannot finish may be written in source, with a reason | Missing |
| R8 | **Repeatable.** The same source and saved layout give the same board, even if the router would choose differently next time | Works for circuits |
| R9 | **Stable.** Adding one resistor moves nothing outside its own group | Works for circuits |
| R11 | **Conflicts are reported,** naming both rules | Missing for layout |
| R12 | **It explains itself.** Every position, width and label names the rule that caused it | Missing |
| R13 | **Honest failure.** Anything unrouted or broken is a failed build | Works for circuits |
| R27 | **No placeholders in a finished board.** A part without real pads or a part number stops the build | Missing |
| R28 | **Fast.** Proposed limits: 1 minute to compile and place, 10 minutes with routing | Unknown until routed |

### Trusting it

| # | Requirement | State |
|---|---|---|
| R14 | **Independent checking.** What makes the layout does not approve it | Works for circuits |
| R18 | **No design-rule errors.** The Easyduino original has 4 | Missing |
| R20 | **Test points** for each supply and programming signal, all on one side, with a stated size and spacing | Partly |
| R21 | **Licences travel** with every reused shape and model | Partly |
| R24 | **Nothing is ordered** without a person's approval and parts checked against datasheets | No part is checked yet |

### Modular

| # | Requirement | State |
|---|---|---|
| R16 | **Each stage can be replaced** without touching the others. They meet only at files with a written format | Works for circuits |
| R29 | **Each module can be tested alone,** from saved example files, in about a minute | Partly |
| R17 | **Room for later analysis:** heat, high-speed signals, cost | Designed |

### Found by an independent review, 2026-12-26

A second reviewer looked only for what we had forgotten. "Now" means that adding it later
would change file formats or names everywhere. The formats for R30 to R35 were built the same
day ([proposal](./ContractProposalPartIdentity.md)); "Built" says how far each one goes.

| # | Requirement | What goes wrong without it | When |
|---|---|---|---|
| R30 | **Part names stay put.** A part keeps its name and number when the design changes | Numbers are handed out by a counter today. One new resistor can turn R12 into R13, so cases, labels and test fixtures point at the wrong part | **Built** |
| R31 | **Every board can be traced** to its exact source, parts, tools and firmware, with a revision and space for a serial number | Two different boards can carry the same stamp today. A failure in a batch of 1,000 could not be traced | **Built** in every circuit file; still to be printed on the board, with room for a serial number |
| R32 | **Tools are locked.** KiCad, router, factory limits and part records are pinned for each design | An update quietly changes an old board just when it needs a repair | **Built** for wyred and part records; KiCad, router and factory limits still to add |
| R33 | **Each part can be fitted, left off, or substituted** for each version of a product | A shortage or a debug-only part means copying the whole design | **Built**: the field. Choosing a version is still to do |
| R34 | **Ratings are checked:** voltage, current and power, with margin, and the current drawn from each supply is added up | A 6.3 V capacitor on a 24 V supply passes every check today. So does an ESP32-S3 radio on a regulator likely to be too small for it | **Built**: the fields. Check before MPPT |
| R35 | **Errors say where.** Each has a code, the source line and the rules involved | An AI model guesses at the fix | **Built** in the engine; the harness and KiCad tools still use their own formats |
| R36 | **Firmware gets the matching pin map,** and every board can be programmed and recovered | After a processor swap, old firmware drives the wrong pins | With the swap |
| R37 | **Assembly data is right:** rotation, side and pin 1, as the assembler counts them | Assemblers often measure rotation differently from KiCad. Chips arrive turned 90 degrees | Before the first order |
| R38 | **Outside connections are protected** against static, reversed supply and excess current | Boards pass every check, then fail in use | Mark connectors now; check later |
| R39 | **A person can read the circuit:** a drawing or a block view | Nobody can debug a dead board from a netlist | Before the first order |
| R40 | **Parts can be bought.** Stock, price and end of life are looked up when choosing a part and again when ordering | A finished board built round a part nobody sells | Later |

**Not included:** radio and safety certification, which matters if boards are sold.

### The desktop tool

| # | Requirement | State |
|---|---|---|
| R41 | **One desktop tool** shows the board in 3D, its parts, and the problems found, and goes from any of them to the source | Outline in [WyredDesktopDesignPlan.md](./WyredDesktopDesignPlan.md); wishes in [WyredBoardViewerWishList.md](./WyredBoardViewerWishList.md) |

It reads the same files as every other tool and holds no design knowledge of its own.

### Later, planned for now

| # | Requirement | State |
|---|---|---|
| R19 | **Fits its case.** Outline, holes and connectors can come from an AnchorSCAD case | One direction: board to case |
| R22 | **Simulated.** Key circuits have a SPICE test in the same source | Partly: first DC check |
| R23 | **Production testing.** A test fixture, a factory program and pass/fail limits | Partly: a test plan is generated |

**What each later item needs from us now**, so it can plug in without a redesign. Every
analysis reads the finished layout and part data, and returns a score and a list of
problems with places on the board. That result needs one shared file format.

| Later item | Decide now |
|---|---|
| Heat | Power used by each part, how well it sheds heat, and each layer's material. The parts database has **no** field for the first two yet |
| SPICE | Which circuit model a part uses, and its licence |
| High-speed signals | Electrical properties of each layer's material; the target impedance of a pair |
| Cost | Part number, quantity and "fitted" on every parts-list line |
| Production test | Release number and serial in test results; test points with lasting names |
| Several boards per panel | Panel data kept apart from the board outline |

## 4. Can we deliver it?

**Measured on today's workspace:**

| Question | Answer |
|---|---|
| Is the circuit half sound? | Yes. All shared pins agree with the real boards: 235 on Watchy, 414 on MPPT, 224 on the RP2040. This holds for the versions with pin choices fixed (`watchy_v1_reva`, `mppt_2420_hc_reva`). Left free, wyred picks other processor pins, so only the fixed versions may be built |
| Do those circuits match real parts? | All 251 parts match one on the real board; 239 also have every pin on the footprint. The other 12 are connector shells, transistor tabs, spare diode pins and alignment marks, whose pads are unnumbered or absent; each needs a rule |
| Do generated designs name real parts? | **No. 0 of 18 designs give any part a footprint or part number** |
| Do we have the pad shapes? | Names only, for 84 footprints. By name, KiCad's library has 44; the other 40 come from the boards' own files or older names |
| Do we have exact 3D models? | For 35 of the 84. Most of the rest are drawn by our own shapes; a few, such as test points, need none |
| Have parts been checked against datasheets? | **No. 0 of 48** |
| Can rules place a board? | Promising: one trial, not a blind one |
| Can a router finish it? | **Not known.** This is the biggest open question |

**My judgement:**

- **D1, D3, D5, D7, D8, D9** are ordinary work. Nothing about them is uncertain.
- **D2** needs a rule for parts with no model: draw them and say so. It cannot be 100%
  "maker's model" for every part.
- **D6** is ordinary, but finding room for text on a dense board will need care.
- **D10** cannot be shown until a board is built. It needs parts checked against datasheets
  first, and none are, so that checking should start early.
- **D4 is the risk.** Until a router finishes these boards, "any wyred design" is a hope.
  MPPT is the hardest: its high-current copper may need areas described by hand in source.

## 5. Keep, change, build

A complete revamp does not mean starting again. The evidence says the circuit half works
and the physical half is missing, so rewriting the engine would risk the good part.

| Module | One job | Decision |
|---|---|---|
| `wyred` | The language, and compiling it | **Keep, extend** with the new words |
| `wyred-contract` | File formats | **Extend** with board, layout and placement |
| `wyred-parts` | Everything known about a part | **Extend**: real pads, models, rules, checks |
| `wyred-layout` | Combine rules, place, letter, run the build | **New** |
| `wyred-kicad` | All KiCad and router knowledge | **Replace its board builder**; keep the rest |
| `wyred-harness`, `wyred-audit` | Independent checking | **Keep, extend** to finished boards |
| `wyred-3d` | The model you look at | **Keep**; add it to the workspace |
| `wyred-bench` | Test plans, later fixtures | **Keep** |
| `wyred-ui`, `wyred-agent` | Viewer and AI help | **Later** |

One change goes inside the engine: module names are held in one global list, so two parts
libraries can clash. That needs fixing before the parts library grows.

## 6. Order of work

*Revised after an outside review of the path, 2026-12-26. The main change: a real board
is ordered **before** automatic placement is finished, and only two boards are worked on
until one of them runs.*

**Why.** Wrong pins, turned parts and parts nobody sells are found only by building
something. Factory time passes on the calendar, however fast we work.

**Track A: a board in your hand**

1. Describe the RP2040 circuit in wyred, and compare its wiring with the original.
2. Check its parts against datasheets. It has 17 different parts, and only the chips,
   crystal, connectors and diodes need real care.
3. Write the KiCad board from wyred source, with real pads. Positions may be fixed in source
   for this first one. That is a **temporary exception to R7**, written down as one.
4. Assembly files with correct rotation, a way to program and recover the board, and a
   circuit drawing you can read.
5. You approve; it is ordered. It must start, appear on USB and program its flash.
6. The ESP32-S3 board, by swapping the processor.

**Track B: placement and routing from rules**, alongside. It joins track A when it passes
the tests below, and is not allowed to delay it.

**Waits until a board works:** the desktop tool, Watchy and MPPT hardware, serial numbers,
the full tool lock, heat, SPICE. Their file fields are decided now so that they fit later.

### Tests that could stop us early

| # | Test | Pass | If it fails |
|---|---|---|---|
| T1 | **26 Dec, easier version with inner layers allowed: 1 of 4 passed,** after one repair. Route three different rules-placed boards, signals on the outer layers only | All three: every connection made, no KiCad errors, under 10 minutes | Fix the difficult tracks in source, or try another router |
| T2 | Someone who has not seen the answer writes the rules for a new board | It routes within three rounds of changes | The rules are too hard to write; use fixed positions |
| T3 | Describe both processors as circuits and swap them | Five or fewer lines change in the board's source. **First run, 26 Dec: 1 line.** Not a full pass: the result has a supply problem, and special pins cannot be marked yet | The swap idea needs redesign |
| T4 | Check 17 parts against datasheets | At most one mistake | Checking parts is the real bottleneck |
| T5 | Time from idea to order for a **new** board | Clearly less than in KiCad | Stop, or shrink wyred to its circuit half |

Proposed limit: if nothing has been ordered in three weeks, stop and think again.

### Surprises to plan for

- **Header pins must stay where people expect them.** A Pico-style board is useful because
  GP0 is always in the same place. Free pin choice would shuffle them, so the board fixes
  which position has which job, and the processor block says which of its pins fits.
- **The ESP32-S3 has pins that look free and are not:** some choose how it starts, some
  belong to its memory, and USB is fixed. The pool must know this.
- **Our parts data can inherit another part's facts.** The flash chip's pins came from the
  drawing of a different flash chip. It may be right, but nobody has checked.
- **There is no second person.** "Checked by someone else" means an AI model or you, and each
  record must say which.
- **Every connection made is not the same as working.** A router knows nothing about
  crystals or switching supplies. Those tracks need rules of their own.
- **R9 holds for parts, not tracks.** One new resistor may change many tracks.
- **A substitute flash chip can stop a board starting,** because the start-up code depends
  on it. Substitutes for such parts need a test.

## 7. For you to decide

1. Is the detail list in §2 (D1 to D10) what you mean by "this level of detail"?
2. Is the limit on "any" right for the first version?
3. Is the keyboard dongle the new board?
4. Keep the engine and rebuild the physical half, as §5 says?
5. ~~Are the "now" items R30 to R35 agreed?~~ Agreed 2026-12-26 and built (§3).
6. Order a first board with fixed positions, before placement from rules is finished (§6)?
