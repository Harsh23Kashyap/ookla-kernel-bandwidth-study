# Data and licenses

## Data

- Ookla open data, mobile performance tiles, 2022 Q1 parquet, from the public bucket ookla-open-data.s3.amazonaws.com (anonymous HTTPS; exact URL in FEASIBILITY.md). License CC BY-NC-SA 4.0. sha256 2a1981a5954e2d9d521e40f21ef91fc059076195c6da39cc03732bf6c6b84310. The parquet itself is not shipped in this package; it sits in a shared local cache outside the package.
- Derived files under CC BY-NC-SA 4.0 because they come from the tiles: results/eval/*/seed*.json, results/rerun/eval/, results/dev/, website/public/data.json and the built copy in website/dist/.
- Use is non-commercial research. Attribute Ookla as the ookla-open-data repository README asks.

## Paper

- arXiv 2311.05641v1. The PDF and TeX source are kept in private/ and are not redistributed. Only numbers quoted from its tables appear in public files, with the table cited.

## Code

- Our code: MIT (LICENSE). The paper released no code; nothing from the authors is copied.
- Python dependencies (numpy, pandas, pyarrow, scipy, scikit-learn, pytest) are installed from PyPI through environment/uv.lock under their own licenses (BSD-3-Clause, Apache-2.0, MIT); none are vendored.
- Website build tools (Vite, TypeScript): see THIRD_PARTY_NOTICES.md.
