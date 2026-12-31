#!/usr/bin/env python3
"""Assemble skyrundenver.com v0.1 pages from shared partials. Run: python3 -I build_site.py <site dir>"""
import sys, pathlib
SITE = pathlib.Path(sys.argv[1])

# Cache busters: assets are served immutable for a year, so every CSS or JS change must change the URL.
import hashlib
def _v(path):
    f = SITE / path
    return hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else '0'
CSS_V = _v('assets/css/site.css')
JS_V = _v('assets/js/site.js')
CITIES = ['Denver', 'Arvada', 'Wheat Ridge', 'Lakewood', 'Englewood', 'Centennial', 'Golden', 'Boulder', 'Evergreen']

# City rules. Drafted 2026-11-12 from each city's own pages; pending SkyRun Denver sign off (the [Draft] tag comes off on sign off).
# Photos. SkyRun Denver homes only: Kiela's shortlist (Drive folder 1qmCP4P8oT_n0ZMtdn68XQcQ64kC3fTxw, Nov 13) and the
# Cabin Door Media shoot of 192 S Madison St (Nov 3). Nothing that appears on gostayready.com. Web files are made by
# tools/make_photos.py, which applies the shared grade (tools/grade.py). Photo plan: https://claude.ai/artifact/MXL6ypCmvhDjeahW4uvgCA
PHOTOS = {
    'Photo: a managed Denver home at golden hour, full bleed, licensed and credited': ('rooftop-skyline', 'Rooftop deck with a fire table and a view of downtown Denver', '50% 62%', True),
    'Photo: the same home, interior, late afternoon, licensed and credited': ('living-kitchen', 'Open living room and kitchen in a managed Denver home', '50% 55%', False),
    'Photo: featured managed home, exterior at golden hour': ('townhome-exterior', 'Modern two story Denver townhome with a fenced front yard', '50% 50%', False),
    'Photo: kitchen, staged and guest ready': ('madison-kitchen', 'Kitchen with a waterfall island, pendant lights, and double ovens', '50% 50%', False),
    'Photo: primary bedroom': ('madison-bedroom', 'Primary bedroom with blue pillows and a textured accent wall', '50% 50%', False),
    'Photo: living room with character': ('brick-living', 'Living room with exposed brick walls and mid century chairs', '50% 50%', False),
    'Photo: back patio or yard': ('patio-firepit', 'Stone patio with built in seating around a fire pit', '50% 60%', False),
    'Photo: a short stay home, staged and guest ready': ('backyard-hot-tub', 'Backyard with a hot tub, fire pit, and stone seating', '55% 60%', False),
    'Photo: a furnished monthly home, lived in and calm': ('brick-reading-nook', 'Sitting area with two leather chairs against an exposed brick wall', '50% 55%', False),
    'Photo: the home, guest ready': ('living-lounge', 'Living room with an orange sofa and tall windows', '45% 50%', False),
    'Photo: courtyard, guest ready': ('madison-courtyard', 'Courtyard with an outdoor dining table and a fire feature', '50% 60%', False),
}

def pic(name, alt, pos='50% 50%', eager=False, cls='photo has-img', parallax=True, sizes='100vw'):
    """A full bleed photo block (guide heroes and bands). 2400w is offered when the file exists."""
    big = f', /assets/img/homes/{name}-2400.webp 2400w' if (SITE / f'assets/img/homes/{name}-2400.webp').exists() else ''
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<div class="{cls}"{" data-parallax" if parallax else ""}><img src="/assets/img/homes/{name}-1440.webp" '
            f'srcset="/assets/img/homes/{name}-800.webp 800w, /assets/img/homes/{name}-1440.webp 1440w{big}" sizes="{sizes}" '
            f'alt="{alt}" style="object-position:{pos}" {load}></div>')
def bust(html):
    """Add a content hash to every /assets/img URL. /assets/* is served immutable, so a changed photo needs a new URL."""
    import re
    return re.sub(r'(/assets/img/[\w/.-]+?\.(?:webp|png|jpg))(?![\w?])', lambda m: m.group(1) + '?v=' + _v(m.group(1).lstrip('/')), html)

def photos(html):
    import re
    def sub(m):
        cls, par, label = m.group(1), m.group(2) or '', m.group(3)
        if label not in PHOTOS:
            return m.group(0)
        name, alt, pos, eager = PHOTOS[label]
        load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        sizes = '100vw' if eager or 'band' in cls or par else '(max-width: 700px) 100vw, 50vw'
        big = f', /assets/img/homes/{name}-2400.webp 2400w' if (SITE / f'assets/img/homes/{name}-2400.webp').exists() else ''
        return (f'<div class="{cls} has-img"{par}><img src="/assets/img/homes/{name}-1440.webp" '
                f'srcset="/assets/img/homes/{name}-800.webp 800w, /assets/img/homes/{name}-1440.webp 1440w{big}" sizes="{sizes}" '
                f'alt="{alt}" style="object-position:{pos}" {load}></div>')
    return re.sub(r'<div class="(photo[^"]*)"( data-parallax)?(?: style="[^"]*")? data-label="([^"]*)"></div>', sub, html)

RULES_REVIEWED = 'December 10, 2026'  # All nine rechecked against each source Dec 10, 2026 (Boulder and Evergreen updated)
RULES_TAG = ''  # Rules approved for launch with the site (Nov 19)
RULES = {
    'Denver': ('A short-term rental license covers stays of 29 nights or fewer and requires the home to be the host\'s primary residence. Stays of 30 nights or more fall under the residential rental property license instead.', 'https://denvergov.org/Government/Agencies-Departments-Offices/Agencies-Departments-Offices-Directory/Business-Licensing/Business-licenses/Short-term-rentals'),
    'Arvada': ('A short-term rental permit and a city business license are both required. Under rules in effect since May 1, 2026, one permit is allowed per lot (the main home or an accessory unit, not both), occupancy is two per bedroom plus two, and a home may operate up to 240 days in any 365.', 'https://www.arvadaco.gov/1507/Operating-a-short-term-rental'),
    'Wheat Ridge': ('Licensed since 2021. Owner occupied partial home rentals are not capped. Whole home rentals are capped at 2 percent of homes per council district, with waitlists in three of four districts, and a 10 percent lodgers\' tax applies.', 'https://co-wheatridge3.civicplus.com/STR'),
    'Lakewood': ('Licensed since May 2023 and limited to the owner\'s primary residence, with proof of residence, $500,000 liability coverage with a short-term rental endorsement, a third party inspection, and certified notice to neighbors. $150 new, $75 renewal.', 'https://www.lakewoodco.gov/City-Hall/Departments/City-Clerks-Office/CCO-services-permits-registrations/Short-Term-Rental-License'),
    'Englewood': ('Stays under 30 nights need a license and an annual inspection, and the home must be an owner\'s primary residence, 185 days a year, unless the board grants a waiver. City sales tax of 3.8 percent and lodger\'s tax of 2 percent apply.', 'https://englewoodco.gov/government/city-departments/community-development/short-term-rentals-new/frequently-asked-questions-about-short-term-rentals'),
    'Centennial': ('Every short-term rental under 30 nights needs a city license, $150 a year plus a $50 application fee, liability insurance, two off street parking spaces, and occupancy of two per bedroom up to eight. The city pages state no primary residence requirement.', 'https://centennialco.gov/Residents/Living-Here/Short-Term-Rental'),
    'Golden': ('Rentals of less than 30 days need a city license, $200 for two years. In residential districts the home must be owner occupied at least ten months of the year, with one licensed unit per lot, occupancy of four adults and their dependents, and $1 million in liability coverage. Tourist homes in commercial districts do not require owner occupancy.', 'https://www.cityofgolden.gov/business/land_use_development/short_term_rentals.php'),
    'Boulder': ('A short-term rental license covers stays of 29 days or fewer and is limited to the owner\'s principal residence. The license runs four years, $190 plus a one time $25 business license, with a $20 affidavit each year. A resident owner renting the whole home has no annual night limit. Properties with an accessory unit can no longer be licensed unless the unit and its license were both legally established before January 3, 2019.', 'https://bouldercolorado.gov/services/rental-housing-licensing-short-term'),
    'Evergreen': ('Evergreen is in unincorporated Jefferson County, which adopted its short-term rental rules on December 16, 2025. Stays of fewer than 30 consecutive days need a county license, renewed every year and issued as either a Primary Residence or an Investment Property license, with at least $500,000 in liability coverage and a local representative named to neighbors. An owner may hold only one Investment Property license, which must sit at least 750 feet from another licensed rental and counts toward a cap of 1 percent of homes in each fire protection district.', 'https://www.jeffco.us/5157/Short-Term-Rentals'),
}
RULES_DATES = {}
def reviewed(c): return RULES_DATES.get(c, RULES_REVIEWED)
def src_label(c): return 'County source' if c == 'Evergreen' else 'City source'
ORIGIN = 'https://skyrundenver.com'

# Direct link to the SkyRun Denver Google Business Profile (share link from Matt, Nov 15, 2026).
GBP = 'https://maps.app.goo.gl/jnpnfg5YrXfy4CqS9'
# Janet Ashurst's Google review, approved verbatim by Sebastien on Dec 8, 2026.
JANET = ('Working with Skyrun Denver has been a pleasure! As a first time short term rental owner they made the process seamless and '
         'really explained everything every step of the way. I would definitely recommend them to anyone thinking about renting out their home.')

# Structured data (JSON-LD). SkyRun Denver as a local business; no Service schema for StayReady services (SEO ruling, Nov 12).
import json as _json
def ld(obj):
    return '<script type="application/ld+json">' + _json.dumps(obj, separators=(',', ':')) + '</script>'
SCHEMA_HOME = ld({
    '@context': 'https://schema.org',
    '@graph': [
        {'@type': 'LocalBusiness', '@id': ORIGIN + '/#business',
         'name': 'SkyRun Denver', 'alternateName': 'SkyRun Vacation Rentals Denver Metro',
         'description': 'Short-term and furnished 30+ day rental management for homeowners in the Denver Metro area.',
         'url': ORIGIN + '/', 'telephone': '+1-720-728-1997', 'email': 'denver@skyrun.com',
         'logo': ORIGIN + '/assets/img/skyrun-denver-horizontal.png', 'image': ORIGIN + '/assets/img/og-skyrun-denver.jpg',
         'areaServed': [{'@type': 'City', 'name': c + ', CO'} for c in CITIES],
         'parentOrganization': {'@type': 'Organization', 'name': 'SkyRun Vacation Rentals', 'url': 'https://skyrun.com/'},
         'sameAs': [GBP]},
        {'@type': 'WebSite', '@id': ORIGIN + '/#website', 'url': ORIGIN + '/', 'name': 'SkyRun Denver', 'publisher': {'@id': ORIGIN + '/#business'}},
    ]})
def crumbs(name, path):
    return ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': ORIGIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': name, 'item': ORIGIN + path}]})

