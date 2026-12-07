# Website live karna (deploy)

Website sirf files hain (`site/` folder): koi server program nahi chahiye. Book a Table aur Become a Member
ke forms restaurant software (restaurant-app) mein jaate hain, is liye **pehle software live ho, phir website**.

## 1. Pehle yeh faisle aur maloomat chahiye

| Kya | Kahan lagta hai | Abhi |
|---|---|---|
| Website ka address (domain) | `settings.json` → `site_url` | ✓ `https://pavecafe.com` (domain aur hosting dono Hostinger par) |
| Software ka address: `https://pos.pavecafe.com` (taye hua) | `settings.json` → `api_base` | `http://127.0.0.1:3001` jab tak software wahan live na ho |
| Email: `info@pavecafe.com` | `settings.json` → `email` | ✓ website par; hPanel → Emails mein mailbox banana baqi |
| Pavé branch ki id, live software mein (Admin → Branches) | `settings.json` → `branches` aur software ka `WEBSITE_BRANCHES` | `pave-cafe` (laptop wali) |
| Phone / WhatsApp number | `settings.json` → `phone` | `+92 3XX XXXXXXX` |
| Asli address | `settings.json` → `address`, `map_query` | "Your street address" |
| Timings | `settings.json` → `hours_short`, `hours` | Home page ke upar "Open daily · 12 pm – 1 am" likha hai, neeche "Mon–Thu 12 am tak" — dono mein aik hi sach likhein |
| Asli photos (dummy Unsplash ki jagah) | `images/photos/...` same naam se | dummy |

`settings.json` badalne ke baad hamesha:

```bash
python3 tools/build_site.py
```

Jab tak kuch khali ho, yeh command batati hai: `Not ready to go live, settings.json still needs: ...`

## 2. Software (restaurant-app) mein website ki settings

Software jahan bhi chale (Hostinger VPS ki `deploy/.env`, ya Hostinger Web App ke Environment variables), wahan:

| Naam | Value |
|---|---|
| `WEBSITE_ORIGINS` | Website ka exact address, `www` wala bhi: `https://pavecafe.com,https://www.pavecafe.com` |
| `WEBSITE_BRANCHES` | Pavé branch ki id, e.g. `pave-cafe` |

In ke baghair software website ke forms ko `refused` keh deta hai. Software ka branch `client/multi-branch`
hai (website forms us mein shamil hain). Software lagane ke qadam: restaurant-app ki `DEPLOY.md`, section 6 ya 7.

## 3. Website upload karna

`site/` folder ke **andar** ki sab cheezein upload karein (folder khud nahi), `.htaccess` samait.

**Hostinger (Web Hosting)**: hPanel → Websites → domain → **File Manager** → `public_html` → pehle wali files
hata kar `site/` ka sab kuch upload. Ya **Git** (hPanel → Advanced → Git) se yeh repo jorein, lekin us mein
website `site/` folder ke andar hai, is liye File Manager zyada seedha hai. Phir hPanel → **SSL** on karein.

**Koi bhi aur static host** (Cloudflare Pages, Netlify, GitHub Pages): "publish/output directory" = `site`,
build command khali. `.htaccess` wahan kaam nahi karta, baqi sab chalta hai.

## 4. Live hone ke baad check

1. `https://<website>` aur `https://<website>/menu.html` khulein, photos aayein, `https://<website>/xyz` par "Page not found".
2. Book a Table bhejein → software mein Cashier → Book a Table mein "Requested" aaye. Confirm karke table dein.
3. Become a Member bhejein → software ke Customers mein `MEM-…` aaye. Wahi number dobara bhejein → "already a member".
4. Google Search Console mein `https://<website>/sitemap.xml` dein (tab banta hai jab `site_url` bhara ho).

Kuch bhi `Could not send` dikhaye to: `api_base` https wala aur sahi hai? software ke `WEBSITE_ORIGINS` mein website
ka bilkul wahi address (https, www ya bina www) likha hai? `WEBSITE_BRANCHES` mein sahi branch id hai?
