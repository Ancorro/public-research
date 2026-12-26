# Reproducing the signed calibration search

Run `make check` in this directory on Linux with GCC, G++, GNU Make, GNU diff and Python 3.8 or later. Leave assertions enabled. The program reports progress every 500 graphs. A successful run exits with status zero.

## What the checks cover

1. The generator starts with one edge. It adds a vertex with every possible nonempty neighbor set and uses [canonical.c](canonical.c) to retain one labeling per graph. Every connected graph can be built in this order along a spanning tree.
2. [reproduce.cpp](reproduce.cpp) tests connectivity and independently checks for duplicates by trying all permutations within equal degree groups. [verify.py](verify.py) counts the expected classes using Burnside's lemma. It averages the number of graphs fixed by each vertex permutation, then subtracts the multisets of smaller connected components. This check uses no saved graph counts.
3. [calibration.c](calibration.c) runs the original search in increasing order of calibration set size. It excludes sets that miss a vertex of degree at least two and all its neighbors, then checks the remaining local Clifford transformations by binary matrix operations.
4. The second solver in [reproduce.cpp](reproduce.cpp) uses the same graph representatives. It reduces signed Pauli generators directly, without the first solver's pruning. Each site has three choices for its new X coordinate. The other binary choice is fixed by removing diagonal entries. For each changed graph H, an X correction x determines the required Z correction as the generator signs plus Hx modulo two. The solver records which sites can remain unchanged and marks all subsets of those sites as ambiguous. It compares both minima, both first optimal sets and both counts of optimal sets with the original solver.
5. The ring tests check both minima and the alternating set. The Python test checks the sign on all 64 computational basis amplitudes for each of the two graphs.

## Data

- [counts.csv](counts.csv) is the paper's table. The savings equal the axis minimum minus the signed minimum. The regenerated file is reproduced.csv.
- [reference.json](reference.json) contains the two separate histograms of minima by graph size from the original experiment.
- [results.csv](results.csv) records the new per-graph output. The regenerated file is graphs.csv. The edges column encodes the upper triangle in row order, starting with bit zero for edge (0,1). The axis and signed columns are minima. The mask columns encode the smallest optimal mask, with bit i selecting site i. The sets columns count all optimal masks.

The original search saved aggregate results. The per-graph comparison is between the two solvers in this package. Both assume ideal graph states and local Clifford changes of frame.

AI-sourced: Assisted by AI agents.
