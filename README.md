# Pavé Cafe — website

Static website for Pavé Cafe: home page and full menu, with Book a Table and Become a Member forms.

- `site/` — the website itself (upload this folder to any static host).
- `site/assets/config.js` — the one place to set the restaurant software's address (`apiBase`) and the branch id
  the forms write to. The software must list this website's address in its `WEBSITE_ORIGINS` setting and the
  branch in `WEBSITE_BRANCHES`.
- `menu.json` — the menu (names, prices, descriptions, photos). After changing it, rebuild the pages:

  ```bash
  python3 tools/build_site.py
  ```

- `credits.txt` — photo credits (all photos from Unsplash, free for commercial use).

Run it locally:

```bash
python3 -m http.server 8090 --directory site
```
