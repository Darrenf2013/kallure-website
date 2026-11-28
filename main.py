import os
from datetime import date
from flask import Flask, render_template, redirect, url_for, request, Response

app = Flask(__name__)

# Only answer requests for these host names, so canonical links, the sitemap and
# robots.txt can't be pointed at another site. freeze.py sets the live domain.
app.config['TRUSTED_HOSTS'] = os.environ.get('TRUSTED_HOSTS', 'localhost,127.0.0.1').split(',')

BOOKING_URL = "https://bookings.gettimely.com/kallurenailslashesbrows/book"
FACEBOOK_URL = "https://www.facebook.com/nailsbykarolina2/"
# Karolina's email, shown in the footer, on About & Visit and in the privacy notice
EMAIL = "Kkaorlina@gmail.com"
# Karolina's Instagram
INSTAGRAM_URL = "https://www.instagram.com/k.allure___/"

# Timely's voucher shop for K. Allure. It works once Karolina sets up gift
# vouchers in Timely with "sell online" switched on. Until then this stays None
# and the voucher button sends people to Facebook to message her instead.
# When ready: "https://book.gettimely.com/GiftVoucher/Purchase/314548"
VOUCHER_URL = None


ADDRESS = {
    "venue": "Skinera",
    "street": "1 Cathedral Street",
    "town": "Enniscorthy",
    "county": "Co. Wexford",
    "eircode": "Y21 TE27",
    "country": "IE",
}

# Karolina rents her own room inside the Skinera salon. Skinera and the other
# self-employed practitioners in the building are separate businesses.
# Fill in a url when you have one and it becomes a link on the page.
NEIGHBOURS = [
    {"name": "Skinera", "offer": "aesthetics, laser treatments and glowing skin",
     "url": "https://www.instagram.com/skinera_beautysalon/"},
    {"name": "Runa Massage", "offer": "body and face massage and lymphatic drainage",
     "url": "https://www.instagram.com/runa.massage"},
    {"name": "An independent acupuncturist", "offer": None, "url": None},
]

# Mirrors the Timely booking page (the source of truth). Last checked 2026-11-08.
SERVICES = [
    {
        "name": "Nails",
        "intro": "BIAB and gel nail extensions in Enniscorthy, with detailed prep, cuticle care and a flawless finish in your chosen colour, French tip or custom nail art.",
        "prices": [
            ("BIAB fresh set", "1 hr", "€40"),
            ("BIAB refill & plain colour", "1 hr 30 min", "€45"),
            ("BIAB refill & French tip", "1 hr 45 min", "€50"),
            ("BIAB refill & nail art", "1 hr 45 min", "€50"),
            ("Gel extensions, short to medium", "2 hr", "€55"),
            ("Gel extensions, medium to long", "2 hr 15 min", "€60"),
            ("Gel extensions refill, short to medium", "2 hr", "€50"),
            ("Gel extensions refill, medium to long", "2 hr 15 min", "€55"),
            ("French tip add-on", "15 min", "€5"),
            ("Nail art", "15 min", "Varies"),
            ("Nail repair", "10 min", "€5"),
            ("BIAB removal", "1 hr", "€15"),
            ("Gel extensions removal", "1 hr 10 min", "€20"),
        ],
    },
    {
        "name": "Brows",
        "intro": "Brow lamination, wax and tint, and hybrid tint for fuller, defined brows shaped to suit your face.",
        "prices": [
            ("Brow wax & tint", "30 min", "€20"),
            ("Brow wax", "20 min", "€10"),
            ("Brow tint", "20 min", "€10"),
            ("Brow wax & hybrid tint", "30 min", "€25"),
            ("Brow lamination", "1 hr", "€50"),
            ("Brow maintenance", "45 min", "€35"),
        ],
    },
    {
        "name": "Lashes",
        "intro": "Lash lifts, Korean lash lifts and lash tints for a lifted, mascara-free look that lasts 6 to 8 weeks.",
        "prices": [
            ("Lash lift", "1 hr", "€50"),
            ("Korean lash lift", "1 hr 10 min", "€55"),
            ("Lash tint", "30 min", "€15"),
        ],
    },
]

