# Board from source: fix plan, round 2

*Answers [WyredBoardSource-ReviewCode-2.md](./WyredBoardSource-ReviewCode-2.md) (C) and
[WyredBoardSource-ReviewState-2.md](./WyredBoardSource-ReviewState-2.md) (S). Both said NO-GO:
three blocking findings, all called local by the reviewers. All are accepted. Scope as in
[round 1](./WyredBoardSource-RemPlan.md).*

| Finding | What changes | How we know it is closed |
|---|---|---|
| C R2-P2-1 KiCad only warns about some factory limits | The project that KiCad checks always has every firm check as an error. `PadVias` refuses a pin with a hole of its own | Two holes that overlap, a hole on a hole, and a via in a pin's hole: exit 1 each. Every firm check is "error" in the project |
| S R2-P2-1 (C R2-P3-1) mistakes in the source give exit 1 | Any mistake in the board's file gives `LAYOUT_SOURCE` with file and line. A saved position must be a real number. Anything unforeseen ends with exit 2 | The five cases of each report: exit 2 with a code |
| S R2-P2-2 `--out` and `--saved` the same folder | Refused before anything is removed, also through a link | Both commands: exit 2, and the saved file unchanged byte for byte |

Not blocking, done in the same patch:

- C R2-P3-2: the pin-name test now fails with the old sliding.
- C R2-P3-3: negative sizes and reversed ranges are refused.
- C R2-P3-4: the USB lengths in the design are corrected.
- S R2-P3-1: widths are measured on the finished board, with KiCad's own signal names.
- S R2-P3-2: a test board with loose copper beside a hole, and a stand-in router with a real
  session file, take the whole routing loop through widening, joining and pruning.
