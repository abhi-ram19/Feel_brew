import os
import streamlit as st
import pandas as pd
import plotly.express as px

import database as db
import utils

# ----------------------------------------------------------------------------
# Page config & DB init
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Feel Brew | Crafted Coffee Story", layout="wide")
db.init_db()
IMAGES_DIR = "images"
ASSETS_DIR = "assets"
# Change this before you share the signup link with your staff — anyone who
# knows this code can create an admin account from the public Sign Up form.
ADMIN_INVITE_CODE = "FEELBREW-STAFF-2026"

# ----------------------------------------------------------------------------
# Brand CSS
# ----------------------------------------------------------------------------
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

        .stApp { background-color: #faf8f5; font-family: 'Poppins', sans-serif; }
        h1, h2, h3 { font-family: 'Playfair Display', serif; }
        h1, h2, h3, .brand-text { color: #8c6239 !important; }

        div.stButton > button:first-child {
            background-color: #8c6239 !important;
            color: white !important;
            border-radius: 30px !important;
            border: none !important;
            padding: 10px 24px !important;
            font-weight: 600 !important;
            transition: 0.2s ease-in-out;
        }
        div.stButton > button:first-child:hover {
            background-color: #6d4a2a !important;
            transform: translateY(-1px);
        }
        div[data-testid="stDownloadButton"] > button {
            background-color: #6d4a2a !important;
            color: white !important;
            border-radius: 30px !important;
            border: none !important;
            font-weight: 600 !important;
        }

        .menu-card {
            background: white;
            border-radius: 18px;
            border: 1px solid #eadfce;
            padding: 15px;
            text-align: center;
            margin-bottom: 20px;
            box-shadow: 0 5px 12px rgba(140,98,57,.08);
            transition: .3s;
        }
        .menu-card:hover { transform: translateY(-6px); box-shadow: 0 12px 22px rgba(140,98,57,.18); }
        .menu-card img { border-radius: 12px; }

        .card-box {
            background-color: white;
            border: 1px solid #e6dfd5;
            border-radius: 14px;
            padding: 16px;
            text-align: center;
            box-shadow: 0 4px 10px rgba(140, 98, 57, 0.06);
            margin-bottom: 15px;
            transition: 0.2s ease-in-out;
        }
        .card-box:hover { box-shadow: 0 6px 16px rgba(140, 98, 57, 0.15); transform: translateY(-2px); }

        .receipt-container {
            background-color: white !important;
            border: 1px solid #e6dfd5 !important;
            border-radius: 16px !important;
            padding: 25px !important;
        }

        section[data-testid="stSidebar"] { background-color: #f7f1ea; }
        section[data-testid="stSidebar"] img { display: block; margin: 0 auto; }
        [data-testid="stMetricValue"] { color: #8c6239; }

        /* Split-card login/signup layout */
        .st-key-auth_card {
            max-width: 900px;
            margin: 30px auto;
            border-radius: 22px;
            overflow: hidden;
            box-shadow: 0 20px 50px rgba(140,98,57,.18);
            border: 1px solid #eadfce;
        }
        .st-key-auth_left {
            background: linear-gradient(160deg, #a9764d, #4a2f1c);
            min-height: 520px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 40px 30px !important;
        }
        .st-key-auth_left img { border-radius: 50%; box-shadow: 0 10px 26px rgba(0,0,0,.35); }
        .st-key-auth_left h2 { color: white !important; margin: 18px 0 10px 0; font-size: 26px; }
        .st-key-auth_left p { color: #f3e9db; font-style: italic; font-size: 14px; max-width: 260px; margin: 0 auto; }
        .st-key-auth_right {
            background: white;
            min-height: 520px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 40px 36px !important;
        }

        /* Home page hero — landing-page style */
        .st-key-home_hero {
            position: relative;
            overflow: hidden;
            padding: 50px 40px !important;
            border-radius: 24px;
            background: linear-gradient(135deg, #fbf6ef, #f2e4d2);
            margin: 10px 0 30px 0;
        }
        .st-key-home_hero::before {
            content: "FEEL BREW COFFEE";
            position: absolute;
            top: 50%; left: 50%;
            transform: translate(-50%, -50%) rotate(-8deg);
            font-family: 'Playfair Display', serif;
            font-size: 90px;
            font-weight: 700;
            color: rgba(140,98,57,0.06);
            white-space: nowrap;
            pointer-events: none;
            z-index: 0;
        }
        .st-key-home_hero [data-testid="stVerticalBlock"] { position: relative; z-index: 1; }
        .hero-eyebrow {
            color: #8c6239; font-weight: 700; letter-spacing: 2px; font-size: 12px;
            text-transform: uppercase; margin: 0 0 12px 0;
        }
        .hero-title {
            font-size: 42px; line-height: 1.15; margin: 0 0 16px 0; color: #4a2f1c !important;
        }
        .hero-desc {
            color: #6d5540; font-size: 15px; max-width: 440px; margin-bottom: 22px; line-height: 1.6;
        }
        .hero-stats { display: flex; gap: 34px; margin-top: 26px; }
        .hero-stat-num { font-size: 24px; font-weight: 700; color: #8c6239; }
        .hero-stat-label { font-size: 12px; color: #8a7a68; }
        .hero-art { display: flex; align-items: center; justify-content: center; }
        .hero-art svg { width: 100%; max-width: 280px; }
        .st-key-hero_art img {
            width: 100%; max-width: 320px; border-radius: 20px;
            box-shadow: 0 16px 40px rgba(140,98,57,.25);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Menu catalog
# ----------------------------------------------------------------------------
MENU_CATALOG = {
    "Espresso":         {"price": 180, "category": "Hot",     "rating": 5},
    "Cappuccino":       {"price": 220, "category": "Hot",     "rating": 5},
    "Latte":            {"price": 250, "category": "Hot",     "rating": 5},
    "Americano":        {"price": 200, "category": "Hot",     "rating": 4},
    "Mocha":            {"price": 260, "category": "Hot",     "rating": 5},
    "Flat White":       {"price": 240, "category": "Hot",     "rating": 4},
    "Cold Brew":        {"price": 240, "category": "Cold",    "rating": 5},
    "Iced Latte":       {"price": 260, "category": "Cold",    "rating": 4},
    "Caramel Frappe":   {"price": 320, "category": "Cold",    "rating": 5},
    "Vanilla Frappe":   {"price": 340, "category": "Cold",    "rating": 4},
    "Brownie":          {"price": 160, "category": "Dessert", "rating": 5},
    "Cheesecake":       {"price": 220, "category": "Dessert", "rating": 5},
    "Chocolate Muffin": {"price": 140, "category": "Dessert", "rating": 4},
    "Cookies":          {"price": 120, "category": "Dessert", "rating": 4},
    "Garlic Bread":     {"price": 180, "category": "Snack",   "rating": 4},
    "Veg Sandwich":     {"price": 210, "category": "Snack",   "rating": 4},
    "Croissant":        {"price": 170, "category": "Snack",   "rating": 5},
    "French Fries":     {"price": 190, "category": "Snack",   "rating": 4},
}
COFFEE_CATEGORIES = {"Hot", "Cold"}

MILK_PRICES = {"None": 0, "Whole Milk": 20, "Skim Milk": 20, "Soy Milk": 30, "Almond Milk": 30}
TOPPING_PRICES = {"None": 0, "Whipped Cream": 20, "Caramel Drizzle": 30, "Chocolate Syrup": 30}
SIZE_PRICES = {"Small": 0, "Medium": 20, "Large": 40}

# ----------------------------------------------------------------------------
# Session state defaults
# ----------------------------------------------------------------------------
for key, default in {
    "cart": [],
    "cart_customer_name": "",
    "cart_customer_phone": "",
    "last_order_id": None,
    "last_invoice_bytes": None,
    "last_qr_bytes": None,
    "nav_page": "Home",
    "auth_user": None,   # dict: {"role": "customer"/"admin", "name":..., "phone" or "username":...}
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def add_to_cart(name, unit_price, category, details="", qty=1):
    for line in st.session_state.cart:
        if line["name"] == name and line["details"] == details:
            line["quantity"] += qty
            return
    st.session_state.cart.append({
        "name": name, "price": unit_price, "category": category,
        "details": details, "quantity": qty,
    })


def cart_item_count():
    return sum(line["quantity"] for line in st.session_state.cart)


def cart_subtotal():
    return sum(line["price"] * line["quantity"] for line in st.session_state.cart)


def show_item_image(name):
    for ext in ("jpg", "jpeg", "png", "webp"):
        path = os.path.join(IMAGES_DIR, f"{name}.{ext}")
        if os.path.exists(path):
            st.image(path, width='stretch')
            return
    st.markdown(
        '<div style="height:140px; display:flex; align-items:center; '
        'justify-content:center; background:#f2e8da; border-radius:12px; font-size:40px;">☕</div>',
        unsafe_allow_html=True,
    )
def get_logo_path():
    """Looks for assets/logo.<ext>. Returns the path if found, else None."""
    for ext in ("png", "jpg", "jpeg", "webp"):
        path = os.path.join(ASSETS_DIR, f"logo.{ext}")
        if os.path.exists(path):
            return path
    return None


def get_hero_image_path():
    """Looks for assets/hero-cup.<ext>. Returns the path if found, else None
    (caller should fall back to the hand-drawn SVG illustration)."""
    for ext in ("png", "jpg", "jpeg", "webp"):
        path = os.path.join(ASSETS_DIR, f"hero-cup.{ext}")
        if os.path.exists(path):
            return path
    return None



LOGO_PATH = get_logo_path()
HERO_IMAGE_PATH = get_hero_image_path()


def show_brand_header(size=180):
    """Shows the logo image (centered) if assets/logo.* exists, else falls
    back to the emoji text header. Used on the login screen, Home page, etc."""
    if LOGO_PATH:
        c1, c2, c3 = st.columns([1, 1, 1])
        with c2:
            st.image(LOGO_PATH, width=size)
    else:
        st.markdown(
            f"<h1 style='text-align:center; font-size:{max(size // 4, 28)}px; margin-bottom:0;'>☕ FEEL BREW</h1>",
            unsafe_allow_html=True,
        )


def goto(page_name):
    st.session_state["_nav_target"] = page_name
    st.rerun()


def logout():
    st.session_state.auth_user = None
    st.session_state.cart = []
    st.session_state._nav_target = "Home"
    st.rerun()


# Apply any pending navigation BEFORE the sidebar radio widget is instantiated.
if st.session_state.get("_nav_target"):
    st.session_state["nav_page"] = st.session_state["_nav_target"]
    st.session_state["_nav_target"] = None


# ============================================================================
# LOGIN / SIGN UP GATE — nothing else renders until this passes
# ============================================================================
if st.session_state.auth_user is None:
    with st.container(key="auth_card"):
        left_col, right_col = st.columns([1, 1], gap="large")

        with left_col:
            with st.container(key="auth_left"):
                if LOGO_PATH:
                    st.image(LOGO_PATH, width=150)
                st.markdown(
                    "<h2>FEEL BREW</h2>"
                    "<p>Every cup tells a story - freshly roasted beans, "
                    "sourced sustainably, brewed with love.</p>",
                    unsafe_allow_html=True,
                )

        with right_col:
            with st.container(key="auth_right"):
                role_choice = st.radio(
                    "I am a...", ["Customer", "Admin / Staff"],
                    horizontal=True, label_visibility="collapsed",
                )

                login_tab, signup_tab = st.tabs(["🔑 Log In", "📝 Sign Up"])

                if role_choice == "Customer":
                    with login_tab:
                        with st.form("customer_login_form"):
                            phone = st.text_input("Phone number")
                            password = st.text_input("Password", type="password")
                            submitted = st.form_submit_button("Log In", width='stretch')
                        if submitted:
                            user = db.login_customer(phone.strip(), password)
                            if user:
                                st.session_state.auth_user = {
                                    "role": "customer", "id": user["id"],
                                    "name": user["name"], "phone": user["phone"],
                                }
                                st.session_state.cart_customer_name = user["name"]
                                st.session_state.cart_customer_phone = user["phone"]
                                st.rerun()
                            else:
                                st.error("Incorrect phone number or password.")

                    with signup_tab:
                        with st.form("customer_signup_form"):
                            name = st.text_input("Your name")
                            phone = st.text_input("Phone number")
                            password = st.text_input("Choose a password", type="password")
                            confirm = st.text_input("Confirm password", type="password")
                            submitted = st.form_submit_button("Create Account", width='stretch')
                        if submitted:
                            if not name or not phone or not password:
                                st.error("Please fill in every field.")
                            elif password != confirm:
                                st.error("Passwords don't match.")
                            elif len(password) < 6:
                                st.error("Password should be at least 6 characters.")
                            else:
                                ok, msg = db.signup_customer(name.strip(), phone.strip(), password)
                                (st.success if ok else st.error)(msg)

                else:  # Admin / Staff
                    with login_tab:
                        with st.form("admin_login_form"):
                            username = st.text_input("Admin username")
                            password = st.text_input("Password", type="password")
                            submitted = st.form_submit_button("Log In", width='stretch')
                        if submitted:
                            admin = db.login_admin(username.strip(), password)
                            if admin:
                                st.session_state.auth_user = {
                                    "role": "admin", "id": admin["id"],
                                    "name": admin["name"] or admin["username"], "username": admin["username"],
                                }
                                st.rerun()
                            else:
                                st.error("Incorrect username or password.")

                    with signup_tab:
                        st.caption("Admin sign-up requires an invite code from the store owner.")
                        with st.form("admin_signup_form"):
                            name = st.text_input("Your name")
                            username = st.text_input("Choose a username")
                            password = st.text_input("Choose a password", type="password")
                            confirm = st.text_input("Confirm password", type="password")
                            invite = st.text_input("Admin invite code", type="password")
                            submitted = st.form_submit_button("Create Admin Account", width='stretch')
                        if submitted:
                            if not name or not username or not password:
                                st.error("Please fill in every field.")
                            elif password != confirm:
                                st.error("Passwords don't match.")
                            elif len(password) < 6:
                                st.error("Password should be at least 6 characters.")
                            else:
                                ok, msg = db.signup_admin(
                                    username.strip(), name.strip(), password,
                                    invite_code_ok=(invite == ADMIN_INVITE_CODE),
                                )
                                (st.success if ok else st.error)(msg)

    st.stop()  # nothing below this line runs until auth_user is set

# ----------------------------------------------------------------------------
# Sidebar navigation (role-based) — only reached once logged in
# ----------------------------------------------------------------------------
user = st.session_state.auth_user
if LOGO_PATH:
    st.sidebar.image(LOGO_PATH, width=110)
else:
    st.sidebar.markdown("<h2 style='text-align:center;'>☕ FEEL BREW</h2>", unsafe_allow_html=True)
st.sidebar.success(f"👋 {user['name']}  ·  {user['role'].capitalize()}")

if user["role"] == "customer":
    PAGES = ["Home", "Menu", "Cart", "Order Now", "Rewards", "My Orders", "About"]
    st.sidebar.write(f"🛒 Items in cart: {cart_item_count()}")
else:
    PAGES = ["Home", "Order History", "Analytics Dashboard", "Feedback", "About", "Admin Panel"]

page = st.sidebar.radio("Navigate", PAGES, key="nav_page", label_visibility="collapsed")

if st.sidebar.button("🚪 Log Out", width='stretch'):
    logout()

st.sidebar.markdown("---")
st.sidebar.caption("© 2026 Feel Brew Coffee Co. • Sourced with Love 🤎")

# ============================================================================
# HOME
# ============================================================================
if page == "Home":
    avg_rating = None
    fb_df = db.get_feedback_df()
    if not fb_df.empty:
        avg_rating = round(fb_df["rating"].mean(), 1)
    overall = db.get_overall_stats()

    coffee_svg = """
    <svg viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg">
        <ellipse cx="150" cy="232" rx="112" ry="18" fill="#e8d9c3"/>
        <path d="M68 118 Q68 212 150 212 Q232 212 232 118 Z" fill="#ffffff" stroke="#8c6239" stroke-width="5"/>
        <ellipse cx="150" cy="118" rx="82" ry="18" fill="#5a3a22"/>
        <ellipse cx="150" cy="115" rx="82" ry="16" fill="#7a4d2a"/>
        <path d="M228 138 Q272 138 272 168 Q272 200 228 194" fill="none" stroke="#8c6239" stroke-width="11" stroke-linecap="round"/>
        <path d="M120 98 Q108 76 124 56 Q140 36 127 16" fill="none" stroke="#c9a876" stroke-width="6" stroke-linecap="round" opacity="0.65"/>
        <path d="M150 98 Q138 74 154 54 Q170 34 157 12" fill="none" stroke="#c9a876" stroke-width="6" stroke-linecap="round" opacity="0.65"/>
        <path d="M180 98 Q168 76 184 56 Q200 36 187 16" fill="none" stroke="#c9a876" stroke-width="6" stroke-linecap="round" opacity="0.65"/>
        <g transform="translate(38,236) rotate(-20)">
            <ellipse cx="0" cy="0" rx="15" ry="9" fill="#4a2f1c"/>
            <line x1="-10" y1="0" x2="10" y2="0" stroke="#2e1c10" stroke-width="2"/>
        </g>
        <g transform="translate(258,238) rotate(18)">
            <ellipse cx="0" cy="0" rx="15" ry="9" fill="#4a2f1c"/>
            <line x1="-10" y1="0" x2="10" y2="0" stroke="#2e1c10" stroke-width="2"/>
        </g>
        <g transform="translate(18,262) rotate(42)">
            <ellipse cx="0" cy="0" rx="12" ry="8" fill="#6b4226"/>
            <line x1="-8" y1="0" x2="8" y2="0" stroke="#3a2313" stroke-width="2"/>
        </g>
    </svg>
    """

    with st.container(key="home_hero"):
        hero_left, hero_right = st.columns([3, 2], gap="large")

        with hero_left:
            st.markdown(
                '<p class="hero-eyebrow">☕ Freshly Brewed Daily</p>'
                '<h1 class="hero-title">Discover The Art<br>Of Perfect Coffee.</h1>'
                '<p class="hero-desc">Every cup tells a story — we source sustainably, '
                'roast in small batches, and craft each drink to order. Join us for '
                'a moment that\'s truly yours.</p>',
                unsafe_allow_html=True,
            )

            if user["role"] == "customer":
                if st.button("☕ Order Now →"):
                    goto("Menu")
            else:
                if st.button("📊 View Analytics →"):
                    goto("Analytics Dashboard")

            st.markdown(
                '<div class="hero-stats">'
                f'<div><div class="hero-stat-num">{overall["total_orders"]}+</div>'
                '<div class="hero-stat-label">Orders Served</div></div>'
                f'<div><div class="hero-stat-num">{len(MENU_CATALOG)}+</div>'
                '<div class="hero-stat-label">Menu Items</div></div>'
                f'<div><div class="hero-stat-num">{avg_rating if avg_rating else "New"}{" ★" if avg_rating else ""}</div>'
                '<div class="hero-stat-label">Avg Rating</div></div>'
                '</div>',
                unsafe_allow_html=True,
            )

        with hero_right:
            if HERO_IMAGE_PATH:
                with st.container(key="hero_art"):
                    st.image(HERO_IMAGE_PATH, width='stretch')
            else:
                st.markdown(f'<div class="hero-art">{coffee_svg}</div>', unsafe_allow_html=True)

    st.subheader("✨ Today's Crafted Specials")
    cols = st.columns(3)
    specials = [
        ("Vanilla Frappe", "₹340", "Smooth & creamy espresso with sweet syrup"),
        ("Cold Brew", "₹240", "Steeped 20 hours for ultra smooth caffeine"),
        ("Mocha", "₹260", "Rich chocolate drizzle topped with foam"),
    ]
    for col, (title, price, desc) in zip(cols, specials):
        with col:
            st.markdown(
                f'<div class="card-box"><h3>{title}</h3>'
                f'<p style="color:#6d4a2a; font-weight:bold;">{price}</p>'
                f'<p style="font-size:12px; color:#666;">{desc}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.subheader("💡 Coffee Recommendation")
    st.markdown(
        """
        <div style="background-color:#f2f0eb; border-left:6px solid #8c6239; padding:15px 20px; border-radius:6px;">
            <p style="margin:0; color:#543a22; font-weight:500;">
                <b>Barista Pick:</b> Try an <b>Arabica Medium Roast</b> this afternoon! It balances body
                and brightness perfectly without bringing out harsh bitterness.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if user["role"] == "admin":
        with st.expander("📊 Quick stats"):
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Orders", overall["total_orders"])
            m2.metric("Total Revenue", f"₹{overall['total_revenue']:.2f}")
            m3.metric("Avg Order Value", f"₹{overall['avg_order_value']:.2f}")

# ============================================================================
# MENU  (customer only)
# ============================================================================
elif page == "Menu":
    st.header("📋 Our Menu")
    st.caption("Freshly brewed coffee, handcrafted with love ❤️ — tap Add to build your cart.")

    CATEGORY_ICONS = {"Hot": "🔥", "Cold": "🧊", "Dessert": "🍰", "Snack": "🥪"}

    for category in ["Hot", "Cold", "Dessert", "Snack"]:
        items = {k: v for k, v in MENU_CATALOG.items() if v["category"] == category}
        if not items:
            continue
        st.markdown("---")
        st.subheader(f"{CATEGORY_ICONS[category]} {category} {'Coffee' if category in COFFEE_CATEGORIES else ''}")

        item_names = list(items.keys())
        for row_start in range(0, len(item_names), 3):
            row_items = item_names[row_start:row_start + 3]
            cols = st.columns(3)
            for col, name in zip(cols, row_items):
                info = items[name]
                with col:
                    st.markdown('<div class="menu-card">', unsafe_allow_html=True)
                    show_item_image(name)
                    st.markdown(
                        f"""
                        <h3>{name}</h3>
                        <p style="color:#8c6239;font-weight:bold;font-size:18px;">₹{info['price']}</p>
                        <p>{'⭐' * info['rating']}</p>
                        """,
                        unsafe_allow_html=True,
                    )
                    if st.button("Add to Cart", key=f"add_{name}"):
                        add_to_cart(name, info["price"], category)
                        st.toast(f"{name} added to cart ☕")
                        st.rerun()
                    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🍰 Pairs Well With")
    rec_cols = st.columns(len(utils.RECOMMENDATIONS))
    for col, (coffee, dessert) in zip(rec_cols, utils.RECOMMENDATIONS.items()):
        with col:
            st.markdown(
                f'<div class="card-box"><b>{coffee}</b><br>→ {dessert}</div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.subheader("🎟️ Active Coupons")
    coupon_cols = st.columns(len(utils.COUPONS))
    for col, (code, info) in zip(coupon_cols, utils.COUPONS.items()):
        with col:
            st.markdown(
                f'<div class="card-box"><b>{code}</b><br>'
                f'<span style="font-size:12px; color:#666;">{info["desc"]}</span></div>',
                unsafe_allow_html=True,
            )

    if st.session_state.cart:
        st.markdown("---")
        if st.button(f"🛒 View Cart ({cart_item_count()} items)", width='stretch'):
            goto("Cart")

# ============================================================================
# CART  (customer only)
# ============================================================================
elif page == "Cart":
    st.header("🛒 Shopping Cart")

    if not st.session_state.cart:
        st.info("Your cart is empty — head over to the Menu to add something delicious!")
        if st.button("☕ Browse the Menu"):
            goto("Menu")
    else:
        for i, item in enumerate(st.session_state.cart):
            col1, col2, col3, col4 = st.columns([4, 2, 2, 1])
            with col1:
                st.write(f"**{item['name']}**" + (f" — _{item['details']}_" if item["details"] else ""))
            with col2:
                st.write(f"₹{item['price']:.2f} × {item['quantity']}")
            with col3:
                st.write(f"₹{item['price'] * item['quantity']:.2f}")
            with col4:
                if st.button("❌", key=f"remove_{i}"):
                    st.session_state.cart.pop(i)
                    st.rerun()

        st.markdown("---")
        subtotal = cart_subtotal()
        st.subheader(f"Subtotal: ₹{subtotal:.2f}")

        b1, b2 = st.columns(2)
        with b1:
            if st.button("🗑️ Clear Cart", width='stretch'):
                st.session_state.cart.clear()
                st.rerun()
        with b2:
            if st.button("✅ Proceed to Checkout", width='stretch'):
                goto("Order Now")

# ============================================================================
# ORDER NOW (Checkout) — customer only
# ============================================================================
elif page == "Order Now":
    st.header("📝 Checkout")

    if not st.session_state.cart:
        st.info("Your cart is empty. Add something from the Menu first.")
        if st.button("☕ Browse the Menu"):
            goto("Menu")
        st.stop()

    st.subheader("Customer Details")
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("Your name", value=st.session_state.cart_customer_name, disabled=True)
    with c2:
        phone = st.text_input("Phone number", value=st.session_state.cart_customer_phone, disabled=True)

    st.markdown("---")
    st.subheader("🛒 Your Cart")
    for item in st.session_state.cart:
        label = item["name"] + (f" ({item['details']})" if item["details"] else "")
        st.write(f"{item['quantity']} × {label} — ₹{item['price'] * item['quantity']:.2f}")

    with st.expander("🎨 Build a custom coffee & add it to your cart"):
        cc1, cc2 = st.columns(2)
        with cc1:
            custom_coffee = st.selectbox(
                "Base coffee", ["None"] + [k for k, v in MENU_CATALOG.items() if v["category"] in COFFEE_CATEGORIES]
            )
        with cc2:
            custom_size = st.selectbox("Size", list(SIZE_PRICES.keys()))
        cc3, cc4 = st.columns(2)
        with cc3:
            custom_milk = st.selectbox("Milk", list(MILK_PRICES.keys()))
        with cc4:
            custom_topping = st.selectbox("Extra topping", list(TOPPING_PRICES.keys()))
        custom_sugar = st.slider("Sugar cubes", 0, 5, 1)

        if custom_coffee != "None":
            custom_price = (
                MENU_CATALOG[custom_coffee]["price"]
                + SIZE_PRICES[custom_size]
                + MILK_PRICES[custom_milk]
                + TOPPING_PRICES[custom_topping]
            )
            st.caption(f"Price: ₹{custom_price:.2f}")
            if st.button("➕ Add Custom Coffee to Cart"):
                details = f"{custom_size}, {custom_milk}, {custom_topping}, {custom_sugar} sugar"
                add_to_cart(
                    custom_coffee, custom_price, MENU_CATALOG[custom_coffee]["category"], details=details
                )
                st.toast(f"Custom {custom_coffee} added to cart ☕")
                st.rerun()

    st.markdown("---")
    st.subheader("🎟️ Got a coupon?")
    coupon_code = st.text_input("Enter coupon code", placeholder="e.g. WELCOME10").strip().upper()

    subtotal = cart_subtotal()
    valid, discount, coupon_msg = utils.validate_coupon(coupon_code, subtotal) if coupon_code else (False, 0.0, "")
    if coupon_code:
        (st.success if valid else st.error)(coupon_msg)
    gst = utils.calc_gst(subtotal - discount)
    total = round(subtotal - discount + gst, 2)

    st.markdown("---")
    st.subheader("🧾 Bill Summary")
    discount_html = (
        f'<p style="margin:2px 0; color:#2e7d32;">Discount ({coupon_code}): -₹{discount:.2f}</p>'
        if valid else ""
    )
    st.markdown(
        '<div class="receipt-container">'
        '<p style="margin:0; color:#8c6239; font-size:11px; font-weight:bold; letter-spacing:1.5px;">'
        'FEEL BREW DIGITAL RECEIPT</p>'
        f'<h3 style="margin:6px 0 16px 0; color:#6d4a2a; font-size:20px;">'
        f'Order Summary for {name if name else "Customer"}</h3>'
        f'<p style="margin:2px 0;">Subtotal: ₹{subtotal:.2f}</p>'
        f'{discount_html}'
        f'<p style="margin:2px 0;">GST (5%): ₹{gst:.2f}</p>'
        '<hr style="border:none; border-top:1px dashed #c0b3a3; margin:15px 0;">'
        f'<h2 style="margin:0; color:#8c6239; font-size:24px;">Total Bill: ₹{total:.2f}</h2>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='margin-bottom:20px;'></div>", unsafe_allow_html=True)

    if st.button("Place Order", width='stretch'):
        customer_id = db.get_or_create_customer(name, phone)
        points_earned = int(round(total / 10))
        order_id = db.create_order(
            customer_id, subtotal, discount, gst, total,
            coupon_code if valid else None, points_earned,
        )
        for item in st.session_state.cart:
            db.add_order_item(
                order_id, item["name"], item["details"] or "-", "-", "-", 0,
                item["quantity"], item["price"],
            )
            db.decrement_inventory(
                item["name"], "None", "None", 0,
                is_coffee=item["category"] in COFFEE_CATEGORIES,
                quantity=item["quantity"],
            )
        db.add_points(customer_id, points_earned)

        invoice_no = f"FB-{order_id:05d}"
        pdf_bytes = utils.generate_invoice_pdf(
            invoice_no, name, phone,
            [
                {"name": item["name"], "details": item["details"],
                 "quantity": item["quantity"], "price": item["price"]}
                for item in st.session_state.cart
            ],
            subtotal, discount, gst, total, coupon_code if valid else None,
        )
        st.session_state.last_order_id = order_id
        st.session_state.last_invoice_bytes = pdf_bytes
        st.session_state.last_qr_bytes = utils.generate_qr_code(
            f"upi://pay?pa=feelbrew@upi&pn=FeelBrewCoffee&am={total:.2f}&cu=INR"
        )
        st.session_state.cart = []

        st.balloons()
        st.success(
            f"✨ Thank you, {name}! Order **{invoice_no}** placed — you earned "
            f"**{points_earned} points**. Pick up from the counter in 5 mins!"
        )

    if st.session_state.last_invoice_bytes:
        st.markdown("---")
        st.subheader("💳 Payment & Invoice")
        ic1, ic2 = st.columns(2)
        with ic1:
            st.download_button(
                "⬇️ Download Invoice (PDF)",
                data=st.session_state.last_invoice_bytes,
                file_name=f"invoice_{st.session_state.last_order_id}.pdf",
                mime="application/pdf",
                width='stretch',
            )
            if st.button("📜 View My Orders", width='stretch'):
                goto("My Orders")
        with ic2:
            st.image(st.session_state.last_qr_bytes, caption="Scan & Pay", width=180)

# ============================================================================
# REWARDS  (customer only)
# ============================================================================
elif page == "Rewards":
    st.header("🎁 Loyalty Rewards")
    st.caption("Earn 1 point for every ₹10 spent. Redeem points for future discounts (ask staff at counter).")

    pts = db.get_customer_points(user["phone"])
    st.markdown(
        f"""
        <div class="card-box">
            <p style="font-size:13px; color:#666;">Your Points</p>
            <h1 style="margin:0;">{pts}</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.subheader("How it works")
    st.markdown(
        """
        <div class="card-box" style="text-align:left;">
            <p>Order ₹250 → 25 Points ⬇️</p>
            <p style="color:#666; font-size:13px;">Every ₹10 spent = 1 loyalty point, credited automatically when your order is placed.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================================
# MY ORDERS  (customer only — auto-filtered to their own phone number)
# ============================================================================
elif page == "My Orders":
    st.header("📜 My Orders")

    df = db.get_order_history(phone=user["phone"])
    if df.empty:
        st.info("You haven't placed any orders yet.")
    else:
        st.dataframe(df, width='stretch', hide_index=True)

# ============================================================================
# ORDER HISTORY  (admin only — full search across all customers)
# ============================================================================
elif page == "Order History":
    st.header("📜 Order History")

    f1, f2, f3 = st.columns(3)
    with f1:
        search_name = st.text_input("Search by name")
    with f2:
        search_phone = st.text_input("Search by phone")
    with f3:
        search_date = st.date_input("Search by date", value=None)

    date_str = search_date.strftime("%Y-%m-%d") if search_date else None
    df = db.get_order_history(name=search_name or None, phone=search_phone or None, date=date_str)

    if df.empty:
        st.info("No orders found for these filters yet.")
    else:
        st.dataframe(df, width='stretch', hide_index=True)
        st.download_button(
            "⬇️ Export results as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="order_history.csv",
            mime="text/csv",
        )

# ============================================================================
# ANALYTICS DASHBOARD  (admin only)
# ============================================================================
elif page == "Analytics Dashboard":
    st.header("📊 Analytics Dashboard")

    orders_df = db.get_all_orders_full()
    overall = db.get_overall_stats()

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Orders", overall["total_orders"])
    m2.metric("Total Revenue", f"₹{overall['total_revenue']:.2f}")
    m3.metric("Average Order Value", f"₹{overall['avg_order_value']:.2f}")

    if orders_df.empty:
        st.info("No order data yet — place a few orders to populate analytics.")
    else:
        orders_df["date"] = pd.to_datetime(orders_df["date"])
        orders_df["day"] = orders_df["date"].dt.date
        orders_df["week"] = orders_df["date"].dt.to_period("W").astype(str)
        orders_df["month"] = orders_df["date"].dt.to_period("M").astype(str)
        orders_df["hour"] = orders_df["date"].dt.hour

        st.markdown("---")
        st.subheader("💰 Revenue")
        rev_tab_d, rev_tab_w, rev_tab_m = st.tabs(["Daily", "Weekly", "Monthly"])
        with rev_tab_d:
            daily = orders_df.groupby("day")["total"].sum().reset_index()
            st.plotly_chart(px.bar(daily, x="day", y="total", labels={"total": "Revenue (₹)"},
                                    color_discrete_sequence=["#8c6239"]), width='stretch')
        with rev_tab_w:
            weekly = orders_df.groupby("week")["total"].sum().reset_index()
            st.plotly_chart(px.bar(weekly, x="week", y="total", labels={"total": "Revenue (₹)"},
                                    color_discrete_sequence=["#8c6239"]), width='stretch')
        with rev_tab_m:
            monthly = orders_df.groupby("month")["total"].sum().reset_index()
            st.plotly_chart(px.bar(monthly, x="month", y="total", labels={"total": "Revenue (₹)"},
                                    color_discrete_sequence=["#8c6239"]), width='stretch')

        st.markdown("---")
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("☕ Most Sold Items")
            top_items = orders_df.groupby("coffee")["quantity"].sum().reset_index().sort_values("quantity", ascending=False)
            st.plotly_chart(px.bar(top_items, x="coffee", y="quantity",
                                    color_discrete_sequence=["#8c6239"]), width='stretch')
        with c2:
            st.subheader("🥧 Category Split")
            cat_map = {k: v["category"] for k, v in MENU_CATALOG.items()}
            orders_df["category"] = orders_df["coffee"].map(cat_map).fillna("Other")
            cat_counts = orders_df.groupby("category")["quantity"].sum().reset_index()
            st.plotly_chart(px.pie(cat_counts, names="category", values="quantity",
                                    color_discrete_sequence=px.colors.sequential.Brwnyl), width='stretch')

        st.markdown("---")
        c3, c4 = st.columns(2)
        with c3:
            st.subheader("⏰ Peak Ordering Hours")
            st.plotly_chart(px.histogram(orders_df, x="hour", nbins=24,
                                          color_discrete_sequence=["#8c6239"]), width='stretch')
        with c4:
            st.subheader("📈 Revenue Trend")
            trend = orders_df.groupby("day")["total"].sum().reset_index()
            st.plotly_chart(px.line(trend, x="day", y="total", markers=True,
                                     color_discrete_sequence=["#8c6239"]), width='stretch')

        st.markdown("---")
        st.subheader("🏆 Top Customers")
        top_customers = db.get_top_customers(limit=10)
        st.dataframe(top_customers, width='stretch', hide_index=True)

# ============================================================================
# FEEDBACK — customers submit, admin reviews
# ============================================================================
elif page == "Feedback":
    st.header("💬 Feedback")

    if user["role"] == "admin":
        st.caption("Review what customers are saying.")
        fb_df = db.get_feedback_df()
        if fb_df.empty:
            st.info("No feedback yet.")
        else:
            for _, row in fb_df.iterrows():
                st.markdown(
                    f"""
                    <div class="card-box" style="text-align:left;">
                        <b>{row['name']}</b> {'⭐' * int(row['rating'])}
                        <p style="color:#666; font-size:13px; margin:4px 0 0 0;">{row['review']}</p>
                        <p style="color:#aaa; font-size:11px; margin:4px 0 0 0;">{row['date']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.caption("We'd love to hear how your visit went!")
        rating = st.select_slider("Rating", options=[1, 2, 3, 4, 5], value=5,
                                   format_func=lambda x: "⭐" * x)
        comment = st.text_area("Tell us more")
        if st.button("Submit Feedback"):
            if not comment:
                st.error("Please add a comment before submitting.")
            else:
                db.add_feedback(user["name"], rating, comment)
                st.toast("Thanks for your feedback! 💛", icon="✅")
                st.success("Feedback submitted — thank you!")

# ============================================================================
# ABOUT
# ============================================================================
elif page == "About":
    st.header("About Feel Brew")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            """
            <div class="card-box" style="text-align:left;">
                <h3>Our Mission</h3>
                <p style="color:#555;">To craft every cup with care, using sustainably sourced
                beans, and to make every visit feel like a small, warm story.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="card-box" style="text-align:left;">
                <h3>Our Vision</h3>
                <p style="color:#555;">To become the neighborhood's favorite third place —
                where great coffee meets genuine community.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    c3, c4 = st.columns(2)
    with c3:
        st.markdown(
            """
            <div class="card-box" style="text-align:left;">
                <h3>Opening Hours</h3>
                <p style="color:#555;">Mon – Fri: 7:00 AM – 9:00 PM<br>
                Sat – Sun: 8:00 AM – 10:00 PM</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            """
            <div class="card-box" style="text-align:left;">
                <h3>Contact</h3>
                <p style="color:#555;">📍 Gajuwaka, Visakhapatnam<br>
                📞 +91 911112312<br>
                ✉️ hello@feelbrew.coffee</p>
            </div>  
            """,
            unsafe_allow_html=True,
        )

# ============================================================================
# ADMIN PANEL  (admin only — already gated by login, no separate password)
# ============================================================================
elif page == "Admin Panel":
    st.header("🔐 Admin Panel")

    today = db.get_today_stats()
    overall = db.get_overall_stats()

    st.subheader("Today's Sales")
    m1, m2, m3 = st.columns(3)
    m1.metric("Revenue", f"₹{today['revenue']:.2f}")
    m2.metric("Orders", today["orders"])
    m3.metric("Customers", today["customers"])

    st.markdown("---")
    st.subheader("Inventory & Low Stock")
    inv_df = db.get_inventory_df()
    for _, row in inv_df.iterrows():
        pct = min(row["stock"] / max(row["stock"] + row["threshold"], 1), 1.0)
        label = f"{row['item']} — {row['stock']:.0f}{row['unit']} ({row['status']})"
        st.progress(pct, text=label)
        if row["status"] == "Low":
            st.warning(f"⚠️ {row['item']} is running low!")

    with st.expander("➕ Restock an item"):
        item_choice = st.selectbox("Item", inv_df["item"].tolist())
        add_amt = st.number_input("Amount to add", min_value=0.0, step=10.0)
        if st.button("Restock"):
            db.restock_item(item_choice, add_amt)
            st.success(f"Restocked {item_choice} by {add_amt}.")
            st.rerun()

    st.markdown("---")
    st.subheader("Export Data")
    all_orders = db.get_all_orders_full()
    st.download_button(
        "⬇️ Export All Orders (CSV)",
        data=all_orders.to_csv(index=False).encode("utf-8"),
        file_name="feel_brew_orders.csv",
        mime="text/csv",
        disabled=all_orders.empty,
    )

    st.markdown("---")
    st.subheader("Overall Stats")
    o1, o2, o3 = st.columns(3)
    o1.metric("Total Orders", overall["total_orders"])
    o2.metric("Total Revenue", f"₹{overall['total_revenue']:.2f}")
    o3.metric("Avg Order Value", f"₹{overall['avg_order_value']:.2f}")