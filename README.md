# Public research

Papers, code and reproducible results by Steven Cleasby-Mayeda · [Elk Rock AI](https://elkrockai.com/research/)

## Quantum information

### [How Pauli Signs Reduce the Number of Qubits Needed for Graph State Calibration](signed-frames/)

Knowing the signs of the measurement axes reduces the number of sites needed to identify a six-qubit ring from four to three. Across 12,111 connected graph classes with three to eight vertices, 3,893 required fewer calibrated sites (32.14%).

[Read the paper](signed-frames/paper.pdf) · [Watch the animation](signed-frames/signed_ring.mp4) · [Reproduce the study](signed-frames/#reproduce-the-results) · [Browse the data](signed-frames/data/)

<img src="signed-frames/signed_ring.gif" width="360" alt="Three measurements on a six-qubit ring have product +1. Adding a triangle changes the product to −1.">

## Language models

### [Weight Editing and Adaptive Voting for Multi-Rollout Reasoning](live-voting/)

With eight tries per question, weight editing reduced mean output length by 14.8%. With adaptive voting, the edited model used 125 tries across 40 questions, down from 320. [Paper](live-voting/paper.pdf) · [Measurements and checks](live-voting/)

## Repository guide

Each study has its own directory with the paper, source code, data, instructions and references. See [contributing](CONTRIBUTING.md) for the layout and [the license](LICENSE) for reuse terms.

## Sources and attribution

The [signed calibration bibliography](signed-frames/README.md#sources-and-attribution) lists the research papers and the separately licensed IEEEtran class used in this study.
