# When can Qwen3 stop sampling answers?

[Paper](paper.pdf) · [Animation](dark.mp4) · [Light version](light.mp4) · [Aggregate results](data/results.json)

On 160 questions, replaying adaptive voting with edited weights used 20.9% fewer generated tokens than replaying the same rule with original weights. Against eight original attempts the reduction was 55.7%. Four edited attempts cost slightly less than adaptive voting and scored 1.19 percentage points lower.

The scorer grouped equivalent answers and assigned group credit across all eight attempts before replay. Future answers could affect an earlier score or grouping. The size of this effect is unknown. These estimates do not establish live savings or improved accuracy.

## Check the arithmetic

Run python src/render.py here with Pillow and FFmpeg installed and a build directory present. Set REGULAR and BOLD to font paths if Segoe UI is unavailable. The script checks the three token means and savings and renders both films. Run pdflatex paper.tex from paper with IEEEtran installed to rebuild the paper.

The data file contains the two overall policy tables from raw_results_slot3_combined.json, scored_2x2_160q, overall, arms. These aggregates support arithmetic checks only. They omit individual generations and model weights.

## Sources

- [Aggarwal et al., Adaptive-Consistency](https://arxiv.org/abs/2305.11860)
- [Fang et al., AlphaEdit](https://arxiv.org/abs/2410.02355)
- [Huang et al., Manifold Steering](https://arxiv.org/abs/2505.22411)
- [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B), [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500), [MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro)
