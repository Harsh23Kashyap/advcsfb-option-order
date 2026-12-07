# Site: swap ladder

A static site for this study. It reads only `public/data.json`, which `build/project_data.py` writes from results that passed validation and whose file hashes still match.

- Build: `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json and assets). The base path comes from the `SITE_BASE` variable in vite.config.ts; the default is relative.
- Check the projection: `npm run check` compares every field of `dist/data.json` back to claims.json and the results files.
- Check an exported case: `python3 tools/check_export.py <file>` from the package folder.
- Design notes: UI-SPEC.md, palette.json (declared contrast pairs), design-entry.json and UNSLOP_REVIEW.md.
