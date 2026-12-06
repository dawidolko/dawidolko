# Support button

A floating button that offers two ways to support the author: GitHub Sponsors or Buy Coffee. It has no dependencies. This folder holds the master copy, and every site keeps its own copy in `public/support/` (or the site's static folder).

```html
<script src="/support/support-button.js" defer></script>
```

The script loads `support-button.css` from the same folder.

- **Position:** it sits 12px above the accessibility panel button, on the same side. If the site places that panel on the right, add `data-position="right"`. On a site without the panel, add `data-lift="0"` to put the button in the corner.
- **Language:** it follows `<html lang>` (PL or EN) and updates when a single-page app changes the language.
- **Behaviour:** the card opens only on a click and closes on Esc, on Close and on a click elsewhere. It never opens by itself.
- **Links:** `data-github` and `data-buycoffee` override them. Only `https:` links are accepted.

When you change it here, copy it to each site that tracks `support-button.js`.