# Karolina's portrait, a file in static/img/ (e.g. "karolina.jpg"). Once set, it
# appears on the back of the homepage badge (which turns to show her), in the
# homepage "Meet Karolina" section and on the About page. Square or vertical works best.
KAROLINA_PHOTO = "karolina.jpg"

# Portfolio photos in static/img/work/. "show" says where each appears: "home" puts it
# in Recent work on the homepage (in this order, the first featured large), and
# "nails" / "brows" add it to the gallery on that page.
# Alt text describes the work for Google Images and screen readers.
WORK = [
    {"file": "leopard-red-french-1.jpg", "caption": "Leopard French with a red line",
     "alt": "Almond gel nails with leopard print French tips and a fine red line by K. Allure, Enniscorthy", "show": "home nails"},
    {"file": "lilac-floral-nail-art.jpg", "caption": "Hand-painted lilac flowers",
     "alt": "Lilac French tips and hand-painted purple flowers with gold centres by K. Allure, Enniscorthy", "show": "home nails"},
    {"file": "brow-lamination-before-after.jpg", "caption": "Brow lamination, before and after",
     "alt": "Before and after brow lamination by K. Allure, Enniscorthy, showing fuller, lifted brows", "show": "home brows"},
    {"file": "festival-nails-electric-picnic.jpg", "caption": "Festival nails for Electric Picnic",
     "alt": "Medium square gel extensions in pink, orange, blue and purple with gold moon and star nail art by K. Allure", "show": "home nails"},
    {"file": "biab-refill-peach-floral.jpg", "caption": "BIAB refill with nail art",
     "alt": "Peach and pink ombre BIAB nails with burgundy outlines, spots and a painted flower by K. Allure, Enniscorthy", "show": "home nails"},
    {"file": "christmas-gift-nails.jpg", "caption": "Christmas gift-wrap set",
     "alt": "Red glitter Christmas nails with painted white gift bows and snowy French tips by K. Allure, Enniscorthy", "show": "home nails"},
    {"file": "brow-lamination-lash-lift-combo.jpg", "caption": "Brow lamination and lash lift",
     "alt": "Laminated brows and lifted lashes after a combined brow lamination and lash lift by K. Allure, Enniscorthy", "show": "home brows"},
    {"file": "autumn-red-gold-almond-extensions.jpg", "caption": "Autumn almond extensions",
     "alt": "Burgundy almond gel extensions with gold outline and star nail art by K. Allure, Enniscorthy", "show": "home nails"},
    {"file": "halloween-ghostface-biab.jpg", "caption": "Halloween BIAB set",
     "alt": "Dark cat eye BIAB nails with a painted Ghostface, blood splatter and spider web for Halloween by K. Allure", "show": "nails"},
    {"file": "lilac-cat-eye-gold-accent.jpg", "caption": "Cat eye with a gold accent",
     "alt": "Shimmering lilac cat eye gel nails with a gold framed accent nail by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "biab-blue-swirl-french.jpg", "caption": "Blue swirl French",
     "alt": "Blue French tips and swirls with silver glitter lines on BIAB nails by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "short-extensions-black-french.jpg", "caption": "Short extensions, black French",
     "alt": "Short square gel extensions with black French tips and gem detail by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "biab-refill-polka-dot-bow.jpg", "caption": "Polka dots and bows",
     "alt": "Almond BIAB nails with pink polka dot French tips and a painted black bow by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "biab-refill-red-bow.jpg", "caption": "Red with a ribbon bow",
     "alt": "Red BIAB nails with a pink accent nail, red ribbon bow and red croc effect by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "biab-refill-orange-blue-french.jpg", "caption": "Orange and blue",
     "alt": "Short BIAB nails in orange and sky blue with blue French tips by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "festival-sun-thumb-electric-picnic.jpg", "caption": "Festival sun detail",
     "alt": "Neon yellow French tip with a gold sun charm on a festival nail set by K. Allure", "show": "nails"},
    {"file": "halloween-pumpkin-biab.jpg", "caption": "Halloween pumpkin",
     "alt": "Orange BIAB nails with a gold pumpkin accent by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "halloween-ghost-cat-eye.jpg", "caption": "Ghostly cat eye",
     "alt": "Black cat eye gel nails with shimmering ghost shapes for Halloween by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "edgy-black-nail-art.jpg", "caption": "Edgy details, flawless finish",
     "alt": "Black almond gel nail extensions with leopard print, chrome chain and cross charm nail art by K. Allure, Enniscorthy", "show": "nails"},
    {"file": "brow-lamination-before-after-2.jpg", "caption": "Brow lamination, before and after",
     "alt": "Before and after brow lamination by K. Allure, Enniscorthy, with sparse brows brushed up into a full, defined shape", "show": "brows"},
    {"file": "lash-lift-before-after.jpg", "caption": "Lash lift, before and after",
     "alt": "Before and after a lash lift by K. Allure, Enniscorthy, with straight lashes lifted into a full curl", "show": "brows"},
    {"file": "korean-lash-lift.jpg", "caption": "Korean lash lift",
     "alt": "Softly curled, lifted lashes after a Korean lash lift by K. Allure, Enniscorthy", "show": "brows"},
    {"file": "brow-lamination-subtle-before-after.jpg", "caption": "Subtle brow lamination",
     "alt": "Before and after a subtle brow lamination by K. Allure, Enniscorthy", "show": "brows"},
]


