# Email Campaign Kit

A small, honest demo kit for email marketing craft: three responsive HTML email templates (welcome, product launch, re-engagement) built the way real email requires — table-based layout, inline CSS, plain-text fallbacks — plus a Python renderer that merges CSV data into the templates and validates every output before you would dare send it.

**Honesty note:** this is a demo kit with synthetic sample data (`example.com` addresses, demo prices/dates). It is not a client campaign and reports no open/click rates. What it proves is template craft, merge-field handling, and pre-send validation — the parts of email marketing that are code.

## What's inside

| File | Purpose |
|---|---|
| `templates/welcome.html` / `.txt` | Welcome email (HTML + plain-text part) |
| `templates/product-launch.html` / `.txt` | Product launch announcement |
| `templates/re-engagement.html` / `.txt` | Win-back / re-engagement email |
| `scripts/render.py` | CSV merge renderer + validator (stdlib Python 3) |
| `data/subscribers.sample.csv` | Synthetic sample subscribers + merge fields |
| `output/` | Rendered sample emails + `validation-report.txt` |

## Run it

```bash
python3 scripts/render.py --all
# or one template:
python3 scripts/render.py --template welcome --csv data/subscribers.sample.csv --out output
```

Sample run (real output, 19 Dec 2026): 9 emails rendered (3 templates × 3 synthetic subscribers), **0 validation errors**. HTML sizes 2,558–2,924 bytes — far under the ~102 KB Gmail clipping threshold. Full report in `output/validation-report.txt`.

## What the validator checks

- Unresolved `{{merge_fields}}` or missing CSV values → error
- Images without alt text → error (accessibility + image-blocked clients)
- Non-absolute links (`/relative`) → error
- HTML over 100 KB budget → error
- Missing unsubscribe link → error; missing plain-text unsubscribe → warning
- `<style>` blocks → warning (several clients strip them; this kit uses inline CSS only)

A deliberately broken CSV (blank alt text, relative CTA link) correctly fails validation with exit code 1 — try it.

## Email craft decisions (and why)

- **Table layout + inline CSS:** Outlook (Word rendering engine) and several webmail clients ignore modern layout; tables and inline styles are still the reliable baseline.
- **600px max width, fluid below that:** the long-standing safe width for desktop preview panes; `width:100%` + `max-width` keeps it usable on phones.
- **Hidden preheader:** controls the inbox preview snippet instead of letting it grab the first body words.
- **Bulletproof-ish CTA:** table-cell background + padded anchor, no images for the button (images are blocked by default in many clients).
- **Plain-text part for every template:** multipart emails deliver and render better; text part also carries unsubscribe + postal address.
- **Alt text on every image, real postal address + unsubscribe in every footer:** accessibility and CAN-SPAM/GDPR basics, enforced by the validator.

## Deliverability checklist (applied/documented, not faked)

Before any real send you still need, on your own domain: SPF record, DKIM signing, DMARC policy, a warmed sending subdomain, double opt-in or at least confirmed consent, list hygiene (remove hard bounces, sunset long-inactive addresses), and a working one-click unsubscribe. This kit handles the template + validation layer; it does not send mail and contains no SMTP credentials.

## Merge fields

`{{first_name}} {{email}} {{brand_name}} {{subject}} {{preheader}} {{cta_url}} {{hero_image_url}} {{hero_image_alt}} {{unsubscribe_url}} {{preferences_url}} {{postal_address}}` plus launch/offer fields (`{{product_name}} {{product_blurb}} {{product_price}} {{launch_date}} {{offer_text}} {{offer_expiry}}`). Values are HTML-escaped on render.

## Scope limits

No sending engine, no tracking pixels, no A/B testing, no ESP integration. It is the template + QA layer a marketer hands to an ESP (Mailchimp/Brevo/SES) — built to be defensible line-by-line in an interview.

MIT licensed. Built by Suryansh Thakur (Delhi, India) as a public proof artefact for email-marketing skills.
