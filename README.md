# public-research

Public repository for released research code, experiments, and reproducible artifacts.

Who it is for: Researchers and engineers reproducing or building on published experiments and tools.

The signed calibration search uses C, C++ and Python.

## How to run

On Linux with GNU Make, GCC, G++, GNU diff and Python 3.8 or later, run the following from the repository root.

    cd signed-frames
    make check

The check builds the two solvers, generates every connected graph class on three through eight vertices, and compares their results for each class. It compares the regenerated table and individual rows with the saved files, then independently counts the classes and checks the six-qubit measurement signs. No downloads or random seeds are required. [More about the checks and file formats](signed-frames/README.md).

## Notable findings and artifacts

[Signed Pauli frames](signed-frames/paper.pdf). On a six-qubit ring, knowing the signs of the measurement axes reduces the minimum number of calibrated sites from four to three. The [counts](signed-frames/counts.csv) group graph classes by the number of sites saved. The [per-graph results](signed-frames/results.csv) include the first optimal set and number of optimal sets for each rule.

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
