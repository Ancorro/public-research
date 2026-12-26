# Adding a study

Add one directory per study and link it from the research index. Keep published paper and animation URLs stable.

- Keep the overview, build instructions, references and limitations in the study README.
- Use `paper/` for manuscript sources, `src/` for code and `data/` for reference results.
- Write generated files to `build/`. Include a reproducible check against the published data.
- Credit each source in the study README when adding it. Include author, link and license for reused material. Identify adapted code in the source file.
- Keep secrets in an untracked `.env` and list only variable names in `.env.example`. Keep private information, machine paths and logs in the ignored `private/` folder.
- Supply a download script for large datasets. Preserve published commit history.