# Client reviews, quoted as written (first name and initial only)
REVIEWS = [
    ("Karolina is the best in the business! She’s professional, and pays great attention to detail. My nails turn out beautiful every time! I’ve been getting my nails done by Karolina for nearly 8 years now.", "Danielle O."),
    ("She did my nails for both my hen and wedding and my nails were one of the things that people commented on the most!", "Nancy D."),
    ("Karolina is a brilliant all rounder who makes every client feel at ease. I’m always delighted with the outcome, whether it be eyebrows, lashes or nails.", "Ciara C."),
    ("I book her months in advance of coming home for Christmas because she’s so good.", "Caoimhe M."),
    ("I’ve been going to Karolina for nails for 6 years now and wouldn’t dream of going to anyone else! My nails always last until my next appointment.", "Chloe G."),
    ("The attention to detail is phenomenal and she takes pride in her work. Best in the biz.", "Annie K."),
    ("The nails always look perfect and last a long time. Very precise and fast work with great attention to detail. A true professional!", "Natasha B."),
]

# Treatment cards on the Nails and Brows & Lashes pages. "services" lists the
# Timely names each card covers; its "from" price is worked out from SERVICES.
# Set "image" to a file in static/img/work/ when a photo is ready.
TREATMENTS = [
    {"page": "nails", "title": "BIAB",
     "services": ["BIAB fresh set", "BIAB refill & plain colour", "BIAB refill & French tip", "BIAB refill & nail art"],
     "text": "Builder in a bottle strengthens your natural nails and helps them grow, finished in a glossy natural look or your chosen gel colour. Refills keep the structure balanced.",
     "image": "biab-refill-peach-floral.jpg", "alt": "Peach and pink BIAB nails with nail art by K. Allure, Enniscorthy"},
    {"page": "nails", "title": "Gel extensions",
     "services": ["Gel extensions, short to medium", "Gel extensions, medium to long", "Gel extensions refill, short to medium", "Gel extensions refill, medium to long"],
     "text": "Custom length and shape built in high-quality gel, with detailed prep and cuticle care, finished in your colour or design. Short to medium, or medium to long.",
     "image": "autumn-red-gold-almond-extensions.jpg", "alt": "Burgundy almond gel nail extensions by K. Allure, Enniscorthy"},
    {"page": "nails", "title": "French tip & nail art",
     "services": ["French tip add-on", "Nail art"],
     "text": "A classic, coloured or sharp French tip, or custom nail art from simple accents to detailed designs. Send a picture of detailed art for a quote.",
     "image": "edgy-black-nail-art.jpg", "alt": "Black almond gel nails with leopard print, chrome chain and cross charm nail art by K. Allure, Enniscorthy"},
    {"page": "nails", "title": "Removals & repairs",
     "services": ["BIAB removal", "Gel extensions removal", "Nail repair"],
     "text": "Safe, unhurried removal that protects your natural nails, finished with nourishing nail oil. Quick repairs for a broken nail.",
     "image": None, "alt": "Healthy natural nails after removal at K. Allure"},
    {"page": "brows", "title": "Brow lamination",
     "services": ["Brow lamination", "Brow maintenance"],
     "text": "Restructures and sets brow hairs into a fuller, lifted, uniform shape, with brow mapping and styling. Maintenance visits keep them fresh between laminations.",
     "image": "brow-lamination-before-after.jpg", "alt": "Before and after brow lamination by K. Allure, Enniscorthy"},
    {"page": "brows", "title": "Brow wax & tint",
     "services": ["Brow wax & tint", "Brow wax", "Brow tint"],
     "text": "Waxing to clean up and define your natural shape, with a custom tint for depth, colour and fullness.",
     "image": None, "alt": "Brow wax and tint by K. Allure, Enniscorthy"},
    {"page": "brows", "title": "Hybrid tint",
     "services": ["Brow wax & hybrid tint"],
     "text": "A longer-lasting tint that stains both the brow hairs and the skin, for a softly filled-in, made-up look.",
     "image": None, "alt": "Hybrid tinted brows by K. Allure, Enniscorthy"},
    {"page": "lashes", "title": "Lash lift",
     "services": ["Lash lift"],
     "text": "Curls and lifts your natural lashes from the root for a mascara look without extensions. Lasts 6 to 8 weeks.",
     "image": "lash-lift-before-after.jpg", "alt": "Before and after a lash lift by K. Allure, Enniscorthy"},
    {"page": "lashes", "title": "Korean lash lift",
     "services": ["Korean lash lift"],
     "text": "A gentler technique with nourishing products for a softer, natural curl and a glossy finish. Lasts 6 to 8 weeks.",
     "image": "korean-lash-lift.jpg", "alt": "Softly curled, lifted lashes after a Korean lash lift by K. Allure, Enniscorthy"},
    {"page": "lashes", "title": "Lash tint",
     "services": ["Lash tint"],
     "text": "Darkens and defines light lashes so you can skip the mascara. Lasts up to 4 to 6 weeks.",
     "image": None, "alt": "Lash tint by K. Allure, Enniscorthy"},
]

