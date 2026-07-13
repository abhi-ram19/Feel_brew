# Feel_brew
A Smart Café Ordering &amp; Management System built with Python, Streamlit, SQLite, Plotly, and custom CSS.

# Feel Brew — Smart Café Ordering & Management System

A full Streamlit café app: ordering, coupons, GST billing with PDF invoices,
QR payment, order history, a Plotly analytics dashboard, loyalty points,
inventory tracking, feedback, and a password-protected admin panel.

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app creates `feel_brew.db` (SQLite) automatically on first run, seeded
with starting inventory.

## Files

- `app.py` — main Streamlit UI, all pages (Home, Menu, Order Now, Rewards,
  Order History, Analytics Dashboard, Feedback, About, Admin Panel)
- `database.py` — SQLite schema + all data access functions
- `utils.py` — coupon validation, recommendation engine, PDF invoice
  generation, QR code generation
- `requirements.txt` — dependencies

## Notes / things to customize before real use

- **Admin password**: hardcoded as `admin123` at the top of `app.py`
  (`ADMIN_PASSWORD`). Change it, or better, load it from an environment
  variable or `st.secrets`.
- **Coupons**: defined in `utils.py` → `COUPONS` dict. Add/remove/edit
  codes there.
- **Loyalty rate**: currently 1 point per ₹10 spent (`Order Now` page,
  `points_earned = round(total / 10)`).
- **QR code**: static UPI-style QR generated locally with the `qrcode`
  library (no real payment gateway wired up) — swap `generate_qr_code()`
  in `utils.py` for a real payment provider's link when you're ready to
  accept live payments.
- **Inventory consumption**: rough per-drink deduction estimates live in
  `database.py` → `CONSUMPTION`. Tune these to match your actual usage.
- **Currency mix**: the menu/cart uses `$` (matching your original code)
  while GST/invoice/loyalty use `₹` — pick one and do a find-replace if
  you want it consistent.

## Known test-harness quirk

If you ever run `streamlit.testing.v1.AppTest` against this app for CI,
you may occasionally see an intermittent segfault unrelated to any
specific page or code path (it reproduces on identical runs sometimes and
not others) — this is a flakiness in Streamlit's test harness itself, not
an app bug. The app was verified to run cleanly as a real server with no
runtime errors on every page.
