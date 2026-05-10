# NEPA·PRO Talent — talent.nepa-pro.com

Native-feeling iOS PWA for a **veteran-owned NYC personal management firm**. Single-page HTML, mobile-first, desktop mega menu, full SEO + AI-crawler allowances, Open Graph share card, branded QR code, and offline support via service worker.

**No external links anywhere.** Every link is on-site, a `tel:`, a `mailto:`, an `sms:`, or a native OS handler. All correspondence routes to `service@nepa-pro.com`.

## File structure

```
/
├── index.html              # Single-page app (CSS + JS embedded)
├── manifest.json           # PWA manifest with shortcuts + share target
├── sw.js                   # Service worker (cache-first assets, network-first HTML)
├── robots.txt              # All crawlers + AI bots explicitly allowed
├── sitemap.xml             # Sitemap with image annotations
├── browserconfig.xml       # Microsoft tile config
├── .htaccess               # Apache: HTTPS, security headers, caching
├── _headers                # Netlify/Cloudflare Pages equivalent
└── assets/
    ├── favicon.ico
    ├── apple-touch-icon.png (+ precomposed)
    ├── icon-{16…1024}.png  # Full icon set, maskable-safe
    ├── og-image.jpg / .png # 1200×630 share card — "Personal Management · NYC · Veteran Owned"
    ├── qr-code.png         # 1200×1200 branded QR (rounded modules, gold ring)
    └── qr-code-framed.png  # Presentation version with caption "PERSONAL MANAGEMENT"
```

## Positioning

NEPA·PRO Talent is structured as a **personal management firm**, not an agency. Copy throughout reflects this:

- Hero: "Personal management for working artists"
- Pillars: Strategy / Stewardship / Coaching / Development
- Services: For Artists / Industry Liaisons (replaces the old "For Casting Directors")
- Process (5 steps): Inquire → Review → Meet → Strategize → Build
- Roster cards intentionally show placeholder slots (no fabricated artist names)
- The "Now Casting" / open-calls section has been **removed entirely**

## Single email policy

Every CTA, every contact card, every footer link, every JSON-LD `email` field, every form `mailto` action, every FAQ answer points to **`service@nepa-pro.com`**. There are no other email addresses on the site.

## Closed-loop link policy

- **Zero external links.** No Twitter/X, Facebook, LinkedIn, WhatsApp, Instagram, YouTube, Vimeo, or any other off-site URL is referenced anywhere in the HTML.
- The share dialog offers Native Share (OS-level), SMS, Email, Install, and Copy URL only.
- All in-page links are anchor scrolls (`#roster`, `#services`, `#process`, `#submit`, `#contact`, `#about`).
- Phone (`tel:`), email (`mailto:`), and SMS (`sms:`) links open native OS handlers — they don't navigate the browser away from the site.

## Deploy

1. Upload entire folder to the **root** of `talent.nepa-pro.com`.
2. Confirm HTTPS is enforced (`.htaccess` rule does this on Apache; on Cloudflare/Netlify enable HTTPS in dashboard).
3. Verify these URLs return 200:
   - `https://talent.nepa-pro.com/`
   - `https://talent.nepa-pro.com/manifest.json`
   - `https://talent.nepa-pro.com/sw.js`
   - `https://talent.nepa-pro.com/sitemap.xml`
   - `https://talent.nepa-pro.com/robots.txt`

## iOS install flow

iOS users see an "Install" prompt that explains **Share → Add to Home Screen**. Once installed it launches in standalone mode with a black-translucent status bar, no Safari chrome.

## Post-deploy SEO checklist

- Submit `https://talent.nepa-pro.com/sitemap.xml` to Google Search Console + Bing Webmaster Tools.
- Validate Schema with `validator.schema.org`.
- Test Open Graph card with the Facebook Debugger and Twitter Card Validator.
- Run Lighthouse → expect 100 on Best Practices and SEO; PWA installable.

## QR code

`/assets/qr-code.png` encodes `https://talent.nepa-pro.com` at error-correction level **H** (30% recoverable), so the centered logo overlay does not break scanning. Print or share directly via the in-app Share dialog.

## Replace before launch

- The 5 visible roster slots are intentionally **placeholders** (no fabricated names). Replace with real represented artists — name, headshot, credit line.
- Stats numbers — confirm before going live.
- Geo coordinates and address default to a generic NYC location; update to your studio address if desired.