MAP_SVG = '''<svg viewBox="0 0 600 560" role="img" aria-label="Schematic map of the Denver metro with the nine communities SkyRun Denver serves">
      <g class="range">
        <path class="snow" d="M20 40 L60 10 L95 60 L130 25 L165 80 L200 40 L230 95"/>
        <path d="M0 110 L45 80 L80 130 L120 95 L150 150 L185 115 L215 165 L245 135"/>
        <path d="M0 200 L35 170 L70 215 L105 185 L135 240 L170 205 L200 255"/>
        <path d="M0 300 L30 270 L60 315 L95 285 L125 340 L160 305 L190 360"/>
        <path d="M0 400 L30 370 L60 415 L95 385 L125 440 L160 405"/>
        <path d="M0 500 L30 470 L60 515 L95 485"/>
      </g>
      <g class="roads">
        <path class="i" d="M380 0 L385 160 L395 330 L400 470 L410 560"/>
        <path class="i" d="M160 140 L260 220 L330 300 L395 330 L560 300"/>
        <path d="M250 330 L395 330 L540 340"/>
        <path d="M300 420 L410 400 L520 460"/>
        <path d="M330 220 L470 240"/>
      </g>
      <text class="sm" x="20" y="100">Front Range</text>
      <text class="sm" x="392" y="16">I-25</text>
      <text class="sm" x="172" y="134">I-70</text>
      <g class="city" data-city="Arvada"><circle cx="330" cy="255" r="9"/><text x="346" y="260">Arvada</text></g>
      <g class="city" data-city="Wheat Ridge"><circle cx="320" cy="300" r="9"/><text x="336" y="305">Wheat Ridge</text></g>
      <g class="city" data-city="Denver"><circle cx="400" cy="330" r="14"/><text x="420" y="336" style="font-size:18px">Denver</text></g>
      <g class="city" data-city="Lakewood"><circle cx="300" cy="360" r="9"/><text x="316" y="365">Lakewood</text></g>
      <g class="city" data-city="Englewood"><circle cx="395" cy="430" r="9"/><text x="411" y="435">Englewood</text></g>
      <g class="city" data-city="Centennial"><circle cx="470" cy="500" r="9"/><text x="486" y="505">Centennial</text></g>
      <g class="city" data-city="Golden"><circle cx="205" cy="335" r="9"/><text x="221" y="340">Golden</text></g>
      <g class="city" data-city="Boulder"><circle cx="270" cy="70" r="9"/><text x="286" y="75">Boulder</text></g>
      <g class="city" data-city="Evergreen"><circle cx="130" cy="445" r="9"/><text x="146" y="450">Evergreen</text></g>
    </svg>'''

