# Weight Editing and Adaptive Voting for Multi-Rollout Reasoning

[Three-page paper](paper.pdf) · [Measured results](data/timing.csv) · [Manuscript](paper/live.tex)

Qwen3-4B answered the same 40 questions under four policies with two sets of weights at three concurrency limits. The paper derives the weight update and compares eight fixed rollouts with adaptive voting capped at eight. It reports batch measurements, with no single-rollout or training benchmark. The table also includes the fixed budget and a separate confidence-based policy for context.

Run python src/check.py from this folder to recompute the comparisons. In paper/, run python make_hero.py > hero.tex in a UTF-8 shell, then run pdflatex live.tex twice with IEEEtran installed. The data are selected fields from results_by_B in exp3_async_summary.json. Each row is one live batch. The file supports arithmetic checks, not regeneration of individual answers. The device field is blank where the original row lacks it.

The device changes across settings and each measurement was taken once. The smaller time difference between schedules needs replication. See the paper for methods and links to prior work.

## Animation

[Dark](voting_dark.mp4) · [Light](voting.mp4)

The opening compares the original and edited models with eight fixed attempts and independent adaptive voting. Each point represents a single 40-question batch. The signed multipliers come from the archived layer 27 extraction in data/edit.json and precede calibration. The live summary lacks a checksum for those directions.

The rank-two example uses two orthogonal cosine vectors of squared norm nine. Its filter is the inverse of the identity plus a scaled sum of their outer products. As the scale increases from zero to one, two selected columns contribute to all eighteen. These are illustrative values.

Run python src/animate.py with Pillow, matplotlib and FFmpeg. Set SANS, BOLD and ROMAN to font paths on systems without Segoe UI and Cambria. Outputs go to build/edit-film/.
