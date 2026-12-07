# Third-party notices

## Design method

- Unslop, by Damir Sokolovsky (https://heydamir.design/unslop), licensed CC BY 4.0, commit 620163e. The site's design review followed its signs list and passes (website/UNSLOP_REVIEW.md). No Unslop text, code or images are copied into the site.

## Build tools (not shipped in website/dist)

- Vite 7.3.8, MIT license.
- Rollup 4.69.2, MIT license (used by Vite).
- esbuild 0.28.2, MIT license (used by Vite).
- TypeScript 5.9.3, Apache License 2.0 (type check only).

The built site contains only this study's own code and data.

## Python dependencies (environment/uv.lock, not shipped in this package)

Versions as installed in environment/.venv on 2 Dec 2026; license fields read from each package's METADATA.

- numpy 2.3.5, BSD License (classifier).
- scipy 1.18.1, BSD License (classifier).
- scikit-learn 1.9.1, BSD-3-Clause.
- joblib 1.6.0, BSD-3-Clause; threadpoolctl 3.8.0, BSD-3-Clause (used by scikit-learn).
- pytest 9.0.2, MIT; pluggy 1.7.0, MIT; iniconfig 2.3.1, MIT; packaging 26.4, Apache-2.0 OR BSD-2-Clause; pygments 2.21.0, BSD-2-Clause (test runner only).
- cloudpickle 3.1.3, BSD-3-Clause; narwhals 2.30.0, MIT (installed in the environment; this study's code imports neither).

No third-party source file is copied into this package.