def head(title, desc, path, extra=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{ORIGIN}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SkyRun Denver">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{ORIGIN}{path}">
<meta property="og:image" content="{ORIGIN}/assets/img/og-skyrun-denver.jpg?v={_v('assets/img/og-skyrun-denver.jpg')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Rooftop deck at a SkyRun Denver home with the downtown Denver skyline">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{ORIGIN}/assets/img/og-skyrun-denver.jpg?v={_v('assets/img/og-skyrun-denver.jpg')}">
<link rel="preload" href="/assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={CSS_V}">
<link rel="icon" href="/assets/img/favicon.png" type="image/png">
{extra}
{HS_TRACKING}
<meta name="msvalidate.01" content="4C8477B52376714CF481D739F1D6C362">
{tags()}
</head>
<body{' class="home"' if path == '/' else ''}>
<a class="skip" href="#main">Skip to content</a>
'''

def header(current, dark=False, over=False):
    def a(href, label, key, quiet=False):
        cur = ' aria-current="page"' if key == current else ''
        q = ' class="quiet"' if quiet else ''
        return f'<a href="{href}"{cur}{q}>{label}</a>'
    cls = 'site-head' + (' dark' if dark else '') + (' over' if over else '')
    return f"""<header class="{cls}" id="top"><div class="wrap">
  <a class="logo" href="/" aria-label="SkyRun Denver home"><img class="lg-light" src="/assets/img/skyrun-denver-horizontal-white.png" width="922" height="267" alt="SkyRun Vacation Rentals, serving the Denver Metro Area"><img class="lg-dark" src="/assets/img/skyrun-denver-horizontal.png" width="922" height="267" alt=""></a>
  <nav class="nav" id="nav" aria-label="Main">
    {a('/#month', 'How We Work', 'month')}
    {a('/#ready', '5-Star Ready', 'ready')}
    {a('/operations', 'Operations', 'operations')}
    {a('/areas', 'Areas', 'areas')}
    <a href="https://skyrun.com/blog/category/denver/" rel="noopener">Insights</a>
    <a class="btn navcta" href="#evaluation">Request a Property Evaluation</a>
  </nav>
  <a class="tel" href="tel:+17207281997">720-728-1997</a>
  <a class="btn{' sun' if dark else ''}" href="#evaluation">Request a Property Evaluation</a>
  <button class="menu" type="button" aria-controls="nav" aria-expanded="false"><span></span><span></span>Menu</button>
</div></header>
<main id="main">
"""

def footer():
    return f'''</main>
<footer class="site-foot"><div class="wrap">
  <div><a class="logo" href="/"><img src="/assets/img/skyrun-denver-horizontal-white.png" width="922" height="267" alt="SkyRun Vacation Rentals, serving the Denver Metro Area"></a><p class="small" style="margin-top:12px">SkyRun Denver is an independently owned and operated SkyRun Vacation Rentals location.</p></div>
  <div><p class="fh">Contact</p><p><a href="tel:+17207281997">720-728-1997</a></p><p><a href="mailto:denver@skyrun.com">denver@skyrun.com</a></p><p>Locally owned and operated. Serving the Denver Metro area, including Denver, Arvada, Wheat Ridge, Lakewood, Englewood, Centennial, Golden, Boulder and Evergreen.</p></div>
  <div><p class="fh">Homeowners</p><p><a href="/#paths">Two Ways to Rent</a></p><p><a href="/#ready">5-Star Ready</a></p><p><a href="/operations">Operations</a></p><p><a href="/areas">Areas We Serve</a></p><p><a href="/furnished-rental-management-denver">Furnished 30+ Day Rentals</a></p><p><a href="/short-term-rental-management-denver">Short-Term Rentals in Denver</a></p><p><a href="/switch-rental-managers-denver">Switching Managers</a></p><p><a href="/owner-faq">Owner FAQ</a></p><p><a href="https://skyrun.com/blog/category/denver/" rel="noopener">Insights</a></p><p><a href="/#evaluation">Request a Property Evaluation</a></p></div>
  <div><p class="fh">Owners</p><p><a href="https://skyrundenver.trackhs.com/owner/" rel="noopener">Owner Login</a></p><p><a href="/privacy">Privacy</a></p></div>
</div></footer>
<a class="btn mcta" href="#evaluation">Request a Property Evaluation</a>
<script src="/assets/js/site.js?v={JS_V}" defer></script>
</body>
</html>
'''

# HubSpot (portal 247984825, form "skyrundenver.com Property Evaluation"). Option values are the
# internal values of Sebastien's HubSpot properties; labels are his HubSpot labels.
HS_PORTAL = '247984825'
HS_FORM = 'eaa2f3be-9d2d-499a-ac90-660144fdbfbb'
HS_TYPES = [('single_family_house', 'Single-family house'), ('townhome', 'Townhome'), ('condominium', 'Condominium'),
            ('duplex_or_multifamily', 'Duplex or multifamily'), ('apartment', 'Apartment'), ('other', 'Other')]
HS_STRATEGY = [('short_stays_under_30_days', 'Short stays (under 30 days)'), ('furnished_stays_30_days', 'Furnished stays (30+ days)'),
               ('hybrid_or_flexible', 'Hybrid or flexible'), ('not_sure_yet', 'Not sure yet')]
HS_START = [('as_soon_as_property_is_ready', 'As soon as the property is ready'), ('within_1_3_months', 'Within 1 to 3 months'),
            ('within_3_6_months', 'Within 3 to 6 months'), ('more_than_6_months', 'More than 6 months'), ('exploring_options', 'Exploring options')]
HS_FOUND = [('google_search', 'Google search'), ('google_ai_overview', 'Google AI Overview'), ('chatgpt', 'ChatGPT or another AI assistant'), ('google_maps', 'Google Maps'), ('existing_owner_referral', 'Referral from a SkyRun owner'),
            ('realtor_referral', 'Realtor referral'), ('other_referral', 'Other referral'), ('social_media', 'Social media'),
            ('direct_mail', 'Direct mail'), ('other_or_not_sure', 'Other or not sure')]
HS_TRACKING = '<script id="hs-script-loader" async defer src="https://js-na2.hs-scripts.com/247984825.js"></script>'

# Ad and analytics tags. Each stays off until its ID is filled in (accounts are Sebastien's, per the HQ ruling).
# GA4 and Google Ads IDs from Sebastien, Nov 23 2026. Meta pixel stays blank until he sends one.
GA4_ID = 'G-SFVBFCQWDM'          # Google Analytics 4 measurement ID, e.g. G-XXXXXXXXXX
ADS_ID = 'AW-18585104480'          # Google Ads tag ID, e.g. AW-123456789
ADS_LEAD_LABEL = '40NACIC3pr4dEODgiJ5F'  # Google Ads conversion label for the property evaluation lead
META_PIXEL = ''      # Meta pixel ID
def tags():
    out = []
    first = GA4_ID or ADS_ID
    if first:
        cfg = ''.join(f"gtag('config','{i}');" for i in (GA4_ID, ADS_ID) if i)
        out.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={first}"></script>'
                   f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());{cfg}</script>")
    if ADS_ID and ADS_LEAD_LABEL:
        out.append(f"<script>window.SRD_ADS_LEAD='{ADS_ID}/{ADS_LEAD_LABEL}';</script>")
    if META_PIXEL:
        out.append("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                   "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
                   "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
                   f"fbq('init','{META_PIXEL}');fbq('track','PageView');</script>")
    return '\n'.join(out)

def form(page_label):
    opts = ''.join(f'<option value="{c.lower().replace(" ", "_")}">{c}</option>' for c in CITIES) + '<option value="other_needs_territory_approval">Another Denver Metro city</option>'
    def sel(pairs):
        return ''.join(f'<option value="{v}">{t}</option>' for v, t in pairs)
    return f'''<form class="eval" name="property-evaluation" method="POST" action="/thank-you" data-netlify="true" data-netlify-recaptcha="true" netlify-honeypot="bot-field" data-hs-do-not-collect="true" data-hs-portal="{HS_PORTAL}" data-hs-form="{HS_FORM}" novalidate>
    <input type="hidden" name="form-name" value="property-evaluation">
    <p class="hp" aria-hidden="true"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
    <div class="f"><label for="first">First name</label><input id="first" name="firstname" autocomplete="given-name" required></div>
    <div class="f"><label for="last">Last name</label><input id="last" name="lastname" autocomplete="family-name" required></div>
    <div class="f"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required></div>
    <div class="f"><label for="phone">Phone</label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
    <div class="f"><label for="city">Property city</label><select id="city" name="skyrun_property_city" required><option value="">Choose</option>{opts}</select></div>
    <div class="f"><label for="type">Property type</label><select id="type" name="skyrun_property_type"><option value="">Choose</option>{sel(HS_TYPES)}</select></div>
    <div class="f full"><label for="strategy">Rental approach you are considering</label><select id="strategy" name="skyrun_rental_strategy"><option value="">Choose</option>{sel(HS_STRATEGY)}</select></div>
    <div class="f"><label for="start">Target start</label><select id="start" name="skyrun_start_window"><option value="">Choose</option>{sel(HS_START)}</select></div>
    <div class="f"><label for="found">How did you hear about us</label><select id="found" name="skyrun_discovery_channel"><option value="">Choose</option>{sel(HS_FOUND)}</select></div>
    <div class="f full"><label for="notes">Anything we should know (optional)</label><textarea id="notes" name="message"></textarea></div>
    <input type="hidden" name="utm_source"><input type="hidden" name="utm_medium"><input type="hidden" name="utm_campaign"><input type="hidden" name="utm_term"><input type="hidden" name="utm_content"><input type="hidden" name="gclid"><input type="hidden" name="hutk"><input type="hidden" name="page_uri"><input type="hidden" name="page_name"><input type="hidden" name="skyrun_inquiry_landing_page" value="{page_label}">
    <label class="consent"><input type="checkbox" name="consent" value="yes" required> I agree to be contacted by SkyRun Denver about my property.</label>
    <div class="captcha" data-netlify-recaptcha="true"></div>
    <button class="btn" type="submit">Request a Property Evaluation</button>
    <p class="form-err small" role="alert" hidden></p>
    <p class="privacy">We use what you send here to follow up about your property and nothing else. <a href="/privacy">Privacy policy</a>.</p>
  </form>'''

DEFAULT_ASK = "Share a few details about your home and what you're hoping to accomplish. We'll review the initial fit and discuss sensible next steps. If the property appears to be a fit, we'll discuss a walkthrough and prepare a written property-specific recommendation once we have enough information. Revenue ranges are provided only when supported by data."
def ask(page_label, h=None, p=None):
    return f'''<section class="ask" id="evaluation"><div class="wrap">
  <div>
    <h2 class="h2" id="ft">{h or "Tell us about your property."}</h2>
    <p class="lede">{p or DEFAULT_ASK}</p>
    <p class="nocost">No cost. No commitment.</p>
    <p class="small" style="margin-top:12px">An evaluation is not an offer to manage your property or a guarantee of licensing eligibility.</p>
  </div>
  {form(page_label)}
</div></section>
'''

def areas_table():
    rows = ''.join(f'<tr><td>{c}</td><td>{RULES[c][0]} <span class="small">Reviewed {reviewed(c)}.</span></td><td><a href="#evaluation" data-city="{c}">Start in {c}</a></td></tr>' for c in CITIES)
    return f'''<section class="areas" id="areas"><div class="wrap">
  <h2 class="word">Nine <em class="acc">communities.</em></h2>
  <p class="lede">Where we work, and what each one asks of you.</p>
  <table class="tbl"><tbody>{rows}
  </tbody></table>
  <p class="small" style="margin-top:20px">Full detail for each city, with the map, on <a href="/areas" style="color:var(--sky-ink)">Areas We Serve</a>.</p>
</div></section>
'''

def split_home():
    return '''<section class="duo" id="ops"><div class="wrap">
  <h2 class="h2">One management relationship. <em class="acc">Clear responsibilities.</em></h2>
  <div class="duo-cols">
    <div class="col"><h3>SkyRun Denver</h3><p>Your rental strategy, pricing, reservations, guest communication, financial reporting, and management decisions.</p></div>
    <div class="col"><h3>StayReady</h3><p>Our independent field-operations partner, supporting assigned turnovers, property readiness, and approved on-site services. <a class="quietlink" href="https://www.gostayready.com/" rel="noopener">About StayReady</a></p></div>
  </div>
  <p class="duo-close">SkyRun remains accountable to you.</p>
  <p><a class="arrow" href="/operations">See how operations work</a></p>
</div></section>
'''

def split(page='home'):
    panel = '<a href="https://www.gostayready.com/denver" rel="noopener">StayReady in Denver</a>' if page == 'operations' else '<a href="https://www.gostayready.com/" rel="noopener">About StayReady</a>'
    return f'''<section class="split" id="ops"><div class="wrap">
  <div class="col">
    <h3>Managed by SkyRun Denver</h3>
    <ul>
      <li><b>You.</b> The owner relationship, the rental program, the monthly statement, the call when you have a question.</li>
      <li><b>Guests.</b> Listings, screening, messaging, pricing, reviews.</li>
      <li><b>Money.</b> Monthly owner statements and distribution of net proceeds under the management agreement. Applicable lodging tax coordinated where SkyRun Denver controls the receipts.</li>
      <li><b>Rules.</b> Help understanding rental eligibility and local licensing. Licenses and permits stay in your name.</li>
    </ul>
    <p class="part">SkyRun Denver is an independently owned and operated SkyRun Vacation Rentals location.</p>
  </div>
  <div class="col">
    <h3>Field operations by StayReady</h3>
    <p style="margin:0 0 16px;font-size:15px;color:var(--mute)">The field work between guests, on one accountable record. <a href="/operations" style="color:var(--sky-ink)">See a turnover, hour by hour</a></p>
    <ul>
      <li><b>Cleaning.</b> The turnover checklist across eight zones, every stay.</li>
      <li><b>Linens.</b> A managed linen program, swapped per turn.</li>
      <li><b>Restocking.</b> Supplies to par, counted and logged.</li>
      <li><b>Inspections.</b> Readiness inspections, documented with photos.</li>
      <li><b>Maintenance.</b> Repairs dispatched, documented, closed.</li>
      <li><b>Seasonal and exterior.</b> Snow, lawn, irrigation, and hot tubs, where included in the home's service plan.</li>
    </ul>
    <p class="part">SkyRun Denver manages the owner relationship and the rental program. StayReady is our independent field operations partner for turnover readiness and other approved onsite services. {panel}</p>
  </div>
</div></section>
'''

ARROW_L = '<svg viewBox="0 0 18 18" aria-hidden="true" focusable="false"><path d="M11 3L5 9l6 6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
ARROW_R = '<svg viewBox="0 0 18 18" aria-hidden="true" focusable="false"><path d="M7 3l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
def ctl(n, what, extra=''):
    return (f'<div class="ctl"><button class="prev" type="button" aria-label="Previous {what}">{ARROW_L}</button>'
            f'<button class="next" type="button" aria-label="Next {what}">{ARROW_R}</button>'
            f'<p class="count" aria-live="polite"><b>1</b> of {n}</p>{extra}</div>')

def voice():
    # Excerpts approved verbatim by Sebastien in v2.1 (Nov 15, 2026). Do not edit wording or add excerpts.
    quotes = [
        ("When we decided to jump into the rental property world, I was completely lost and honestly a little scared. Sebastien made the whole process seem even enjoyable.", 'Jasmine Solis'),
        ("Unbelievable communication. Always quick with a response. Beyond professional and transparent. Set proper expectations but even ended up over delivering.", 'Anthony Iacobucci'),
        (JANET, 'Janet Ashurst'),   # approved by Sebastien Dec 8 for the switching page; a third excerpt turns the two cards into a carousel (ruling 11)
    ]
    cards = ''.join(f'<figure class="slide" role="group" aria-roledescription="slide" aria-label="{i + 1} of {len(quotes)}"><blockquote>{t}</blockquote><figcaption><cite>{n}</cite><span>Google review</span></figcaption></figure>' for i, (t, n) in enumerate(quotes))
    more = f'<a class="arrow more" href="{GBP}" rel="noopener">Read our Google reviews</a>'
    return f'''<section class="voice" id="reviews"><div class="wrap voice-grid">
  <h2 class="h2">Hear it from <em class="acc">homeowners.</em></h2>
  <div class="carousel" data-carousel role="region" aria-roledescription="carousel" aria-label="Owner reviews">
    <div class="slides" tabindex="0">{cards}</div>
    {ctl(len(quotes), 'review', more)}
  </div>
</div></section>
'''

def cred():
    return f'''<section class="cred" aria-label="Local ownership and Google rating"><div class="wrap">
  <p><span>Locally owned and operated</span><span><b class="stars" aria-hidden="true">★</b> Rated 5.0 on Google</span></p>
  <a class="arrow" href="{GBP}" rel="noopener">Read our Google reviews</a>
</div></section>
'''

def paths():
    return '''<section class="paths" id="paths"><div class="wrap">
  <h2 class="h2">Not every property belongs on <em class="acc">Airbnb.</em></h2>
  <p class="lede">Short stays and furnished 30+ day rentals serve different goals.</p>
  <div class="paths-ed">
    <div class="path"><div class="photo" data-label="Photo: a short stay home, staged and guest ready"></div><h3>Short-term rentals</h3><p>Flexible nightly and weekly stays for eligible properties, supported by active pricing, guest management, and coordinated operations.</p><p><a class="arrow" href="/short-term-rental-management-denver">Short-term rental management</a></p></div>
    <div class="path"><div class="photo alt" data-label="Photo: a furnished monthly home, lived in and calm"></div><h3>Furnished 30+ day rentals</h3><p>Longer stays for relocation, temporary housing, and other furnished-rental needs, with a different pricing and management approach.</p><p><a class="arrow" href="/furnished-rental-management-denver">Furnished 30+ day rental management</a></p></div>
  </div>
  <p><a class="btn ghost" href="#evaluation">Find My Property's Fit</a></p>
</div></section>
'''

READY_STRIP = [('cd-slane-bath', 'Primary bath with a freestanding tub and plantation shutters'),
               ('cd-w39-bedroom', 'Bright bedroom with a cane headboard and a garden window'),
               ('cd-slane-kitchen', 'White kitchen with a dark wood island and glass front cabinets'),
               ('cd-w39-backyard', 'Backyard with gravel landscaping, a lawn, and Adirondack chairs')]
def ready():
    # Gate names from Sebastien's approved v2.1 copy; checked Nov 19 against Owner Onboarding Packet V6 (same six gates and three outcomes).
    gates = ['Agreement and intake', 'Rental compliance', 'Operational walkthrough and action plan',
             'Corrections and 150-point inspection', 'Inventory and operating setup', 'Guest-ready design and launch']
    items = ''.join(f'<li><span class="n" aria-hidden="true">{i + 1}</span><h3>{t}</h3></li>' for i, t in enumerate(gates))
    return f'''<section class="ready" id="ready"><div class="wrap">
  <div class="ready-top">
    <div><p class="kicker">5-Star Ready</p><h2 class="h2">The listing is the easy part. <em class="acc">Getting the home ready is the work.</em></h2></div>
    <div class="ready-copy">
      <p class="lede">A home needs more than attractive photos to be ready for guests. Our 5-Star Ready process covers safety, compliance, function, comfort, supplies, presentation and guest appeal.</p>
      <p class="lede">We identify what needs attention, coordinate appropriate work with approved partners including StayReady, and make a documented readiness decision. SkyRun has final launch approval.</p>
    </div>
  </div>
  <ol class="gates" aria-label="The six readiness gates, in order">{items}</ol>
  <div class="ready-foot">
    <p class="outcomes" aria-label="Readiness outcomes"><span class="o-ready">5-Star Ready</span><span class="o-cond">Conditional Approval</span><span class="o-hold">Hold</span></p>
    <p class="small fine">5-Star Ready is our operating standard for preparing a home. It is not a guarantee of five-star guest reviews or a promise that every home will launch.</p>
  </div>
  <div class="ready-strip">''' + ''.join(pic(n, a, parallax=False, sizes='(max-width: 700px) 150px, 25vw') for n, a in READY_STRIP) + '''</div>
</div></section>
'''

# Direction C (approved by Matt, Nov 18): people first. Until real photos exist these render as labeled
# placeholders on the private draft site. Before launch, add the files and set the names, or remove the blocks.
SEB_PORTRAIT = 'sebastien-guite'  # headshot from Sebastien, Nov 19 (SG-Head Shot.jpg in the shared photo folder)
#  # e.g. 'sebastien-portrait' (assets/img/people/<name>-800.webp), square crop for the hero card
SEB_LETTER = 'sebastien-guite'
#    # e.g. 'sebastien-vertical' (assets/img/people/<name>-800.webp), vertical portrait beside the letter
TEAM_PHOTO = None     # e.g. 'denver-team' (assets/img/people/<name>-1440.webp), wide, the team at a managed home

def lead_card():
    if SEB_PORTRAIT:
        ph = f'<img class="ph" src="/assets/img/people/{SEB_PORTRAIT}-square-256.webp" alt="Sebastien Guite" width="64" height="64">'
    else:
        return ''  # hidden until the portrait arrives
    return f'<div class="lead-card">{ph}<p><b>Sebastien Guite</b><br>Location Owner, SkyRun Vacation Rentals Denver Metro</p></div>'

def people():
    if TEAM_PHOTO:
        return (f'<section class="people" aria-label="The SkyRun Denver team"><div class="photo has-img"><img src="/assets/img/people/{TEAM_PHOTO}-1440.webp" '
                f'srcset="/assets/img/people/{TEAM_PHOTO}-800.webp 800w, /assets/img/people/{TEAM_PHOTO}-1440.webp 1440w" sizes="100vw" alt="The SkyRun Denver team at a managed home" loading="lazy" decoding="async"></div></section>\n')
    return ''  # hidden until the team photo arrives

SHOW_HOMES = True  # Review preview only. Set False at launch unless names, classifications, images and permissions are verified.

def homes():
    if not SHOW_HOMES:
        return ''
    labels = ['Photo: featured managed home, exterior at golden hour', 'Photo: kitchen, staged and guest ready',
              'Photo: primary bedroom', 'Photo: living room with character', 'Photo: back patio or yard']
    items = ''.join(f'<figure class="card" role="group" aria-roledescription="slide" aria-label="{i + 1} of {len(labels)}"><div class="photo" data-label="{l}"></div></figure>' for i, l in enumerate(labels))
    return f"""<section class="homes" id="homes">
  <div class="wrap head"><div><h2 class="word">Homes.</h2><p class="lede">A few of the homes we manage across Denver Metro.</p></div></div>
  <div class="carousel" data-carousel role="region" aria-roledescription="carousel" aria-label="Managed homes">
    <div class="slides" tabindex="0">{items}</div>
    {ctl(len(labels), 'home')}
  </div>
</section>
"""

def letter():
    portrait = (f'<div class="photo has-img portrait" style="margin-top:28px"><img src="/assets/img/people/{SEB_LETTER}-800.webp" srcset="/assets/img/people/{SEB_LETTER}-800.webp 800w, /assets/img/people/{SEB_LETTER}-1200.webp 1200w" sizes="(max-width: 700px) 176px, 420px" alt="Sebastien Guite, Location Owner of SkyRun Denver" width="800" height="991" loading="lazy" decoding="async"></div>' if SEB_LETTER else '')
    return '''<section class="letter" id="letter"><div class="wrap">
  <div><p class="kicker">From Sebastien</p><h2 class="h2">I'd rather give you a plan that holds up than <em class="acc">a number that sounds good.</em></h2>''' + portrait + '''</div>
  <div class="card">
    <p>I'm Sebastien, owner of SkyRun Denver.</p>
    <p>I believe there's a big difference between getting a property booked and managing it well.</p>
    <p>Before taking on a home, I want to understand what you're trying to accomplish, what the numbers suggest, what the property needs, and whether we can genuinely help.</p>
    <p>Sometimes short stays make sense. Sometimes a furnished 30+ day rental is the better move. And sometimes neither is the right answer.</p>
    <p>When we do manage your home, you should know what's happening, how it's performing, and who to call.</p>
    <p>If you're considering professional management, let's have a conversation about the property and see what makes sense.</p>
    <p class="sig">Sebastien Guite<br><span style="font-weight:400;color:var(--mute)">Location Owner, SkyRun Vacation Rentals Denver Metro</span></p>
  </div>
</div></section>
'''

def metro():
    small_map = MAP_SVG.replace(' data-city="', ' data-place="').replace('role="img" aria-label="Schematic map of the Denver metro with the nine communities SkyRun Denver serves"', 'aria-hidden="true" focusable="false"')
    return f'''<section class="metro" id="metro"><div class="wrap">
  <div>
    <h2 class="h2">Denver Metro. <em class="acc">Every property is different.</em></h2>
    <p class="lede">We manage short-term and furnished rentals across the Denver Metro area. Location, local requirements, property condition, and your goals all help determine the right approach.</p>
    <p><a class="arrow" href="/areas">Explore our service areas</a></p>
  </div>
  <div class="map mini">{small_map}<a class="map-link" href="/areas" aria-label="Explore our service areas"></a></div>
</div></section>
'''

# ---------------- A month with us: one home, one rental model (Matt, Dec 10) ----------------
# A home runs either short stays (1 to 29 nights) or furnished stays (30+ nights), never both in the same month.
# The homepage shows two illustrative homes behind a switch, and the statement follows the switch.
# Day codes: b booked night, t turnover or reset, s property care, i issue flagged at the turnover, m furnished night, v vacant.
MONTHS = {
    'str': {
        'tab': 'Short-term rental', 'sub': '1 to 29 nights',
        'kicker': 'Illustrative property: One owner. Their primary residence in Wash Park. One month.',
        'home': 'Wash Park home',
        'days': {1: 'b', 2: 'b', 3: 't', 4: 'b', 5: 'b', 6: 'b', 7: 't', 8: 'v', 9: 'v', 10: 'b', 11: 'b', 12: 'b', 13: 't',
                 14: 'b', 15: 'b', 16: 't', 17: 's', 18: 'v', 19: 'b', 20: 'b', 21: 'b', 22: 'ti', 23: 'b', 24: 'b', 25: 't',
                 26: 'v', 27: 'v', 28: 'b', 29: 'b', 30: 't'},
        'next': [],
        'labels': {3: 'turn', 7: 'turn', 13: 'turn', 16: 'turn', 17: 'care', 22: 'turn', 25: 'turn', 30: 'turn'},
        'ledger': [
            (1, 'Owner statement for October', 'Rental activity, fees, expenses and owner proceeds summarized under the management agreement.', 'Owner reporting'),
            (3, 'First turn of the month', 'Cleaning, linens, supplies and readiness work coordinated; any concerns documented and routed.', 'Operations'),
            (8, 'Rate reviewed for a Broncos home weekend', 'Comparable homes and event demand reviewed; pricing adjusted when the data warrants it.', 'Pricing'),
            (17, 'Property care visit between guests', "Work scheduled only under the home's agreed service plan; findings documented.", 'Property care'),
            (22, 'Turnover check flags an issue', 'A concern documented and routed for follow-up.', 'Operations'),
            (30, 'Lodging tax coordinated', 'Applicable responsibilities handled according to the booking channel and management arrangement.', 'Owner reporting'),
        ],
        'stats': None,   # counted from the calendar below
        'key': [('b', 'Short stay booked'), ('t', 'Turnover'), ('s', 'Property care visit'), ('i', 'Issue flagged and routed')],
    },
    'mtr': {
        'tab': 'Furnished 30+ day rental', 'sub': '30 nights or more',
        'kicker': 'Illustrative property: A furnished home rented by the month. One month.',
        'home': 'Furnished home',
        'days': {**{d: 'm' for d in range(1, 17)}, 6: 'ms', 17: 't', 18: 'v', 19: 's', **{d: 'm' for d in range(20, 31)}},
        'next': ['m'] * 5,
        'labels': {6: 'care', 17: 'reset', 19: 'ready', 20: 'move-in'},
        'ledger': [
            (1, 'Owner statement for October', 'Rental activity, fees, expenses and owner proceeds summarized under the management agreement.', 'Owner reporting'),
            (6, 'Property care during the stay', "Work scheduled only under the home's agreed service plan; findings documented.", 'Property care'),
            (17, 'Move-out and full reset', 'The first stay ends. The home is cleaned, reset, supplied, and checked for issues.', 'Operations'),
            (19, 'Readiness before arrival', 'The home is confirmed ready for the next furnished stay.', 'Operations'),
            (20, 'Furnished 30+ day stay begins', "A longer-stay request screened against the calendar, local rules, economics and the owner's goals, with the owner kept informed.", 'Owner relations'),
        ],
        'stats': None,
        'key': [('m', 'Furnished stay'), ('t', 'Move-out and reset'), ('s', 'Property care or readiness')],
    },
}
def _night_booked(m, d):
    c = m['days'].get(d, 'v')
    if 'b' in c or 'm' in c: return True
    if 't' in c:   # a turnover night is booked only when the next guest arrives that day
        n = m['days'].get(d + 1, 'm' if m['next'] else 'v')
        return 'b' in n or 'm' in n or 't' in n
    return False

def _stats(key):
    m = MONTHS[key]; days = m['days']
    nights = sum(_night_booked(m, d) for d in range(1, 31))
    turns = sum('t' in c for c in days.values()); care = sum('s' in c for c in days.values()); issues = sum('i' in c for c in days.values())
    if key == 'str':
        return [(nights, 'short stay nights'), (turns, 'turnovers'), (care, 'property care visit' if care == 1 else 'property care visits'), (issues, 'issue flagged and routed')]
    return [(nights, 'furnished nights'), (turns, 'move-out and reset'), (care, 'property care and readiness visits'), (1, 'new 30+ day stay begins')]

WEEK = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']   # November 1, 2026 is a Sunday

def _cal(key):
    m = MONTHS[key]; nums = {d for d, *_ in m['ledger']}
    cells = ''.join(f'<span class="wd" aria-hidden="true">{w}</span>' for w in WEEK)
    for d in range(1, 31):
        code = m['days'].get(d, 'v'); cls = ['d']
        if 'b' in code: cls.append('b')
        if 'm' in code: cls.append('m')
        if 't' in code: cls.append('t')
        if 's' in code: cls.append('s')
        if 'i' in code: cls.append('i')
        n = f' data-n="{sorted(nums).index(d) + 1}"' if d in nums else ''
        if d in nums: cls.append('n')
        lab = f'<em>{m["labels"][d]}</em>' if d in m['labels'] else ''
        cells += f'<div class="{" ".join(cls)}"{n}>{d}{lab}</div>'
    for i, code in enumerate(m['next']):
        cells += f'<div class="d m nx">{"Dec 1" if i == 0 else i + 1}</div>'
    keys = ''.join(f'<span><i class="{c}"></i>{t}</span>' for c, t in m['key']) + '<span><i class="num">1</i>Entry below</span>'
    rows = ''.join(f'<div class="row"><span class="t"><b>{i + 1}</b>Nov {d}</span><div><h3>{h}</h3><p>{p}</p></div><span class="who">{w}</span></div>'
                   for i, (d, h, p, w) in enumerate(m['ledger']))
    return f'''<div class="grid7" role="img" aria-label="Illustrative November calendar for a {m['tab'].lower()}. Numbered days match the entries below.">{cells}</div>
      <p class="keyrow">{keys}</p>
      <div class="ledger">{rows}</div>'''

def model_switch(label):
    return ('<div class="switch" role="tablist" aria-label="' + label + '">' + ''.join(
        f'<button type="button" role="tab" data-model="{k}" aria-selected="{"true" if k == "str" else "false"}"><b>{v["tab"]}</b><span>{v["sub"]}</span></button>'
        for k, v in MONTHS.items()) + '</div>')

def month_section():
    panels = ''
    for k, m in MONTHS.items():
        panels += f'''<div class="mpanel" data-panel="{k}"{'' if k == 'str' else ' hidden'}>
      <p class="kicker">{m['kicker']}</p>
      <div class="cal"><div class="head"><b>November</b><span>{m['home']}</span></div>
      {_cal(k)}</div>
    </div>'''
    return f'''<section class="hero month" id="month"><div class="wrap">
  <div class="hero-l"><div class="stick">
    <h2 class="disp sub">One home. Plenty of moving parts. <em class="acc">One accountable manager.</em></h2>
    <p class="lede">Pricing, guest communication, turnovers, property care, and owner reporting all require attention. Here's an illustrative look at how SkyRun coordinates the moving pieces throughout a month.</p>
    {model_switch('Rental model shown')}
  </div></div>
  <div class="mpanels">{panels}
    <p class="foot small">Illustrative timeline, not a record of actual bookings or results. Local eligibility, service schedules and management responsibilities vary by property and agreement.</p>
  </div>
</div></section>
'''

def statement_section():
    cards = ''
    for k, m in MONTHS.items():
        stats = ''.join(f'<div class="cell"><b>{n}</b><span>{t}</span></div>' for n, t in _stats(k))
        occ = ''.join(f'<i class="{("o-m" if k == "mtr" else "o-b") if _night_booked(m, d) else "o-v"}"></i>' for d in range(1, 31))
        cards += f'''<div class="stmt" data-panel="{k}"{'' if k == 'str' else ' hidden'}>
      <div class="top"><span>{m['home']}</span><span class="mo">November</span></div>
      <div class="occ" aria-hidden="true">{occ}</div>
      <div class="grid">{stats}</div>
    </div>'''
    return f'''<section class="record" id="statement"><div class="wrap">
  <div>
    <p class="kicker">Owner statement</p>
    <h2 class="h2">Your month, <em class="acc">in one statement.</em></h2>
    <p class="lede">A clear picture of rental activity, revenue, fees, expenses, and owner proceeds. Reservation details are available through your owner portal, and we're here to explain the numbers when questions come up.</p>
    <p class="small">Illustrative statement. Actual owner financial records remain private.</p>
  </div>
  <div class="stmt-wrap">{model_switch('Statement shown')}{cards}</div>
</div></section>
'''

# ---------------- Home ----------------
# Photos below the hero load at low priority (set where the page is written), so they never compete with it.
home = head('SkyRun Denver | Short-Term and Furnished Rental Management',
            'SkyRun Denver manages short-term and furnished 30+ day rentals in Denver, Arvada, Wheat Ridge, Lakewood, Englewood, Centennial, Golden, Boulder, and Evergreen.', '/', SCHEMA_HOME) + header('home', over=True) + """
<section class="hero-photo">
  <div class="photo" data-parallax data-label="Photo: a managed Denver home at golden hour, full bleed, licensed and credited"></div>
  <div class="wrap copy">
    <p class="kicker">Denver Metro · Short-term &amp; furnished 30+ day rental management</p>
    <h1 class="disp">The right rental strategy. <em class="acc">A home that's ready for it.</em></h1>
    <p class="lede">We look at your goals, local rules, and operating costs before recommending short stays, furnished 30+ day rentals, or neither. If the property is a fit, we help get it ready and manage the details.</p>
    <div class="acts"><a class="btn sun" href="#evaluation">Request a Property Evaluation</a><a class="btn glass" href="#month">See How We Work</a></div>
    """ + lead_card() + """
  </div>
</section>
""" + paths() + cred() + homes() + metro() + letter() + ready() + voice() + month_section() + """
<section class="band"><div class="photo" data-parallax data-label="Photo: the same home, interior, late afternoon, licensed and credited"></div></section>
""" + statement_section() + people() + split_home() + ask('home') + footer()
(SITE / 'index.html').write_text(bust(photos(home)).replace(' loading="lazy"', ' loading="lazy" fetchpriority="low"'))

# ---------------- Operations ----------------
ops = head('Operations | What Happens to Your Home Between Guests | SkyRun Denver',
           'One turnover, hour by hour. StayReady runs the cleaning, linens, restocking, inspections, and maintenance behind every SkyRun Denver stay.', '/operations', crumbs('Operations', '/operations')) + header('operations') + '''
<section class="hero"><div class="wrap">
  <div class="hero-l">
    <p class="kicker">Operations. A Tuesday in Wash Park, checkout at 10:00, check in at 4:00.</p>
    <h1 class="disp ops">Between checkout and check in, <em class="acc">the details matter.</em></h1>
    <p class="lede">A successful turnover is more than changing linens. The property needs to be cleaned, reset, supplied, checked for issues, and ready for the next arrival. StayReady, the <a href="https://www.gostayready.com/hospitality-field-operations" rel="noopener">hospitality field operations company</a> based here in Colorado, executes and documents its assigned field work. SkyRun Denver keeps responsibility for the overall rental program and owner communication.</p>
    <ol class="steps"><li>Plan the turn</li><li>Clean and reset</li><li>Flag and route issues</li><li>Confirm readiness for the next arrival</li></ol>
    <div class="acts"><a class="btn" href="#evaluation">Evaluate My Property</a><a class="btn ghost" href="#record">See the Record</a></div>
  </div>
  <h2 class="sr-only">One turnover, hour by hour</h2><div class="cal" aria-label="One turnover, hour by hour"><div class="ledger">
    <div class="head"><span>Time</span><span>What happened</span><span style="text-align:right">Who</span></div>
    <div class="row"><span class="t big">10:00</span><div><h3>Guests check out</h3><p>Smart lock code expires. Checkout photos requested from the guest.</p></div><span class="who">SkyRun Denver</span></div>
    <div class="row"><span class="t big">10:40</span><div><h3>Cleaning team arrives</h3><p>Two person crew working the <a href="https://www.gostayready.com/turnover-cleaning" rel="noopener">turnover checklist</a> across eight zones: kitchen, baths, floors, every surface.</p></div><span class="who">StayReady cleaning</span></div>
    <div class="row"><span class="t big">12:15</span><div><h3>Linens swapped, not washed onsite</h3><p>Fresh set from the linen program. Used set bagged for the laundry route.</p></div><span class="who">StayReady linens</span></div>
    <div class="row"><span class="t big">1:05</span><div><h3>Restocked to par</h3><p>Paper, soap, coffee, dish pods. Counts logged against the home's par list.</p></div><span class="who">StayReady restocking</span></div>
    <div class="row"><span class="t big">1:40</span><div><h3>Inspection, every room</h3><p>A <a href="https://www.gostayready.com/inspections" rel="noopener">readiness inspection</a>: appliances, fixtures, locks, thermostat, staging. Loose bath fan noted and sent to maintenance.</p></div><span class="who">StayReady inspection</span></div>
    <div class="row"><span class="t big">2:30</span><div><h3>Bath fan tightened</h3><p>Same day. Before and after photos attached to the home's record.</p></div><span class="who">StayReady maintenance</span></div>
    <div class="row"><span class="t big now">3:10</span><div><h3>Guest ready</h3><p>Record closed. Every step, photo, and count documented for the home.</p></div><span class="who">SkyRun Denver</span></div>
    <div class="row"><span class="t big">4:00</span><div><h3>Next guests check in</h3><p>New lock code live. Welcome message sent.</p></div><span class="who">SkyRun Denver</span></div>
    <p class="foot">Illustrative timeline. Actual tasks depend on each home's agreed service plan.</p>
  </div></div>
</div></section>

<section class="band"><div class="photo" data-parallax data-label="Photo: courtyard, guest ready"></div></section>

<section class="record" id="record"><div class="wrap">
  <div>
    <h2 class="word">The <em class="acc">record.</em></h2>
    <p class="lede" style="margin-top:18px"><strong style="color:var(--ink)">Documented after every stay.</strong></p>
    <p class="lede">Not a monthly summary. The actual checklist, photos, counts, and issues from each turnover, kept on the home's record.</p>
    <ul class="rp-holds">
      <li><b>Checklist by zone.</b> Every room and outdoor space, marked complete or flagged.</li>
      <li><b>Time stamped photos.</b> What the home looked like before the next guest arrived.</li>
      <li><b>Issues and who fixed them.</b> What was found, where it was routed, and when it closed.</li>
      <li><b>Supply counts.</b> Restocked against your home's par levels, so nothing runs out mid stay.</li>
    </ul>
    <p class="small" style="margin-top:20px">StayReady executes and documents its assigned field work. SkyRun Denver shares what matters with you.</p>
  </div>
  <div class="report" aria-label="Sample turnover report">
    <div class="rp-head">
      <div><p class="rp-lbl">Sample turnover report</p><p class="rp-title">Wash Park home</p></div>
      <span class="rp-status">Guest ready</span>
    </div>
    <dl class="rp-meta"><div><dt>Inspected by</dt><dd>StayReady</dd></div><div><dt>Turn closed</dt><dd>3:10 PM</dd></div><div><dt>Next arrival</dt><dd>4:00 PM</dd></div></dl>
    <div class="rp-stats">
      <div><b>8</b><span>zones checked</span></div>
      <div><b>14</b><span>photos attached</span></div>
      <div><b>1</b><span>issue fixed same day</span></div>
      <div><b>0</b><span>open items at check in</span></div>
    </div>
    <div class="rp-sec">
      <div class="rp-sec-h"><span class="rp-n">01</span><h3>Photo record</h3><span class="rp-count">14 photos</span></div>
      <div class="rp-photos">
        <figure><img src="/assets/img/homes/madison-dining-800.webp" alt="" loading="lazy" decoding="async"><figcaption>Dining</figcaption></figure>
        <figure><img src="/assets/img/homes/madison-primary-800.webp" alt="" loading="lazy" decoding="async"><figcaption>Primary bedroom</figcaption></figure>
        <figure><img src="/assets/img/homes/madison-bath-800.webp" alt="" loading="lazy" decoding="async"><figcaption>Primary bath</figcaption></figure>
        <figure class="more"><img src="/assets/img/homes/madison-courtyard-800.webp" alt="" loading="lazy" decoding="async"><figcaption>Courtyard</figcaption><span>+10</span></figure>
      </div>
    </div>
    <div class="rp-sec">
      <div class="rp-sec-h"><span class="rp-n">02</span><h3>Readiness checklist</h3><span class="rp-count">8 of 8 zones</span></div>
      <ul class="rp-zones">
        <li>Entry and access</li><li>Kitchen</li><li>Living areas</li><li>Bedrooms</li>
        <li>Bathrooms</li><li>Linens staged</li><li>Supplies to par</li><li>Outdoor spaces</li>
      </ul>
    </div>
    <div class="rp-sec">
      <div class="rp-sec-h"><span class="rp-n">03</span><h3>Issues and routing</h3><span class="rp-count">2 logged, 0 open</span></div>
      <ul class="rp-issues">
        <li><div><b>Primary bath fan loose</b><span>Found at 1:40 PM inspection. Routed to maintenance, tightened 2:30 PM, before and after photos attached.</span></div><em class="ok">Fixed</em></li>
        <li><div><b>Phone charger left in bedroom 2</b><span>Bagged, labeled, and logged for the guest.</span></div><em>Logged</em></li>
      </ul>
    </div>
    <div class="rp-sec">
      <div class="rp-sec-h"><span class="rp-n">04</span><h3>Supply counts</h3><span class="rp-count">Counted against par</span></div>
      <ul class="rp-par">
        <li><span>Coffee pods</span><b>20 of 20</b></li><li><span>Paper towels</span><b>6 of 6</b></li><li><span>Dish pods</span><b>24 of 24</b></li><li><span>Bath towels</span><b>8 of 8</b></li>
      </ul>
    </div>
    <p class="note">Sample record. Figures vary by home and stay.</p>
  </div>
</div></section>
''' + split('operations') + ask('operations') + footer()
(SITE / 'operations.html').write_text(bust(photos(ops)).replace('<section class="band">', '<section class="band">', 1))

# ---------------- Areas ----------------
chips = ''.join(f'<button class="chip" type="button" data-city="{c}" aria-pressed="false">{c}</button>' for c in CITIES)
rules = ''.join(f'<li><b>{c}<small>Reviewed {reviewed(c)}</small></b><p>{RULES[c][0]} <a href="{RULES[c][1]}" rel="noopener" class="src">{src_label(c)}</a>. <a href="#evaluation" data-city="{c}">Start in {c}</a></p></li>' for c in CITIES)
areas = head('Areas We Serve | Denver Metro Rental Management | SkyRun Denver',
             'Short-term and furnished rental management in Denver, Arvada, Wheat Ridge, Lakewood, Englewood, Centennial, Golden, Boulder, and Evergreen. Each city has its own rules.', '/areas', crumbs('Areas We Serve', '/areas')) + header('areas', dark=True) + f'''
<section class="maphero"><div class="wrap">
  <div>
    <h1>The Denver metro is not one <em class="acc">rental market.</em></h1>
    <p class="lede">Rules, property types, owner priorities, and demand patterns change across Denver, Arvada, Wheat Ridge, Lakewood, Englewood, Centennial, Golden, Boulder, and Evergreen. We start with your address and the city's current requirements before making a recommendation.</p>
    <p class="pickline" id="pl">Pick your community to check your property's fit</p>
    <div class="chips" role="group" aria-labelledby="pl">{chips}</div>
  </div>
  <div class="map">
    {MAP_SVG}
    <p class="key">Schematic, not to scale. Tap a community to start an evaluation there.</p>
  </div>
</div></section>

<section class="g-band">''' + pic('cd-speer-aerial', 'Speer Boulevard and Cherry Creek with the downtown Denver skyline', '65% 60%') + f'''</section>

<section class="areas" id="rules"><div class="wrap">
  <h2 class="h2">Every city writes its own rules. We know them.</h2>
  <p class="lede">Short-term rental licensing, primary residence requirements, and lodging tax differ from one city line to the next. The evaluation starts by reading the rules that apply to your home.</p>
  <ul class="rules">{rules}</ul>
  <p class="small" style="margin-top:20px">Rules summaries are verified against each city's current code and carry the date they were last reviewed. They are general information, not legal advice or a guarantee that a specific home qualifies.</p>
</div></section>
''' + ask('areas') + footer()
(SITE / 'areas.html').write_text(areas)

# ---------------- Thank you ----------------
def fix_cta(html):
    return html.replace('href="#evaluation"', 'href="/#evaluation"')

thanks = head('Evaluation Requested | SkyRun Denver', 'Your property evaluation request is in. The SkyRun Denver team follows up to schedule a walkthrough.', '/thank-you',
              '<meta name="robots" content="noindex">') + header('thanks') + '''
<section class="thanks"><div class="wrap">
  <p class="kicker">Evaluation requested</p>
  <h1 class="h2">Thanks for reaching out.</h1>
  <p class="lede">We will review your information and be in touch soon. If anything is urgent, call <a href="tel:+17207281997">720-728-1997</a>.</p>
  <div style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn ghost" href="/operations">See What Happens Between Guests</a><a class="btn ghost" href="/areas">Read Your City's Rules</a></div>
</div></section>
''' + footer().replace('<a class="btn mcta" href="#evaluation">Request a Property Evaluation</a>', '')
(SITE / 'thank-you.html').write_text(fix_cta(thanks))

# ---------------- Privacy ----------------
def fix_cta(html):
    return html.replace('href="#evaluation"', 'href="/#evaluation"')

privacy = head('Privacy | SkyRun Denver', 'How SkyRun Denver collects, uses, and protects the information you share through skyrundenver.com.', '/privacy') + header('privacy', dark=True) + """
<section class="legal"><div class="wrap">
  <p class="kicker">Privacy</p>
  <h1 class="h2">How we handle your information.</h1>
  <p class="small">Effective November 19, 2026</p>
  <p>This notice covers skyrundenver.com, operated by SkyRun Denver, an independently owned and operated SkyRun Vacation Rentals location serving the Denver Metro area. It explains what we collect through this site, how we use it, and the choices you have.</p>

  <h2>What we collect</h2>
  <p><b>Information you give us.</b> When you request a property evaluation, we collect your name, email, phone number, property city, property type, the rental approach you are considering, your target start, how you heard about us, and anything you add in the notes field.</p>
  <p><b>Information collected automatically.</b> When you visit the site, we and our service providers may collect the page you arrived on, the referring page or campaign (such as UTM tags or a Google click ID), your browser and device type, and general location based on your IP address. Some of this is collected with cookies or similar technologies.</p>

  <h2>How we use it</h2>
  <ul>
    <li>To respond to your inquiry, evaluate your property, and follow up about management.</li>
    <li>To understand how owners find us and which pages and campaigns are useful.</li>
    <li>To measure and improve our advertising, including showing relevant ads to people who visited the site.</li>
    <li>To keep the site secure and working properly.</li>
  </ul>
  <p>We do not sell your personal information.</p>

  <h2>Who we share it with</h2>
  <p>We share information only with service providers that help us run the site and our business, such as our website host and form processor (Netlify), our customer relationship management system (HubSpot), analytics and advertising platforms (such as Google and Meta), and SkyRun Vacation Rentals systems used to manage owner relationships. We may also share information when required by law.</p>

  <h2>Cookies and your choices</h2>
  <p>You can block or delete cookies in your browser settings. You can manage ad personalization through <a href="https://adssettings.google.com" rel="noopener">Google Ads Settings</a> and your Facebook or Instagram ad preferences, and you can opt out of Google Analytics with the <a href="https://tools.google.com/dlpage/gaoptout" rel="noopener">Google Analytics opt out browser add on</a>.</p>
  <p>If we contact you by email, you can unsubscribe at any time using the link in the message or by replying to ask us to stop.</p>

  <h2>Access, correction, and deletion</h2>
  <p>You can ask us what information we hold about you, ask us to correct it, or ask us to delete it. Email <a href="mailto:denver@skyrun.com">denver@skyrun.com</a> or call <a href="tel:+17207281997">720-728-1997</a>. We will respond within a reasonable time and may need to confirm your identity first.</p>

  <h2>How long we keep it</h2>
  <p>We keep inquiry information for as long as it is useful to respond to you and manage any resulting relationship, and as required for our records. We delete or anonymize it when it is no longer needed.</p>

  <h2>Security</h2>
  <p>We use reasonable safeguards to protect the information you share, including encrypted connections to this site. No method of transmission or storage is completely secure.</p>

  <h2>Other sites</h2>
  <p>This site links to other sites, including the owner login and SkyRun Vacation Rentals pages. Their privacy practices are governed by their own policies.</p>

  <h2>Children</h2>
  <p>This site is intended for property owners and is not directed to children under 13. We do not knowingly collect information from children.</p>

  <h2>Changes and contact</h2>
  <p>We may update this notice from time to time and will change the effective date above when we do. Questions can go to <a href="mailto:denver@skyrun.com">denver@skyrun.com</a>.</p>
</div></section>
""" + footer()
(SITE / 'privacy.html').write_text(fix_cta(privacy))

# ---------------- 404 ----------------
nf = head('Page Not Found | SkyRun Denver', 'This page could not be found.', '/404', '<meta name="robots" content="noindex">') + header('404', dark=True) + """
<section class="thanks"><div class="wrap">
  <p class="kicker">Page not found</p>
  <h1 class="h2">This page moved or never existed.</h1>
  <p class="lede">Start from the homepage, or tell us about your property and we will take it from there.</p>
  <div style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn" href="/">Go to the Homepage</a><a class="btn ghost" href="/#evaluation">Request a Property Evaluation</a></div>
</div></section>
""" + footer()
(SITE / '404.html').write_text(fix_cta(nf))

# ---------------- Owner guide pages (Dec 10, 2026) ----------------
# Copy approved by Sebastien on Dec 8, 2026 ("approved with these edits, then go ahead and publish"), with his edits applied:
# setup cost wording, screening line, Janet Ashurst's quote, rating without a review count, license answer, FAQ cities,
# and "Who will I deal with?". City rules rechecked against each source on Dec 10.
SETUP_COSTS = ('We do not charge an onboarding fee. Before a home goes live, the owner pays the setup costs for that home, such as '
               'the initial deep clean, the property maintenance walkthrough, linen start-up, and any repairs or items needed to meet '
               'our brand standards. Some homes also have monthly program costs, such as preventative property care and linen service. '
               'We list every one for your home before you commit.')
SERVED = 'Denver, Arvada, Wheat Ridge, Lakewood, Englewood, Centennial, Golden, Boulder, and Evergreen'

def _faq_ld(pairs):
    import re
    strip = lambda s: re.sub(r'<[^>]+>', '', s)
    return ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in pairs]})

