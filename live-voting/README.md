# Adaptive Voting and Weight Editing for Efficient Language Model Inference

[Three-page paper](paper.pdf) · [Measured results](data/timing.csv) · [Manuscript](paper/live.tex)

Qwen3-4B answered the same 40 questions under four policies with two sets of weights at three concurrency limits. The paper focuses on the two schedules using the same voting rule. The table also includes the fixed budget and a separate confidence-based policy for context.

Run python src/check.py from this folder to recompute the comparisons. Compile paper/live.tex twice with pdfLaTeX and IEEEtran to rebuild the paper. The data are selected fields from results_by_B in exp3_async_summary.json. Each row is one live batch. The file supports arithmetic checks, not regeneration of individual answers. The device field is blank where the original row lacks it.

The device changes across settings and each measurement was taken once. The smaller time difference between schedules needs replication. See the paper for methods and links to prior work.

## Animation

[Dark](voting_dark.mp4) · [Light](voting.mp4)

The opening compares the original and edited models with eight fixed attempts and independent adaptive voting. Each point represents a single 40-question batch. The signed multipliers come from the archived layer 27 extraction in data/edit.json and precede calibration. The live summary lacks a checksum for those directions.

The rank-two example uses two orthogonal cosine vectors of squared norm nine. Its filter is the inverse of the identity plus a scaled sum of their outer products. As the scale increases from zero to one, two selected columns contribute to all eighteen. These are illustrative values.

Run python src/animate.py with Pillow, matplotlib and FFmpeg. Set SANS, BOLD and ROMAN to font paths on systems without Segoe UI and Cambria. Outputs go to build/edit-film/.
