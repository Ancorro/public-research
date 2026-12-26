# Signed Pauli frames

[Paper](paper.pdf) · [Animation](signed_ring.mp4) · [Source code](src/) · [Data](data/) · [Research index](../)

The two ideal graph states below have identical entropies for every subset of qubits. Each measurement can vary, but the product of the three outcomes distinguishes this pair. The full calibration search allows all graph shapes and assumes complete state information.

<img src="signed_ring.gif" width="400" alt="The product changes from +1 on the ring to −1 when a triangle joins the measured sites.">

## Reproduce the results

Run `make check` in this directory on Linux with GCC, G++, GNU Make, GNU diff and Python 3.8 or later. Leave assertions enabled. The program reports progress every 500 graphs. A successful run exits with status zero.

Generated files go into `build/`. No downloads or random seeds are needed.

## What the checks cover

1. The generator starts with one edge. It adds a vertex with every possible nonempty neighbor set and uses [canonical.c](src/canonical.c) to retain one labeling per graph. Every connected graph can be built in this order along a spanning tree.
2. [reproduce.cpp](src/reproduce.cpp) tests connectivity and independently checks for duplicates by trying all permutations within equal degree groups. [verify.py](src/verify.py) counts the expected classes using Burnside's lemma. It averages the number of graphs fixed by each vertex permutation, then subtracts the multisets of smaller connected components. This check uses no saved graph counts.
3. [calibration.c](src/calibration.c) runs the original search in increasing order of calibration set size. It excludes sets that miss a vertex of degree at least two and all its neighbors, then checks the remaining local Clifford transformations by binary matrix operations.
4. The second solver in [reproduce.cpp](src/reproduce.cpp) uses the same graph representatives. It reduces signed Pauli generators directly, without the first solver's pruning. Each site has three choices for its new X coordinate. The other binary choice is fixed by removing diagonal entries. For each changed graph H, an X correction x determines the required Z correction as the generator signs plus Hx modulo two. The solver records which sites can remain unchanged and marks all subsets of those sites as ambiguous. It compares both minima, both first optimal sets and both counts of optimal sets with the original solver.
5. The ring tests check both minima and the alternating set. The Python test checks the sign on all 64 computational basis amplitudes for each of the two graphs.

## Data

- [counts.csv](data/counts.csv) is the paper's table. The savings equal the axis minimum minus the signed minimum. The regenerated file is reproduced.csv.
- [reference.json](data/reference.json) contains the two separate histograms of minima by graph size from the original experiment.
- [results.csv](data/results.csv) records the new per-graph output. The regenerated file is graphs.csv. The edges column encodes the upper triangle in row order, starting with bit zero for edge (0,1). The axis and signed columns are minima. The mask columns encode the smallest optimal mask, with bit i selecting site i. The sets columns count all optimal masks.

The original search saved aggregate results. The per-graph comparison is between the two solvers in this package. Both assume ideal graph states and local Clifford changes of frame.

## Build the paper

With a full LaTeX installation, run `make paper` here to compile [the manuscript](paper/paper.tex) and [the diagram](paper/ring.tex) into `build/paper.pdf`. The published PDF stays unchanged.

## Sources and attribution

- Michael Shell and contributors, [IEEEtran 1.8b](https://ctan.org/pkg/ieeetran), LaTeX Project Public License 1.3. The included class retains its original license.
- The paper cites [Van den Nest, Dehaene and De Moor](https://doi.org/10.1103/PhysRevA.69.022316), [Vandré and coauthors](https://doi.org/10.1103/PhysRevA.111.052449), [Mhalla and Perdrix](https://arxiv.org/abs/1202.6551) and [Wu, Kampermann and Bruß](https://doi.org/10.1088/1751-8113/49/5/055302). No content from those papers is redistributed.
