# Study site

One page: the thesis question and result, our rerun with libsvm defaults, our tuned linear SVM extension, a mailbox inspector with a case-record export, and the checks on our run.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` builds `public/data.json` from the validated run only.
- `npm run check` compares every field of `dist/data.json` back to claims.json and the run's analysis.json.
- `python3 tools/check_export.py <case-record.json>` checks a downloaded case record against data.json.
- Design decisions: UI-SPEC.md. Palette ratios: palette.json.
