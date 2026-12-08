// Netlify event function: runs once for every verified (non spam) submission of the site form.
// 1. Sends the submission to the HubSpot form (skyrundenver.com Property Evaluation) from the server. Only submissions
//    that passed Netlify's reCAPTCHA, honeypot, and spam filter reach HubSpot; the browser no longer posts to HubSpot.
// 2. Creates one HubSpot deal in the "New Inquiry" stage for each inquiry and links it to the contact.
//
// Dormant until Sebastien adds a HubSpot private app token to Netlify as HUBSPOT_TOKEN
// (Project configuration > Environment variables, scope Functions). Required private app scopes:
//   crm.objects.contacts.read, crm.objects.contacts.write, crm.objects.deals.read, crm.objects.deals.write,
//   crm.objects.owners.read
// Optional: HUBSPOT_OWNER_EMAIL (defaults to sebastien@skyrun.com). The deal and the contact are assigned to that HubSpot user.
// Optional: HUBSPOT_DEAL_STAGE (a stage id) to skip the lookup of the "New Inquiry" stage.

const API = 'https://api.hubapi.com';
const HS_PORTAL = process.env.HUBSPOT_PORTAL_ID || '247984825';
const HS_FORM = process.env.HUBSPOT_FORM_GUID || 'eaa2f3be-9d2d-499a-ac90-660144fdbfbb';
// Options that exist today on the HubSpot contact property "Rental property city" (skyrun_property_city).
// The site also offers golden, boulder, and evergreen. Until those three are added in HubSpot, they file as
// other_needs_territory_approval, and the town is written into the message and the deal name so nothing is lost.
// After they are added in HubSpot, add them here or set HUBSPOT_CITY_OPTIONS in Netlify (comma separated).
const HS_CITY_OPTIONS = (process.env.HUBSPOT_CITY_OPTIONS ||
  'denver,arvada,wheat_ridge,lakewood,englewood,centennial,other_needs_territory_approval').split(',').map((x) => x.trim());
const HS_FIELDS = ['firstname', 'lastname', 'email', 'phone', 'skyrun_property_city', 'skyrun_property_type', 'skyrun_rental_strategy',
  'skyrun_start_window', 'skyrun_discovery_channel', 'message', 'skyrun_inquiry_landing_page'];
const DEDUPE_DAYS = 14; // one deal per owner inquiry; repeat submissions inside this window do not open another deal

exports.handler = async (event) => {
  let payload;
  try { payload = JSON.parse(event.body).payload; } catch (e) { return ok('unreadable payload'); }
  if (!payload || payload.form_name !== 'property-evaluation') return ok('not the evaluation form');
  const d = hubspotValues(payload.data || {});
  const email = (d.email || '').trim().toLowerCase();
  if (!email) return ok('no email');

  // HubSpot form submission (no token needed). It records the submission, creates or updates the contact,
  // and carries the visitor's tracking cookie, page, and IP so HubSpot attribution keeps working.
  // HubSpot blocks submissions whose page is not on a registered domain ("Unregistered Site Domain"), so deploy
  // previews land in the form's Spam tab; the function then creates the contact and deal itself.
  await submitHubSpotForm(d, payload);

  const token = process.env.HUBSPOT_TOKEN;
  if (!token) return ok('HUBSPOT_TOKEN not set; deal creation is off');

  const hs = async (path, opts = {}) => {
    const r = await fetch(API + path, {
      ...opts,
      headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json', ...(opts.headers || {}) },
    });
    const text = await r.text();
    let body = null; try { body = text ? JSON.parse(text) : null; } catch (e) { body = text; }
    if (!r.ok) { const err = new Error(path + ' ' + r.status + ' ' + text.slice(0, 300)); err.status = r.status; throw err; }
    return body;
  };

  try {
    // 1. The HubSpot form submission usually creates the contact first. Wait briefly for it, then create it if missing.
    let contactId = null;
    for (let i = 0; i < 4 && !contactId; i++) {   // Netlify stops the function at 10 seconds
      const found = await hs('/crm/v3/objects/contacts/search', {
        method: 'POST',
        body: JSON.stringify({ filterGroups: [{ filters: [{ propertyName: 'email', operator: 'EQ', value: email }] }], properties: ['email'], limit: 1 }),
      });
      contactId = found && found.results && found.results[0] && found.results[0].id;
      if (!contactId) await sleep(1500);
    }
    if (!contactId) {
      const props = pick(d, ['firstname', 'lastname', 'phone', 'message', 'skyrun_property_city', 'skyrun_property_type',
        'skyrun_rental_strategy', 'skyrun_start_window', 'skyrun_discovery_channel', 'skyrun_inquiry_landing_page']);
      props.email = email;
      const c = await hs('/crm/v3/objects/contacts', { method: 'POST', body: JSON.stringify({ properties: props }) });
      contactId = c.id;
    }

    // 2. One deal per inquiry: skip if this contact already has a deal created in the last DEDUPE_DAYS.
    const assoc = await hs(`/crm/v4/objects/contacts/${contactId}/associations/deals?limit=50`);
    const dealIds = (assoc && assoc.results || []).map((a) => a.toObjectId);
    if (dealIds.length) {
      const batch = await hs('/crm/v3/objects/deals/batch/read', {
        method: 'POST', body: JSON.stringify({ properties: ['createdate'], inputs: dealIds.map((id) => ({ id: String(id) })) }),
      });
      const cutoff = Date.now() - DEDUPE_DAYS * 864e5;
      if ((batch.results || []).some((x) => Date.parse(x.properties.createdate) > cutoff)) return ok('recent deal exists for ' + contactId);
    }

    // 3. Find the "New Inquiry" stage.
    let pipeline = null, stage = process.env.HUBSPOT_DEAL_STAGE || null;
    const pipes = await hs('/crm/v3/pipelines/deals');
    for (const p of pipes.results || []) {
      for (const s of p.stages || []) {
        if ((stage && s.id === stage) || (!stage && /new inquiry/i.test(s.label))) { pipeline = p.id; stage = s.id; }
      }
      if (pipeline) break;
    }
    if (!pipeline) throw new Error('No deal stage named New Inquiry found');

    // 4. Create the deal, linked to the contact. Property fields are best effort: if HubSpot rejects one, retry without them.
    const city = labelCity(d.city_selected);
    const name = [d.firstname, d.lastname].filter(Boolean).join(' ').trim() || email;
    const base = { dealname: `${name}, ${city || 'Denver Metro'} property`, pipeline, dealstage: stage };

    // Owner: best effort. If the lookup fails or the scope is missing, the deal is still created, unassigned.
    let ownerId = null;
    try {
      const ownerEmail = (process.env.HUBSPOT_OWNER_EMAIL || 'sebastien@skyrun.com').toLowerCase();
      const owners = await hs('/crm/v3/owners?limit=100&email=' + encodeURIComponent(ownerEmail));
      const o = (owners.results || []).find((x) => (x.email || '').toLowerCase() === ownerEmail);
      ownerId = o ? String(o.id) : null;
    } catch (e) { console.log('owner lookup skipped: ' + e.message); }
    if (ownerId) {
      base.hubspot_owner_id = ownerId;
      try {
        await hs('/crm/v3/objects/contacts/' + contactId, { method: 'PATCH', body: JSON.stringify({ properties: { hubspot_owner_id: ownerId } }) });
      } catch (e) { console.log('contact owner not set: ' + e.message); }
    }
    const extra = pick(d, ['skyrun_property_city', 'skyrun_property_type', 'skyrun_rental_strategy']);
    const assocs = [{ to: { id: contactId }, types: [{ associationCategory: 'HUBSPOT_DEFINED', associationTypeId: 3 }] }];
    let deal;
    try {
      deal = await hs('/crm/v3/objects/deals', { method: 'POST', body: JSON.stringify({ properties: { ...base, ...extra }, associations: assocs }) });
    } catch (e) {
      if (e.status !== 400) throw e;
      deal = await hs('/crm/v3/objects/deals', { method: 'POST', body: JSON.stringify({ properties: base, associations: assocs }) });
    }
    return ok('deal ' + deal.id + ' for contact ' + contactId + (ownerId ? ', owner ' + ownerId : ', no owner'));
  } catch (e) {
    console.error('HubSpot deal creation failed:', e.message); // visible in Netlify function logs; the submission itself is safe in Netlify Forms
    return ok('error logged');
  }
};

