# E07-S01 · Start-specific symmetry reduction

Engineering equivalence on the six-vertex development archive only. The F02 resource limit stands. Preserve both native size guards. No holdout graph generation, seven-vertex execution or scientific inference.

## Construction

For each ordinary basis start enumerate the permutations fixing its labeled edge set. Partition all labeled states into orbits of this subgroup, ordered by minimum combinadic rank. The root is a singleton. Each column of P is the indicator of one orbit divided by the square root of its size. The columns are orthonormal. For row orbit a, choose its minimum representative i and compute

    B[a,b] = sqrt(size[a]/size[b]) * sum(H[i,j] for j in b).

Include intra-orbit transitions with the diagonal. Check Hermiticity and every entry of HP−PB to 1e-12 absolute. Hence the evolution of the ordinary start stays in the projected subspace up to numerical error. Each block must have a constant destination graph type and observable. Accumulate the squared reduced amplitudes by type without an additional multiplicity factor. Keep the original labeling weights across starts.

Check the subgroup order by orbit-stabilizer and the dimension by a separate edge-cycle Burnside calculation for every start. Require total dimension 36,759 per arm, full reachability in each reduced space and a singleton root. Before registration compare all native reduced matrices for four- and five-vertex starts in all three arms against P*HP constructed from the full operator. The native and projected checks share the Hamiltonian implementation.

## Frozen run

Verify R01 before opening the output directory. Use the R01 schedule, settings, four workers, 1,536 MiB estimate against min(4 GiB, 40% RAM), and 1,800 seconds from directory creation through supervised exit. Consume on creation. Retain checkpoints and the status of all 63 cells, including failures and unstarted cells. No retries. Compute zero and pure gauge first. Require both to pass before π/4. The full native Hamiltonian is still built per process for the operator audit. Record the actual reduced block count in each trajectory tail followed by one extra line containing subgroup order, dimension, maximum intertwining error and Hermiticity error.

Apply E04 numerical checks for the three arms with reachability relative to each expected dimension, including the independent dense two-triangle fixture, gauge null, population and time-grid checks. Require every destination probability at all 321 times and every integrated largest-component mean to match R01 within 1e-10 absolute. Require the same primary classification and paired RMS within 1e-10. Report any failures and block equivalence if any check or replay fails. Solver step counts and truncation diagnostics must pass their own limits but need not be identical. Archive all diagnostics, raw time series, hashes and timings.

Compare observed supervised wall time and sum of cell times with R01 descriptively. These are separate runs, not a controlled timing trial or confirmation forecast. A pass permits planning a separate resource screen only.
