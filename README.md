# public-research

## How Pauli signs reduce the number of calibrated qubits

[Paper](signed-frames/paper.pdf) · [Animation](signed-frames/signed_ring.mp4) · [Code and verification](signed-frames/) · [Elk Rock AI](https://elkrockai.com/research/)

On a six-qubit ring, knowing the signs of the measurement axes reduces the minimum number of calibrated sites from four to three. Across all 12,111 connected graph classes with three to eight vertices, knowing the signs reduced the minimum in 3,893 cases (32.14%).

![Three-qubit measurements on a ring give a product of +1. Adding the triangle changes the product to −1.](signed-frames/signed_ring.gif)

The animation compares two ideal graph states. Each reading can vary, but the product distinguishes this pair. The calibration counts use complete state information and allow all graph shapes.

The signed calibration search uses C, C++ and Python.

## How to run

On Linux with GNU Make, GCC, G++, GNU diff and Python 3.8 or later, run the following from the repository root.

    cd signed-frames
    make check

The check builds the two solvers, generates every connected graph class on three through eight vertices, and compares their results for each class. It compares the regenerated table and individual rows with the saved files, then independently counts the classes and checks the six-qubit measurement signs. No downloads or random seeds are required. [More about the checks and file formats](signed-frames/README.md).

## Notable findings and artifacts

The [counts](signed-frames/counts.csv) group graph classes by the number of sites saved. The [per-graph results](signed-frames/results.csv) include the first optimal set and number of optimal sets for each rule.

Build the [paper](signed-frames/paper.tex) by running `pdflatex paper.tex` twice inside `signed-frames` with a full TeX installation.

## Sources and attribution

Every paper, repository, dataset, model, and asset this project uses or builds on, with its authors, link, and license.
Code copied or adapted from elsewhere also names its source in a comment at the top of the file.

- Michael Shell and contributors, [IEEEtran 1.8b](https://ctan.org/pkg/ieeetran), LaTeX Project Public License 1.3. The included class retains its original license.
- The paper cites [Van den Nest, Dehaene and De Moor](https://doi.org/10.1103/PhysRevA.69.022316), [Vandré and coauthors](https://doi.org/10.1103/PhysRevA.111.052449), [Mhalla and Perdrix](https://arxiv.org/abs/1202.6551) and [Wu, Kampermann and Bruß](https://doi.org/10.1088/1751-8113/49/5/055302). No content from those papers is redistributed.

## Repo rules

This repo can be made public at any time, history included.

- No secrets: keys go in `.env` (untracked); `.env.example` lists the names only.
- No private information: cluster paths, host names, run logs, costs and personal notes go in `private/`, which is untracked and backed up outside git.
- Large data stays out of git; a script downloads it.
- Sources: add each new source to "Sources and attribution" in the commit that starts using it.
- Keep the real history: no squashing or force-pushing published commits.