FAQS = {
    "nails": [
        ("What is the difference between BIAB and gel extensions?",
         "BIAB (builder in a bottle) is a strengthening base applied over your natural nails to help them grow. Gel extensions add length and shape beyond your natural nail."),
        ("How much does nail art cost?",
         "A French tip is a €5 add-on. Nail art pricing depends on the design, so send a picture for a quote, and add it to your booking to allow extra time."),
        ("How often do I need a refill?",
         "Nails worn longer than 4 weeks are charged at full price, so most clients book their refill within 4 weeks."),
    ],
    "brows_lashes": [
        ("Do I need a patch test for brow lamination, a lash lift or a tint?",
         "Yes. Brow and lash appointments need a patch test at least 48 hours before your appointment."),
        ("How long does a lash lift last?",
         "A lash lift or Korean lash lift typically lasts 6 to 8 weeks with proper aftercare."),
        ("What is the difference between a tint and a hybrid tint?",
         "A standard tint colours the brow hairs. A hybrid tint stains the hairs and the skin underneath, for a fuller, longer-lasting, softly filled-in look."),
    ],
    "general": [
        ("Where is K. Allure?",
         "K. Allure has its own room inside Skinera, 1 Cathedral Street, Enniscorthy, Co. Wexford (Y21 TE27). Look for the Skinera shopfront in the centre of town."),
        ("How do I book a nail, brow or lash appointment?",
         "Book online through Timely, where you can see live availability and choose your service."),
        ("Can I buy a gift voucher?",
         "Yes. Gift vouchers can be used for any nail, brow or lash treatment."),
    ],
}


def _price_value(price):
    return int(price.lstrip("€").split("–")[0]) if price.startswith("€") else None


def price_from(service_names):
    """Lowest Timely price across the named services, e.g. 'From €40' or '€25'."""
    prices = [_price_value(p) for group in SERVICES for name, _, p in group["prices"] if name in service_names]
    values = [v for v in prices if v is not None]
    if not values:
        return "Price on request"
    return f"From €{min(values)}" if len(prices) > 1 else f"€{values[0]}"


def treatments_for(page):
    return [dict(t, price=price_from(t["services"])) for t in TREATMENTS if t["page"] == page]


