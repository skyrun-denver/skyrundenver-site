# skyrundenver.com

v2.0 (2026-12-10) "Horizon": one clean stylesheet replaces the layered v0.1 to v1.4 files. Archivo variable type (wide display, normal body), cool ground, full bleed photo heroes with restrained parallax on every owner page, one hero load moment, owner review and homes carousels (scroll snap, buttons, keys, no autoplay), owner page template with a sticky section index, white form panel, night footer. No scroll fade-ins. Copy unchanged.

v0.3 (2026-11-12): photo led hero, italic serif accents, city marquee, horizontal homes gallery, transparent header over the hero, mobile menu.

v0.2 (2026-11-11): warmer ground, hairline rules, Homes gallery, editorial two paths, letter from Sebastien, one word section titles.

Static site for SkyRun Denver. No build step: HTML, one stylesheet, one script, self hosted fonts. Deploys on push to main via Netlify.

Pages: `/` (A Month With Us), `/operations` (The Turn), `/areas` (the map and city rules), `/furnished-rental-management-denver`, `/switch-rental-managers-denver`, `/short-term-rental-management-denver`, `/owner-faq` (owner guide pages, Dec 10), `/thank-you` (conversion page, noindex).

Lead form: Netlify Forms (`property-evaluation`) as the interim capture until the SkyRun Denver HubSpot account is live. Hidden fields carry utm_source, utm_medium, utm_campaign, utm_term, utm_content, gclid, and landing_page. Honeypot field: `company`. Set the Netlify form notification to Sebastien's inbox before launch.

Spam protection (2026-12-08): Netlify-provided reCAPTCHA 2 on the evaluation form, plus the `bot-field` honeypot and Netlify's spam filter. The browser posts only to Netlify. `netlify/functions/submission-created.js` then sends verified submissions to the HubSpot form (with the visitor's hubspotutk cookie, page, and IP) and opens the New Inquiry deal, so spam never reaches HubSpot. HubSpot's "Rental property city" property has Golden, Boulder, and Evergreen options as of 2026-12-08 (added by Sebastien), so those towns now file under their own city value.

Placeholders are in square brackets. Nothing in brackets ships.

Source pages are assembled by `tools/build_site.py` in the StayReady Websites workspace; edit there and regenerate, or edit the HTML directly and keep the partials in sync by hand.