function ok(msg) { console.log(msg); return { statusCode: 200, body: msg }; }
function sleep(ms) { return new Promise((r) => setTimeout(r, ms)); }
function pick(src, keys) { const o = {}; keys.forEach((k) => { if (src[k]) o[k] = String(src[k]); }); return o; }
function labelCity(v) {
  const m = { denver: 'Denver', arvada: 'Arvada', wheat_ridge: 'Wheat Ridge', lakewood: 'Lakewood', englewood: 'Englewood',
    centennial: 'Centennial', golden: 'Golden', boulder: 'Boulder', evergreen: 'Evergreen', other_needs_territory_approval: 'Denver Metro' };
  return m[v] || '';
}

// Map the site's values onto what HubSpot accepts, keeping the town the owner picked.
function hubspotValues(raw) {
  const d = { ...raw, city_selected: raw.skyrun_property_city || '' };
  if (d.skyrun_property_city && !HS_CITY_OPTIONS.includes(d.skyrun_property_city)) {
    const town = labelCity(d.skyrun_property_city) || d.skyrun_property_city;
    d.skyrun_property_city = 'other_needs_territory_approval';
    d.message = ('Property city: ' + town + (d.message ? '\n\n' + d.message : '')).trim();
  }
  return d;
}

async function submitHubSpotForm(d, payload) {
  const fields = HS_FIELDS.filter((n) => d[n]).map((n) => ({ objectTypeId: '0-1', name: n, value: String(d[n]) }));
  const context = {};
  if (d.hutk) context.hutk = String(d.hutk);
  const pageUri = d.page_uri || d.skyrun_inquiry_landing_page;
  if (pageUri) context.pageUri = String(pageUri);
  if (d.page_name) context.pageName = String(d.page_name);
  const ip = String(d.ip || payload.ip || '');
  if (/^[0-9a-f.:]+$/i.test(ip)) context.ipAddress = ip;
  const url = `https://api.hsforms.com/submissions/v3/integration/submit/${HS_PORTAL}/${HS_FORM}`;
  const post = (ctx) => fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fields, context: ctx }) });
  try {
    let r = await post(context);
    if (!r.ok && context.hutk) {   // a stale or malformed cookie should not cost the lead
      console.log('HubSpot form ' + r.status + ' with hutk; retrying without it: ' + (await r.text()).slice(0, 300));
      const { hutk, ...rest } = context;
      r = await post(rest);
    }
    if (!r.ok) console.error('HubSpot form submission failed: ' + r.status + ' ' + (await r.text()).slice(0, 300));
    else console.log('HubSpot form submission accepted');
  } catch (e) { console.error('HubSpot form submission error: ' + e.message); }
}
