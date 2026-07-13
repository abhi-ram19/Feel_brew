"""
utils.py — coupons, recommendation engine, invoice PDF generation, QR code generation.
"""

import io
import datetime
import qrcode
from fpdf import FPDF

GST_RATE = 0.05  # 5% GST

# ---------- Coupons ----------
# type: "percent" or "flat"
COUPONS = {
    "WELCOME10": {"type": "percent", "value": 10, "desc": "10% off — welcome offer"},
    "SAVE20":    {"type": "percent", "value": 20, "desc": "20% off on your order"},
    "Feel50":    {"type": "flat",    "value": 50, "desc": "Flat ₹50 off"},
    "COFFEE30":  {"type": "percent", "value": 30, "desc": "30% off — coffee lovers special"},
    # Add your own the same way — "type" is "percent" or "flat", "value" is the
    # discount amount, "desc" is what shows on the coupon card and success message.
    "FIRST100":  {"type": "flat",    "value": 100, "desc": "Flat ₹100 off your first order"},
    "STUDENT15": {"type": "percent", "value": 15, "desc": "15% student discount"},
}


def validate_coupon(code, subtotal):
    """Returns (is_valid, discount_amount, message)."""
    if not code:
        return False, 0.0, ""
    code = code.strip().upper()
    if code not in COUPONS:
        return False, 0.0, "❌ Invalid coupon code."
    coupon = COUPONS[code]
    if coupon["type"] == "percent":
        discount = round(subtotal * coupon["value"] / 100, 2)
    else:
        discount = min(coupon["value"], subtotal)
    return True, discount, f"✅ Coupon applied: {coupon['desc']}"


# ---------- Recommendation engine ----------
RECOMMENDATIONS = {
    "Espresso": "Almond Biscotti",
    "Cappuccino": "Butter Croissant",
    "Latte": "Chocolate Brownie",
    "Mocha": "Chocolate Brownie",
    "Cold Brew": "Cheesecake",
}


def get_recommendation(coffee):
    return RECOMMENDATIONS.get(coffee)


# ---------- GST ----------

def calc_gst(amount, rate=GST_RATE):
    return round(amount * rate, 2)


# ---------- Invoice PDF ----------

def generate_invoice_pdf(invoice_no, customer_name, phone, items, subtotal,
                          discount, gst, total, coupon_code=None):
    """
    items: list of dicts with keys:
        name      — item name (required)
        details   — optional short description string (size/milk/etc, or "")
        quantity  — int, default 1
        price     — unit price (required)
    Returns PDF bytes.
    """
    pdf = FPDF(format="A5")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(140, 98, 57)
    pdf.cell(0, 12, "FEEL BREW", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "Crafted Coffee Story", ln=True, align="C")
    pdf.ln(4)

    pdf.set_draw_color(200, 190, 175)
    pdf.line(10, pdf.get_y(), pdf.w - 10, pdf.get_y())
    pdf.ln(6)

    # Invoice meta
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(60, 45, 30)
    pdf.cell(0, 6, f"Invoice No: {invoice_no}", ln=True)
    pdf.cell(0, 6, f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    pdf.cell(0, 6, f"Customer: {customer_name}", ln=True)
    pdf.cell(0, 6, f"Phone: {phone}", ln=True)
    pdf.ln(4)

    # Items table header
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(247, 241, 234)
    pdf.cell(75, 8, "Item", border=1, fill=True)
    pdf.cell(30, 8, "Qty", border=1, fill=True, align="C")
    pdf.cell(35, 8, "Unit Price", border=1, fill=True, align="R")
    pdf.cell(0, 8, "Line Total", border=1, fill=True, ln=True, align="R")

    pdf.set_font("Helvetica", "", 9)
    for item in items:
        qty = item.get("quantity", 1)
        unit_price = item["price"]
        line_total = qty * unit_price
        pdf.cell(75, 8, str(item["name"]), border=1)
        pdf.cell(30, 8, str(qty), border=1, align="C")
        pdf.cell(35, 8, f"Rs. {unit_price:.2f}", border=1, align="R")
        pdf.cell(0, 8, f"Rs. {line_total:.2f}", border=1, ln=True, align="R")
        if item.get("details"):
            pdf.set_font("Helvetica", "I", 8)
            pdf.cell(75, 6, f"  {item['details']}", border=1)
            pdf.cell(30, 6, "", border=1)
            pdf.cell(35, 6, "", border=1)
            pdf.cell(0, 6, "", border=1, ln=True)
            pdf.set_font("Helvetica", "", 9)

    pdf.ln(4)

    # Totals
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(130, 7, "Subtotal", align="R")
    pdf.cell(0, 7, f"Rs. {subtotal:.2f}", ln=True, align="R")

    if discount:
        pdf.cell(130, 7, f"Discount ({coupon_code})" if coupon_code else "Discount", align="R")
        pdf.cell(0, 7, f"- Rs. {discount:.2f}", ln=True, align="R")

    pdf.cell(130, 7, f"GST ({int(GST_RATE * 100)}%)", align="R")
    pdf.cell(0, 7, f"Rs. {gst:.2f}", ln=True, align="R")

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(140, 98, 57)
    pdf.cell(130, 10, "Grand Total", align="R")
    pdf.cell(0, 10, f"Rs. {total:.2f}", ln=True, align="R")

    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 6, "Thank you for choosing Feel Brew! Sourced with love.", ln=True, align="C")

    return bytes(pdf.output(dest="S"))


# ---------- QR Code ----------

def generate_qr_code(data="upi://pay?pa=feelbrew@upi&pn=FeelBrewCoffee&cu=INR"):
    """Returns PNG bytes of a QR code for the given payload (static is fine)."""
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#8c6239", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()