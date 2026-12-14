# E07-R01 · PASS

[Rehearsal protocol](REHEARSAL.md) · [Checkpoints](E07-R01) · [Cell inventory](E07-R01/summary.json) · [Checksums](E07-R01/sha256.json)

Registration `e18046e` used the six-vertex development sector. The supervised batch took 85.80 seconds. The seven-vertex holdout remains closed.

63 COMPLETE

## Agreement with E04

The archive column covers each observation and all five final diagnostics. The two dense columns compare a separate spectral solution for the two-triangle start with the new trajectories. Errors are absolute in fraction units for probabilities and means.

| Arm | Cells | Mean seconds per cell | Max archive error | Dense probability error | Dense mean error |
|---|---:|---:|---:|---:|---:|
| zero | 21 | 4.5538 | 0 | 1.19e-13 | 1.62e-14 |
| gauge | 21 | 4.5508 | 0 | 1.44e-13 | 3.13e-14 |
| quarter | 21 | 4.5773 | 0 | 8.52e-14 | 4.11e-15 |

The largest pure-gauge discrepancy was 1.79e-13 for orbit probabilities and 3.6e-14 for integrated means. The paired calculation reproduced the E04 RMS of 0.270988 percentage points. This is a development replay using the same solver.

## Timing sensitivity

The [original screen](results.md) assumed 4.5760 seconds per start. With the same scaling factor, 33 waves and 25% allowance, the two-hour budget breaks even at 4.6411 seconds. Substituting the slower mean of the two primary arms gives **7,101 seconds**.

This post-run calculation does not change the frozen screen. Cell times include native setup, evolution and compression through the raw file flush. They omit wave waits, controller setup and final analysis. Per-cell rebuild cost, cache effects and adaptive subdivision may scale differently. A new end-to-end resource check is needed before launch.

## Recovery

Each cell directory contains its compressed output and a terminal record. Use `.venv/bin/python -m e07.rehearsal --inventory` to inspect checkpoints without executing trajectories. A directory without a published result counts as interrupted. Missing directories count as unstarted. A checksum mismatch stops inspection. There is no automatic resume.

Run `.venv/bin/python -m e07.rehearsal --verify` for archive and numerical replay.
