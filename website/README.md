# Website

Static study site. Build: `npm ci && npm run build` (writes `dist/` from `public/data.json`, which `build/project_data.py` makes from validated results). Check: `npm run check`, then `node ../../../toolkit/qa/qa.mjs ..` from this folder. Exports are checked by `python3 website/tools/check_export.py <file>` run from the package folder.