# Karolina wants every title in title case ("Nails, Brows & Lashes"). Headings and
# labels pass through this filter, so data like Timely service names stays as is.
SMALL_WORDS = {"a", "an", "the", "and", "or", "of", "in", "on", "at", "to", "for", "with", "by"}


@app.template_filter("title_case")
def title_case(text):
    words = str(text).split(" ")
    out = []
    for i, word in enumerate(words):
        if i and word.lower() in SMALL_WORDS:
            out.append(word.lower())
        else:
            out.append("-".join(w[:1].upper() + w[1:] for w in word.split("-")))
    return " ".join(out)


def work_for(place):
    return [w for w in WORK if place in w["show"].split()]


def services_named(*names):
    return [group for group in SERVICES if group["name"] in names]


@app.context_processor
def inject_globals():
    return {
        "booking_url": BOOKING_URL,
        "facebook_url": FACEBOOK_URL,
        "instagram_url": INSTAGRAM_URL,
        "email": EMAIL,
        "year": date.today().year,
        "voucher_url": VOUCHER_URL,
        "karolina_photo": KAROLINA_PHOTO,
        "address": ADDRESS,
    }


@app.route('/')
def index():
    specialities = [
        {"title": "Nails", "url": url_for('nails'), "link": "See nail treatments",
         # Main sets only, so add-ons and repairs don't make it read "From €5"
         "price": price_from([n for t in TREATMENTS if t["title"] in ("BIAB", "Gel extensions") for n in t["services"]]),
         "text": "BIAB and gel extensions built to last, finished in your colour, a French tip or custom nail art.",
         "image": "work/edgy-black-nail-art.jpg", "alt": "Black gel nail art by K. Allure"},
        {"title": "Brows", "url": url_for('brows_lashes', _anchor='brows'), "link": "See brow treatments",
         "price": price_from([n for n, _, _ in services_named("Brows")[0]["prices"]]),
         "text": "Brow lamination, wax and tint, and hybrid tint for fuller, defined brows shaped to suit your face.",
         "image": "work/brow-lamination-subtle-before-after.jpg", "alt": "Brow lamination before and after by K. Allure"},
        {"title": "Lashes", "url": url_for('brows_lashes', _anchor='lashes'), "link": "See lash treatments",
         "price": price_from([n for n, _, _ in services_named("Lashes")[0]["prices"]]),
         "text": "Lash lifts, Korean lash lifts and lash tints for a lifted, mascara-free look that lasts for weeks.",
         "image": "work/brow-lamination-lash-lift-combo.jpg", "alt": "Lash lift by K. Allure"},
    ]
    return render_template('index.html', specialities=specialities, neighbours=NEIGHBOURS,
                           services=SERVICES, work=work_for('home'), reviews=REVIEWS)


@app.route('/nails')
def nails():
    return render_template('nails.html', treatments=treatments_for("nails"),
                           menus=services_named("Nails"), faqs=FAQS["nails"], work=work_for('nails'))


@app.route('/brows-and-lashes')
def brows_lashes():
    return render_template('brows_lashes.html', brows=treatments_for("brows"), lashes=treatments_for("lashes"),
                           menus=services_named("Brows", "Lashes"), faqs=FAQS["brows_lashes"], work=work_for('brows'))


@app.route('/about')
def about():
    return render_template('about.html', neighbours=NEIGHBOURS, faqs=FAQS["general"])


@app.route('/contact')
def contact():
    return redirect(url_for('about', _anchor='visit'))


@app.route('/privacy')
def privacy():
    return render_template('privacy.html')


@app.route('/robots.txt')
def robots():
    body = f"User-agent: *\nAllow: /\nSitemap: {request.url_root}sitemap.xml\n"
    return Response(body, mimetype='text/plain')


@app.route('/sitemap.xml')
def sitemap():
    pages = [url_for(p, _external=True) for p in ('index', 'nails', 'brows_lashes', 'about')]
    body = render_template('sitemap.xml', pages=pages)
    return Response(body, mimetype='application/xml')


if __name__ == '__main__':
    # Local preview only. The live site is the static build from freeze.py.
    app.run(host='127.0.0.1', port=5001, debug=True)
