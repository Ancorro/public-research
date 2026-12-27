# Public research

Papers, code and reproducible results by Steven Cleasby-Mayeda · [Elk Rock AI](https://elkrockai.com/research/)

## Quantum information

### [How Pauli Signs Reduce the Number of Qubits Needed for Graph State Calibration](signed-frames/)

Knowing the signs of the measurement axes reduces the number of sites needed to identify a six-qubit ring from four to three. Across 12,111 connected graph classes with three to eight vertices, 3,893 required fewer calibrated sites (32.14%).

[Read the paper](signed-frames/paper.pdf) · [Watch the animation](signed-frames/signed_ring.mp4) · [Reproduce the study](signed-frames/#reproduce-the-results) · [Browse the data](signed-frames/data/)

<img src="signed-frames/signed_ring.gif" width="360" alt="Three measurements on a six-qubit ring have product +1. Adding a triangle changes the product to −1.">

## Language models

### [When can Qwen3 stop sampling answers?](voting/)

In a replay of 160 questions, a weight edit reduced generated tokens by 20.9% with adaptive voting already enabled. [Paper](voting/paper.pdf) · [Animation](voting/dark.mp4) · [Results and limits](voting/)

## Repository guide

Each study has its own directory with the paper, source code, data, instructions and references. See [contributing](CONTRIBUTING.md) for the layout and [the license](LICENSE) for reuse terms.

## Sources and attribution

The [signed calibration bibliography](signed-frames/README.md#sources-and-attribution) lists the research papers and the separately licensed IEEEtran class used in this study.
