# K. Allure

Website for K. Allure — nails, brows and lashes, inside Skinera, 1 Cathedral Street, Enniscorthy, Co. Wexford.

A small Flask site: five pages (Home, Nails, Brows & Lashes, About & Visit, Privacy), prices that mirror the Timely booking page, SEO structured data, and a Christmas theme that switches itself on from 1 November to 26 December. Bookings are handled by Timely; there is no database or login.

## Run it locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Then open http://localhost:5001.

## Where to change things

Everything editable lives at the top of `main.py`:

- `SERVICES` — the price list (keep in step with Timely)
- `TREATMENTS` — the treatment cards on the Nails and Brows & lashes pages
- `REVIEWS`, `FAQS`, `WORK` — reviews, questions and portfolio photos
- `VOUCHER_URL` — set once gift vouchers are on sale in Timely
- `EMAIL`, `INSTAGRAM_URL`, `FACEBOOK_URL`, `BOOKING_URL`
- `KAROLINA_PHOTO`, `ADDRESS`, `NEIGHBOURS`

Photos go in `static/img/` (portfolio work in `static/img/work/`).

## Publishing the live site

The live site is plain files in `docs/`, served by GitHub Pages at kallure.ie.

After any change to the site:

```bash
python freeze.py          # rebuilds docs/ from the Flask site
git add -A
git commit -m "Describe the change"
git push
```

GitHub Pages republishes within a couple of minutes. The Christmas theme and
gift vouchers switch themselves on and off by date (1 November to 26 December),
so there's no need to rebuild for that.

The domain is set in two places: `DOMAIN` at the top of `freeze.py`, and the
DNS records at Blacknight pointing to GitHub Pages.
