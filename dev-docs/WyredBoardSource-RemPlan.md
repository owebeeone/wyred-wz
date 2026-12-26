# Board from source: fix plan, round 1

*Answers [WyredBoardSource-ReviewCode.md](./WyredBoardSource-ReviewCode.md) (C) and
[WyredBoardSource-ReviewState.md](./WyredBoardSource-ReviewState.md) (S). Both said NO-GO.
All 15 blocking findings are accepted; none is disputed.*

Scope: `wyred_layout` in wyred-3d, `route` in wyred-kicad, the board and its tests in
wyred-examples, and their documents. The engine, the contract and the parts repository are not
touched by these fixes. (The corrected makers of five parts, asked for separately, reach the board
through wyred-parts at the same time.)

Four problems were found by both reviewers independently: track widths (C2, S2), loosened
checks (C6, S8), exit codes (C P3-4, S6) and lost positions (C P3-1, S9).

## Blocking findings

| Finding | What changes | How we know it is closed |
|---|---|---|
| C P2-1 names beside the wrong pin | A pin's name may slide less than half the way to the next pin. It moves inward instead, or the placement is refused | Every pin name on the finished board is nearest its own pin; a test puts an obstacle beside a pin |
| C P2-2, S P2-2 track widths | After routing and on every check, each track is compared with the width its signal asks for. A shorter, thinner piece needs a `Neck` in the source, and is then listed | All VBUS tracks at 0.127 mm: exit 1. The saved board passes |
| C P2-3 ground pad without vias | New word `PadVias`. The vias are put in before routing and kept. A board without them is refused. `rp2040_core` asks for them | The finished board has the declared vias in the chip's pad 57; removing one is refused |
| C P2-4 spacing half enforced | Gaps are compared with the declared gap, less 0.025 mm for rounding | 0.20 mm under `Spacing(0.3)` is reported, with the measured gap |
| C P2-5 rules dropped silently | One pass over all words before anything is placed: unknown part, pin or side, and two rules that disagree, are refused, naming both | One refused case for each row of the finding |
| C P2-6, S P2-8 checks switched off | Connection, short-circuit and factory-limit checks cannot be loosened; unknown names are refused. Every loosened check is printed with its count and reason | Loosening `unconnected_items` is refused; a misspelt name is refused; a normal build lists them |
| S P2-1 added vias break a good board | The via step gets the board's own hole, copper and edge limits. Added vias that KiCad still rejects are taken out again | A bare hole beside a poured area gives no hole error; a via planted too close is removed |
| S P2-3 saved positions trusted | A saved file must have the right format and parts, and the fixed parts must be where the source says. The placement rules are measured again | The three cases of the finding are refused |
| S P2-4 two builds in one folder | A build holds a lock on its output folder; a second one is refused | Overlapping good and bad builds never give exit 0 for the bad one |
| S P2-5 processes left behind | Children run in their own process group, which is ended on time-out or stop. Placement workers end with their parent | Stopped in each phase, nothing is left after a few seconds |
| S P2-6 (C P3-4) exit codes | Unreadable or damaged files, time-outs and missing tools give a coded message and exit 2 | Each case; and a check that crashes no longer counts as "caught" |
| S P2-7 old report beside a new board | The previous result is removed first. A result is put in place only when complete. The report carries the board file's SHA-256 | After exit 2 there is neither a report nor a board |
| S P2-9 an edit loses all positions | Three parts. A change of lettering keeps positions and tracks. Any other change starts from the saved positions and moves only what must move. `--fresh` starts over | Changing "RST" keeps every position and track. A small circuit change moves nothing that need not move |

## Others, done at the same time because they are small

C P3-2 (two parts with different solid pins), C P3-3 (fewer than two free parts), C P3-5 and
S P3-5 (board test in the gate, tests for the via and repair steps), C P3-6 (help text),
S P3-1 (`--update-saved` alone), S P3-2 (saved file replaced in one step), S P3-3 (router log),
S P3-4 (as C P2-6).

## Not done, and now stated as limits

C P3-1: no word yet for an area that must stay free of copper, which an ESP32-S3 module's antenna
needs, and none for a part at a chosen point away from an edge. Any change that affects copper
still routes the whole board again; only positions are kept.
