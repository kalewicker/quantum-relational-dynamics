# E07-F02 · Synthetic end-to-end wave

Engineering screen only. No graph inputs, seven-vertex enumeration, target operator or scientific cells. E07-F01 and R01 remain unchanged. Freeze the code before the large wave. Validate the shared trajectory code on the development sector, a 5,005-row synthetic fixture, malformed inputs, and existing batch failure tests. Keep the native census and graph limits unchanged.

## Fixed workload

One wave of four independent processes at length 116,280. Each constructs a sparse circulant after a fixed shuffle (MT19937 seed 417), with a diagonal of 56 and 62 off-diagonals. Distances 1–6 have magnitude 0.5, distances 7–31 have magnitude 1. Cross roots 0 and 1 with phase switches 0 and 1. Use negative weights with phase ±0.17 times squared distance when enabled. Check every transpose partner for Hermiticity. This synthetic operator probes irregular memory access and a different spectrum. It cannot predict the actual graph spectrum, step count, construction cost or locality.

Use the shared census routine for reachability, 40-vector Lanczos, 321 output times, integration over 10–20, energy checks and reversal to the initial vector. Use 65 synthetic bins by row modulo 65. Assign observable 0.8 to every fourth bin starting at zero and 1 elsewhere. Require every row reachable, full finite output, correct identity, norm ≤1e-9, energy ≤1e-8, mass error ≤3e-9, estimated defect ≤1.01e-10, reversal ≤1e-7. Record all three trapezoid errors as engineering diagnostics only. No synthetic response statistic. Archive each worker through the R01 checkpoint path, read all four archives and repeat their validation inside the timed wave.

## Resource decision

Consume on E07-F02 directory creation. One 1,800-second process-group deadline. Preflight four F01 worker estimates and 512 MiB controllers against min(4 GiB, 40% RAM). Time from supervisor launch through child exit, covering startup, construction, audits, synchronization, compression, checkpointing and readback. Exclude outside supervisor closeout and subsequent verification. Sum the four native RSS high-water marks plus both Python process peaks, in bytes after platform conversion. This conservative proxy can double-count shared pages and nonconcurrent peaks. It is not an enforced system memory limit.

Project 33 full waves including the partially filled final wave and retain the F01 25% allowance. More than 7,200 seconds or a peak sum above the memory cap gives RESOURCE_LIMIT. Otherwise WITHIN_ESTIMATE. Report the raw wave, projection without allowance, component timings and comparison with F01. One wave cannot quantify timing variability. A timeout or incomplete output cannot establish feasibility. Retain incomplete and unstarted cells without retries. Neither outcome authorizes confirmation.