def _faq(pairs):
    return '<div class="g-faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in pairs) + '</div>'

def _bul(items):
    return '<ul class="g-list">' + ''.join(f'<li><b>{t}</b> {d}</li>' if t else f'<li>{d}</li>' for t, d in items) + '</ul>'

# ---------------- Owner page components (v2.1, Dec 10): each section's shape follows its content ----------------
# The words are Sebastien's approved copy, unchanged. Only the layout varies: feature grids, checklist and photo
# splits, a step timeline, fact tiles, a cost panel, a testimonial band, and FAQ with a direct contact card.
ICON = {
    'home': 'M3 11l9-7 9 7M5 10v10h14V10', 'swap': 'M7 4L3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7', 'trend': 'M3 17l6-6 4 4 8-8M15 7h6v6',
    'tag': 'M3 12V4h8l10 10-8 8zM7.5 7.5h.01', 'calendar': 'M4 6h16v14H4zM4 10h16M8 3v5M16 3v5', 'chat': 'M4 5h16v11H9l-5 4z',
    'shield': 'M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5 4.5-5', 'wrench': 'M14.5 6.5a4 4 0 0 0-5 5L4 17l3 3 5.5-5.5a4 4 0 0 0 5-5l-2.5 2.5-2.5-.5-.5-2.5z',
    'doc': 'M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h7', 'receipt': 'M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6',
    'person': 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c1-4 4.5-6 8-6s7 2 8 6', 'camera': 'M4 7h4l2-3h4l2 3h4v13H4zM12 17a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z',
    'eye': 'M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z', 'check': 'M5 12l4.5 4.5L19 7',
}
def svg(k, cls='ico'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{ICON[k]}"/></svg>'

def _slug(h):
    import re
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', h).lower()).strip('-')

def features(h, items, icons, tone='white', tail='', cols=3):
    cards = ''.join(f'<li>{svg(i)}<h3>{t}</h3><p>{d}</p></li>' for (t, d), i in zip(items, icons))
    return f'<section class="gx {tone}" id="{_slug(h)}"><div class="wrap"><h2>{h}</h2><ul class="feat c{cols}">{cards}</ul>{tail}</div></section>\n'

def checks(h, items, photo, tone='white', tail='', flip=False):
    name, alt, pos = photo
    rows = ''.join(f'<li>{svg("check", "ck")}<span>{t}</span></li>' for t in items)
    return (f'<section class="gx {tone}" id="{_slug(h)}"><div class="wrap sx{" flip" if flip else ""}">'
            f'<figure class="split-ph">{pic(name, alt, pos, parallax=False)}</figure>'
            f'<div><h2>{h}</h2><ul class="checks">{rows}</ul>{tail}</div></div></section>\n')

def steps(h, items, tail=''):
    li = ''.join(f'<li><span class="sn" aria-hidden="true">{n + 1}</span><h3>{t}</h3><p>{d}</p></li>' for n, (t, d) in enumerate(items))
    return f'<section class="gx dark" id="{_slug(h)}"><div class="wrap"><h2>{h}</h2><ol class="stepper">{li}</ol>{tail}</div></section>\n'

def tiles(items, tone='air', photo=None):
    cards = ''.join(f'<article class="tile" id="{_slug(h)}"><h2>{h}</h2>{body}</article>' for h, body in items)
    if photo:
        name, alt, pos = photo
        cards += f'<figure class="tile ph">{pic(name, alt, pos, parallax=False)}</figure>'
    return f'<section class="gx {tone} tiles"><div class="wrap"><div class="tile-grid n{len(items) + (1 if photo else 0)}">{cards}</div></div></section>\n'

def costs(h, text, extra=''):
    first, rest = text.split('. ', 1)
    return (f'<section class="gx white" id="{_slug(h)}"><div class="wrap"><div class="cost">'
            f'<div><h2>{h}</h2><p class="big">{first}.</p></div>'
            f'<div><p>{rest}</p>{extra}<p><a class="btn sun" href="#evaluation">Request a Property Evaluation</a></p></div>'
            f'</div></div></section>\n')

def note(html):
    return f'<section class="gx notewrap"><div class="wrap"><div class="g-note">{html}</div></div></section>\n'

def quote_band(text, name, photo, extra=''):
    pname, alt, pos = photo
    return (f'<section class="qband">{pic(pname, alt, pos)}<div class="wrap"><figure class="g-quote">'
            f'<blockquote>{text}</blockquote><figcaption><cite>{name}</cite><span>Google review</span></figcaption></figure>{extra}</div></section>\n')

def contact_card():
    return (f'<div class="contact"><img src="/assets/img/people/{SEB_PORTRAIT}-square-256.webp" alt="" width="64" height="64">'
            '<p><b>Sebastien Guite</b><br>Location Owner, SkyRun Vacation Rentals Denver Metro</p>'
            '<p class="ph-line"><a href="tel:+17207281997">720-728-1997</a></p>'
            '<p><a class="btn sun" href="#evaluation">Request a Property Evaluation</a></p></div>')

def faq_block(h, pairs, tone='air', card=True):
    return (f'<section class="gx {tone}" id="{_slug(h)}"><div class="wrap faqgrid"><div><h2>{h}</h2>{contact_card() if card else ""}</div>'
            f'<div>{_faq(pairs)}</div></div></section>\n')

def _secnav(body):
    import re
    found = re.findall(r'<(?:section|article) class="[^"]*" id="([^"]+)">(?:(?!<section|<article).)*?<h2>(.*?)</h2>', body, re.S)
    items = ''.join(f'<a href="#{i}">{re.sub(r"<[^>]+>", "", h)}</a>' for i, h in found)
    return f'<nav class="secnav toc" aria-label="On this page"><div class="wrap"><span>On this page</span>{items}</div></nav>' if items else ''

def crumbline(label):
    return f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{label}</span></nav>'

def page_hero(kicker, h1, lede, hero):
    name, alt, pos = hero
    return f'''<section class="g-hero">{pic(name, alt, pos, eager=True)}<div class="wrap">
  {crumbline(kicker)}
  <h1>{h1}</h1>
  <p class="lede">{lede}</p>
  <p><a class="btn sun" href="#evaluation">Request a Property Evaluation</a></p>
</div></section>'''

def guide(key, path, title, desc, crumb, kicker, h1, lede, body, faq=None, ask_label=None, ask_h=None, ask_p=None, hero=None, band=None):
    import re
    extra = crumbs(crumb, path) + (_faq_ld(faq) if faq else '')
    b = (f'<section class="g-band">{pic(*band)}</section>' if band else '')
    q = faq_block('Questions owners ask', faq) if faq else ''
    page = head(title, desc, path, extra) + header(key, over=True) + page_hero(kicker, h1, lede, hero) + _secnav(body + q) + f'''
<div class="g-body">
{body}
</div>
{b}
{q}
''' + ask(ask_label or crumb, ask_h, ask_p) + footer()
    (SITE / f'{key}.html').write_text(bust(photos(page)))

# Page 1: Furnished 30+ day rental management
guide('furnished-rental-management-denver', '/furnished-rental-management-denver',
      'Furnished 30+ Day Rental Management in Denver | SkyRun',
      'Locally owned management for furnished 30+ day rentals in Denver Metro. Pricing, tenant screening, property care and monthly owner statements.',
      'Furnished 30+ Day Rentals', 'Furnished 30+ day rentals',
      'Furnished 30+ day rental management in <em class="acc">Denver Metro.</em>',
      f'Some homes earn more, with less wear, on stays of a month or longer. We manage furnished rentals for owners in {SERVED}, and we will tell you plainly whether a longer-stay approach suits your property.',
      features('Why owners choose stays of 30 nights or more', [
          ('It fits more properties.', 'Several Denver Metro cities limit stays under 30 nights to a primary residence. A furnished rental of 30 nights or more is treated differently, which opens the door for second homes and investment properties.'),
          ('Fewer move-ins and move-outs.', 'One guest for a month or more means less turnover and less wear than back to back short stays.'),
          ('Steadier income.', 'Longer bookings reduce gaps on the calendar and make the month easier to predict.')], ['home', 'swap', 'trend'])
      + tiles([('What the rules say', '<p>In Denver, stays of 30 nights or more fall under the residential rental property license, not the short-term rental license. Other cities set their own requirements. We start every evaluation by reading the rules that apply to your address. <a href="/areas">See the rules for each city</a>.</p><p class="small">This is general information, not legal advice or a guarantee that a specific home qualifies.</p>'),
                ('Who stays in a furnished rental', '<p>People relocating to Denver, traveling nurses and other professionals on assignment, corporate travelers, and households placed by an insurer during a repair.</p>'),
                ('Short stays, furnished stays, or both', '<p>Some owners run both: short stays in peak months and a furnished stay through the slower season. Whether that works depends on your city\'s rules and your home. We will show you the options side by side before recommending one. <a href="/short-term-rental-management-denver">Short-term rental management in Denver</a>.</p>')],
              photo=('cd-w39-kitchen', 'Galley kitchen with blue lower cabinets and a vintage runner', '50% 50%'))
      + features('What we manage', [
          ('Pricing and listing.', 'Monthly rates set against comparable furnished homes and adjusted with demand.'),
          ('Screening and agreements.', 'Each longer-stay request is reviewed against your calendar, the local rules, the numbers, and your goals. We screen every request and keep you informed.'),
          ('Guest communication.', 'One point of contact for the guest from inquiry through move-out.'),
          ('Property care.', 'Readiness before arrival, care during the stay where your service plan includes it, and a full reset after move-out.'),
          ('Owner reporting.', 'A monthly statement showing rental activity, fees, expenses, and owner proceeds.')],
          ['tag', 'shield', 'chat', 'wrench', 'doc'], tone='white',
          tail='<p class="feat-tail">We list furnished stays on Furnished Finder, Zillow, and Airbnb, and work with corporate, insurance, and nursing housing sites.</p>')
      + costs('What it costs to start', SETUP_COSTS, '<p>The management fee depends on the home and the rental approach, and we go through it with you during your evaluation.</p>'),
      faq=[('Does my home need to be furnished already?', 'It needs to be fully furnished and equipped before the first stay. If it is not there yet, our 5-Star Ready process identifies what is missing.'),
           ('Can I use the home between stays?', 'Yes, when the home is not booked. You reserve your dates as an owner reservation in the owner portal. Because furnished stays run a month or longer, the open windows between them are fewer than with short stays, and the home is not available to you while a guest is in residence.'),
           ('How long is a typical stay?', 'Most furnished stays run 30 to 60 days. Some extend to 90 or 120 days.')],
      hero=('brick-living', 'Living room with exposed brick walls and mid century chairs', '50% 50%'),
      band=('cd-slane-dining', 'Dining room with stone walls and an arched window', '50% 50%'),
      ask_label='furnished', ask_h='Find out if a furnished rental fits your home.',
      ask_p='Tell us about the property and what you want from it. We will review the fit and talk through sensible next steps.')

# Page 2: Switching rental managers
guide('switch-rental-managers-denver', '/switch-rental-managers-denver',
      'Switching Vacation Rental Managers in Denver | SkyRun',
      'Unhappy with your Airbnb or vacation rental manager? SkyRun Denver is locally owned, rated 5.0 on Google, and charges no onboarding fee.',
      'Switching Managers', 'Switching rental managers',
      'Thinking about changing your <em class="acc">rental manager?</em>',
      'If you are not sure what is happening at your home, how it is performing, or who to call, it may be time for a second opinion. SkyRun Denver is locally owned, and you work directly with the owner.',
      checks('Signs it may be time', ['You hear about problems from guests or neighbors before you hear from your manager.',
          'Statements arrive late or are hard to follow.', 'Pricing has not been reviewed in months.',
          'Reviews mention the condition of the home.', 'You cannot reach a person who knows your property.'],
          ('cd-w39-living', 'Open kitchen and living room with a garden view', '50% 50%'))
      + features('What changes with SkyRun Denver', [
          ('One accountable manager.', 'Sebastien Guite owns and operates SkyRun Denver. You have his number.'),
          ('A documented record of every turnover.', 'Checklists, photos, supply counts, and any issue found, kept on the home\'s record. <a href="/operations">See how operations work</a>.'),
          ('A statement you can read.', 'Rental activity, revenue, fees, expenses, and owner proceeds each month, with reservation detail in your owner portal.'),
          ('An honest read on the home.', 'We will tell you if short stays, furnished 30+ day stays, or neither makes sense.')],
          ['person', 'camera', 'doc', 'eye'], tone='air', cols=4)
      + quote_band(JANET, 'Janet Ashurst', ('cd-cali-kitchen', 'Kitchen with white cabinets and an exposed brick wall', '50% 50%'),
          f'<p class="g-rate"><b class="stars" aria-hidden="true">★</b> Rated 5.0 on Google. <a href="{GBP}" rel="noopener">Read our Google reviews</a></p>')
      + steps('How the switch works', [
          ('Evaluation.', 'We review your home, your current results, and what you want to change.'),
          ('Notice to your current manager.', 'You confirm the notice period and obligations in your present agreement.'),
          ('Walkthrough and action plan.', 'We identify what the home needs to meet our 5-Star Ready standard and brand requirements.'),
          ('Transition.', 'Your current manager stops taking new reservations and hosts the stays already on the calendar. SkyRun Denver builds a new listing for the home.'),
          ('Launch.', 'The home goes live under SkyRun once it passes inspection and any required license is approved.')],
          '<p class="step-tail">Timing depends on your situation, your current manager\'s remaining bookings, the readiness of the home, and licensing approval.</p>')
      + costs('What it costs to switch', SETUP_COSTS),
      faq=[('Will I keep my reviews?', 'No. Reviews cannot be transferred, because the home starts on a new listing managed by SkyRun Denver.'),
           ('Will there be a gap in bookings during the change?', 'It depends on how far out your current manager has the calendar booked. Those stays are completed under your current manager before the home relaunches.'),
           ('What if my license is in my current manager\'s name?', 'Licenses should be in the owner\'s name. If yours is in your current manager\'s name, we will help you apply in your own name before the home relaunches.')],
      hero=('townhome-exterior', 'Modern two story Denver townhome with a fenced front yard', '50% 55%'),
      ask_label='switching', ask_h='Get a second opinion on your rental.',
      ask_p='Share a few details and we will tell you what we would do differently, and whether a change is worth it.')

# Page 3: Short-term rental management in Denver
guide('short-term-rental-management-denver', '/short-term-rental-management-denver',
      'Short-Term Rental Management in Denver | SkyRun Denver',
      'Airbnb and short-term rental management for eligible Denver homes. Denver requires a primary residence for stays under 30 nights. See if your home fits.',
      'Short-Term Rentals in Denver', 'Short-term rentals in Denver',
      'Short-term rental management <em class="acc">in Denver.</em>',
      'Pricing, guests, turnovers, and owner reporting for eligible homes, managed by a locally owned team.',
      note('<p><b>Read this first.</b> In the City and County of Denver, a short-term rental license covers stays of 29 nights or fewer and requires the home to be the host\'s primary residence. If the property is a second home or an investment property inside Denver city limits, short stays are not an option. <a href="/furnished-rental-management-denver">A furnished 30+ day rental may be</a>.</p>')
      + checks('Who this is for', ['Owners who live in their Denver home and rent it while they travel.',
          'Owners with a primary residence that sits empty part of the year.',
          'Owners in nearby cities with different rules. Centennial, for example, states no primary residence requirement on its city pages. <a href="/areas">See the rules for each city</a>.'],
          ('cd-ames-living', 'Living room with a cognac leather sofa and blue abstract art', '50% 50%'),
          tail='<p class="check-tail">Not sure which rules apply to your address? That is the first thing we check.</p>')
      + features('What we manage', [
          ('Pricing.', 'Rates reviewed against comparable homes and event demand, and adjusted when the data supports it.'),
          ('Listings and reservations.', 'Airbnb, Vrbo, Booking.com, Homes &amp; Villas by Marriott Bonvoy, and direct bookings.'),
          ('Guest screening and communication.', 'From inquiry through checkout. Most short stays run three to seven nights.'),
          ('Turnovers and property care.', 'Each turnover is planned, completed, inspected, and documented with photos. Field work is carried out by StayReady, our independent field operations partner. SkyRun Denver remains accountable to you.'),
          ('Owner reporting.', 'A monthly statement of rental activity, fees, expenses, and owner proceeds, with proceeds paid on the 15th for the previous month.'),
          ('Lodging tax.', 'Coordinated where SkyRun Denver controls the receipts.')],
          ['tag', 'calendar', 'chat', 'home', 'doc', 'receipt'], tone='air')
      + tiles([('Licensing', '<p>Licenses and permits stay in your name. We help you understand eligibility and what the city requires. We cannot guarantee that a specific home will be licensed.</p>'),
               ('Getting the home ready', '<p>Our 5-Star Ready process covers safety, compliance, function, comfort, supplies, and presentation, and ends with a documented readiness decision. It is our operating standard, not a promise of five-star reviews.</p>')],
              tone='white', photo=('cd-kstultz-kitchen', 'Kitchen with a long blue island and leather counter stools', '50% 50%'))
      + costs('What it costs to start', SETUP_COSTS),
      faq=[('I own a rental property in Denver that I do not live in. Can you manage it as an Airbnb?', 'Not for stays under 30 nights. Denver limits short-term rental licenses to a primary residence. We can evaluate it as a furnished 30+ day rental.'),
           ('How much can my home earn?', 'We provide revenue ranges only when the data supports them, after we have reviewed the property.'),
           ('Can I use my home between stays?', 'Yes. Place an owner reservation in the owner portal and those dates come off the calendar.')],
      hero=('patio-firepit', 'Stone patio with built in seating around a fire pit', '50% 62%'),
      band=('cd-slane-great-room', 'Vaulted great room with arched French doors', '50% 55%'),
      ask_label='short-term', ask_h='See if your Denver home qualifies.',
      ask_p='Tell us about the property. We will check the rules for your address first, then talk through the options.')

# Page 4: Owner FAQ
FAQ_GROUPS = [
    ('Fees and costs', [
        ('Do you charge an onboarding fee?', SETUP_COSTS),
        ('What is your management fee?', 'It depends on the home and the rental approach. We go through it with you during your evaluation.'),
        ('How and when am I paid?', 'You receive a monthly owner statement, and net proceeds are paid on the 15th of each month for the previous month.')]),
    ('Rules and licensing', [
        ('Can I run an Airbnb in Denver?', 'Only at your primary residence. Denver\'s short-term rental license covers stays of 29 nights or fewer and requires the home to be the host\'s primary residence.'),
        ('What if my property is not my primary residence?', 'Stays of 30 nights or more fall under Denver\'s residential rental property license instead. A furnished 30+ day rental is often the route for second homes and investment properties. <a href="/furnished-rental-management-denver">Furnished 30+ day rental management</a>.'),
        ('Are the rules the same across the metro area?', 'No. Each city writes its own. Arvada, Wheat Ridge, Lakewood, Englewood, Centennial, Golden, Boulder, and Evergreen each have different licensing, residency, and tax requirements. <a href="/areas">See the rules for each city</a>.'),
        ('Who holds the license?', 'You do. Licenses and permits stay in the owner\'s name.')]),
    ('Working with SkyRun Denver', [
        ('Which areas do you serve?', f'{SERVED}. If your home is in another Denver Metro city, ask us.'),
        ('Who will I deal with?', 'Sebastien Guite, the owner of SkyRun Denver, and our operations team.'),
        ('Who does the work at the home between guests?', 'StayReady, an independent field operations company based in Colorado, carries out assigned turnovers, inspections, and approved on-site services, and documents each one. SkyRun Denver manages the rental program and remains accountable to you.'),
        ('Will you take any home?', 'No. A home has to meet our 5-Star Ready standard and SkyRun brand requirements. We also look at your goals, local rules, and operating costs first. Sometimes the answer is that neither short stays nor furnished stays make sense.'),
        ('How long is the agreement?', 'The management agreement is month to month, with 30 days\' notice to end it. The full terms are in the agreement itself.')]),
    ('Switching and getting started', [
        ('I already have a manager. How do I switch?', 'Start with an evaluation. We review your current setup and walk you through the steps. <a href="/switch-rental-managers-denver">How switching works</a>.'),
        ('What happens to my existing bookings and reviews when I switch?', 'Your current manager stops taking new reservations and hosts the stays already booked. Reviews do not transfer, because SkyRun Denver starts a new listing for the home.'),
        ('Where do you list homes?', 'Airbnb, Vrbo, Booking.com, Homes &amp; Villas by Marriott Bonvoy, and direct bookings for short stays. Furnished Finder, Zillow, and corporate, insurance, and nursing housing sites for furnished 30+ day stays.'),
        ('Can I use my home?', 'Yes. Place an owner reservation in the owner portal for the dates you want.'),
        ('How long does it take to launch?', 'It depends on your situation, the readiness of the home, licensing approval, and, if you are switching, the bookings your current manager still has to host.'),
        ('What does an evaluation cost?', 'Nothing, and there is no commitment. An evaluation is not an offer to manage your property or a guarantee of licensing eligibility.')]),
]
_all = [p for _, g in FAQ_GROUPS for p in g]
_faq_body = ''.join(faq_block(h, g, tone='white' if i % 2 == 0 else 'air', card=(i == 0)) for i, (h, g) in enumerate(FAQ_GROUPS))
_faq_page = head('Owner FAQ | Rental Management Questions | SkyRun Denver',
                 'Straight answers for Denver Metro homeowners: fees, startup costs, city rules, furnished 30+ day rentals, switching managers, and how owners are paid.',
                 '/owner-faq', crumbs('Owner FAQ', '/owner-faq') + _faq_ld(_all)) + header('owner-faq', over=True) + page_hero(
    'Owner FAQ', 'Questions owners ask before <em class="acc">hiring a manager.</em>',
    'Fees, city rules, furnished stays, switching managers, and how you are paid.',
    ('madison-dining', 'Dining room with a dark wood table, cream chairs, and a crystal pendant light', '50% 55%')) + _secnav(_faq_body) + f'''
<div class="g-body">
{_faq_body}
</div>
''' + ask('faq', 'Have a question that is not here?', 'Call <a href="tel:+17207281997">720-728-1997</a> or request a property evaluation below.') + footer()
(SITE / 'owner-faq.html').write_text(bust(photos(_faq_page)))
GUIDES = ['furnished-rental-management-denver', 'switch-rental-managers-denver', 'short-term-rental-management-denver', 'owner-faq']


# Post-pass: give every <img> its real width and height so the browser can reserve space,
# then stamp each page's sitemap date from the day its HTML last changed.
def _dims(html):
    import re
    try:
        from PIL import Image
    except ImportError:
        return html
    def sub(m):
        tag = m.group(0)
        if ' width=' in tag:
            return tag
        src = re.search(r'src="(/assets/[^"?]+)', tag)
        f = SITE / src.group(1).lstrip('/') if src else None
        if not f or not f.exists():
            return tag
        w, h = Image.open(f).size
        return tag[:-1] + f' width="{w}" height="{h}">'
    return re.sub(r'<img [^>]*>', sub, html)

for _f in ('index', 'operations', 'areas', 'privacy', 'thank-you', '404', *GUIDES):
    _path = SITE / f'{_f}.html'
    _path.write_text(_dims(_path.read_text()))

import hashlib, json, datetime
_LM = SITE / 'tools' / 'lastmod.json'
_lm = json.loads(_LM.read_text()) if _LM.exists() else {}
for _f in ('index', 'operations', 'areas', 'privacy', *GUIDES):
    _h = hashlib.sha1((SITE / f'{_f}.html').read_bytes()).hexdigest()[:12]
    if _lm.get(_f, {}).get('hash') != _h:
        _lm[_f] = {'hash': _h, 'date': datetime.date.today().isoformat()}
_LM.write_text(json.dumps(_lm, indent=1) + '\n')

# ---------------- Support files ----------------
(SITE / 'netlify.toml').write_text('''[build]
  publish = "."

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"

[[headers]]
  for = "/assets/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

# Live since Nov 19, 2026: production indexes. Previews and branch deploys never do.
# Branch deploys and deploy previews never index.
[context.deploy-preview]
  command = "printf '/*\\n  X-Robots-Tag: noindex\\n' >> _headers"
[context.branch-deploy]
  command = "printf '/*\\n  X-Robots-Tag: noindex\\n' >> _headers"
''')
(SITE / '_redirects').write_text('''/index.html   /            301!
/operations.html  /operations  301!
/areas.html   /areas       301!
/thank-you.html  /thank-you  301!
/privacy.html  /privacy  301!
/furnished-rental-management-denver.html  /furnished-rental-management-denver  301!
/switch-rental-managers-denver.html  /switch-rental-managers-denver  301!
/short-term-rental-management-denver.html  /short-term-rental-management-denver  301!
/owner-faq.html  /owner-faq  301!
https://www.skyrundenver.com/*  https://skyrundenver.com/:splat  301!
https://skyrundenver.netlify.app/*  https://skyrundenver.com/:splat  301!
http://skyrundenver.netlify.app/*  https://skyrundenver.com/:splat  301!
''')
(SITE / '8c222801ef906b1e3962ef81529f8cab.txt').write_text('8c222801ef906b1e3962ef81529f8cab')  # IndexNow key
(SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n')
(SITE / 'sitemap.xml').write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{ORIGIN}/</loc><lastmod>{_lm['index']['date']}</lastmod></url>
  <url><loc>{ORIGIN}/operations</loc><lastmod>{_lm['operations']['date']}</lastmod></url>
  <url><loc>{ORIGIN}/areas</loc><lastmod>{_lm['areas']['date']}</lastmod></url>
  <url><loc>{ORIGIN}/privacy</loc><lastmod>{_lm['privacy']['date']}</lastmod></url>
''' + ''.join(f"  <url><loc>{ORIGIN}/{g}</loc><lastmod>{_lm[g]['date']}</lastmod></url>\n" for g in GUIDES) + '''</urlset>
''')
(SITE / 'README.md').write_text('''# skyrundenver.com

v2.0 (2026-12-10) "Horizon": one clean stylesheet replaces the layered v0.1 to v1.4 files. Archivo variable type (wide display, normal body), cool ground, full bleed photo heroes with restrained parallax on every owner page, one hero load moment, owner review and homes carousels (scroll snap, buttons, keys, no autoplay), owner page template with a sticky section index, white form panel, night footer. No scroll fade-ins. Copy unchanged.

v0.3 (2026-11-12): photo led hero, italic serif accents, city marquee, horizontal homes gallery, transparent header over the hero, mobile menu.

v0.2 (2026-11-11): warmer ground, hairline rules, Homes gallery, editorial two paths, letter from Sebastien, one word section titles.

Static site for SkyRun Denver. No build step: HTML, one stylesheet, one script, self hosted fonts. Deploys on push to main via Netlify.

Pages: `/` (A Month With Us), `/operations` (The Turn), `/areas` (the map and city rules), `/furnished-rental-management-denver`, `/switch-rental-managers-denver`, `/short-term-rental-management-denver`, `/owner-faq` (owner guide pages, Dec 10), `/thank-you` (conversion page, noindex).

Lead form: Netlify Forms (`property-evaluation`) as the interim capture until the SkyRun Denver HubSpot account is live. Hidden fields carry utm_source, utm_medium, utm_campaign, utm_term, utm_content, gclid, and landing_page. Honeypot field: `company`. Set the Netlify form notification to Sebastien's inbox before launch.

Spam protection (2026-12-08): Netlify-provided reCAPTCHA 2 on the evaluation form, plus the `bot-field` honeypot and Netlify's spam filter. The browser posts only to Netlify. `netlify/functions/submission-created.js` then sends verified submissions to the HubSpot form (with the visitor's hubspotutk cookie, page, and IP) and opens the New Inquiry deal, so spam never reaches HubSpot. HubSpot's "Rental property city" property has Golden, Boulder, and Evergreen options as of 2026-12-08 (added by Sebastien), so those towns now file under their own city value.

Placeholders are in square brackets. Nothing in brackets ships.

Source pages are assembled by `tools/build_site.py` in the StayReady Websites workspace; edit there and regenerate, or edit the HTML directly and keep the partials in sync by hand.
''')
print('built', [p.name for p in SITE.iterdir()])
