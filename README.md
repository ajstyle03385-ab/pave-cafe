# Pavé Cafe — website

Static website for Pavé Cafe: home page and full menu, with Book a Table and Become a Member forms.

- `site/` — the website itself (upload this folder to any static host).
- `settings.json` — the website and software addresses, the branch id the forms write to, phone, address and
  hours. The build writes `site/assets/config.js` from it. The software must list this website's address in its
  `WEBSITE_ORIGINS` setting and the branch in `WEBSITE_BRANCHES`.
- `DEPLOY.md` — how to put the website live, and what is still needed first.
- `menu.json` — the menu (names, prices, descriptions, photos). After changing it or `settings.json`, rebuild:

  ```bash
  python3 tools/build_site.py
  ```

- `credits.txt` — photo credits (all photos from Unsplash, free for commercial use).

Run it locally:

```bash
python3 -m http.server 8090 --directory site
```
