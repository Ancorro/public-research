# public-research

Public repository for released research code, experiments, and reproducible artifacts.

Who it is for: Researchers and engineers reproducing or building on published experiments and tools.

Built with: Python and project-specific scripts documented in each subdirectory.

## How to run

Each project or experiment added to this repository includes its own setup and run instructions.

## Notable findings and artifacts

Notable findings and reproducible artifacts will be listed and linked here as projects are added.

## Sources and attribution

Every paper, repository, dataset, model, and asset this project uses or builds on, with its authors, link, and license.
Code copied or adapted from elsewhere also names its source in a comment at the top of the file.

- No external sources added yet.

## Repo rules

This repo can be made public at any time, history included.

- No secrets: keys go in `.env` (untracked); `.env.example` lists the names only.
- No private information: cluster paths, host names, run logs, costs and personal notes go in `private/`, which is untracked and backed up outside git.
- Large data stays out of git; a script downloads it.
- Sources: add each new source to "Sources and attribution" in the commit that starts using it.
- Keep the real history: no squashing or force-pushing published commits.
