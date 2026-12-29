# eyezolate site check automation

Scripted checks for https://shop.eyezolate.com, running in GitHub Actions
three times a day (09:51, 14:40, 19:53 Pacific/Auckland daylight time).

What it checks:

- Homepage loads (HTTP 200).
- A known product page (taylor, /product/2902) loads, shows the HK$258
  basic price. Sold-out text is recorded but not failed on, because it can
  belong to one out-of-stock colour; the browser flow tests judge that.
- Whether Zoey's entry point text is present in the page.

On failure it uploads a `site-check-report.json` artifact and opens one
GitHub issue (no duplicates while one is already open).

What it does not do: walk the full purchase flow, enter a prescription,
touch the cart, or judge Zoey's answers. That human-style layer stays with
the scheduled flow tests and their reports. No orders, payments, logins or
personal data are involved.

Run manually: Actions tab → "eyezolate site check" → Run workflow.
Locally: `python automation/site_check.py`
