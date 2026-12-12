import streamlit as st
import pandas as pd
import json
import os
import hashlib
from datetime import datetime

st.set_page_config(page_title="Supply Chain & Inventory Management", layout="wide", page_icon="📦",
                   initial_sidebar_state="expanded")

DB_FILE = "scm_database.json"


def h(p):
    return hashlib.sha256(p.encode()).hexdigest()


# ---------------- Users & permissions ----------------
USERS = {
    "admin": {"pw": h("admin123"), "name": "Admin", "role": "admin", "label": "Administrator"},
    "owner": {"pw": h("owner123"), "name": "Owner", "role": "owner", "label": "Owner"},
    "wmanager": {"pw": h("wm123"), "name": "Warehouse Manager", "role": "wmanager", "label": "Warehouse manager"},
    "wemployee": {"pw": h("we123"), "name": "Warehouse Employee", "role": "wemployee", "label": "Warehouse employee"},
    "pmanager": {"pw": h("pm123"), "name": "Purchasing Manager", "role": "pmanager", "label": "Purchasing manager"},
    "pemployee": {"pw": h("pe123"), "name": "Purchasing Employee", "role": "pemployee", "label": "Purchasing employee"},
}

PERMS = {
    "product_edit": {"admin", "owner", "wmanager", "pmanager"},
    "stock_adjust": {"admin", "wmanager", "wemployee"},
    "po_create": {"admin", "pmanager", "pemployee"},
    "po_approve": {"admin", "owner", "pmanager"},
    "po_receive": {"admin", "wmanager", "wemployee"},
    "supplier_edit": {"admin", "pmanager"},
    "warehouse_edit": {"admin", "owner"},
}

PAGES = ["Dashboard", "Products", "Stock", "Purchase orders", "Suppliers", "Warehouses", "Audit log"]


def can(action):
    return st.session_state.user["role"] in PERMS[action]


# ---------------- Database ----------------
def default_db():
    return {
        "products": [
            {"code": "P-001", "name": "Rice 5 kg", "minimum": 50},
            {"code": "P-002", "name": "Sugar 1 kg", "minimum": 80},
            {"code": "P-003", "name": "Olive Oil 1 L", "minimum": 40},
            {"code": "P-004", "name": "Pasta 500 g", "minimum": 60},
            {"code": "P-005", "name": "Tea box", "minimum": 40},
            {"code": "P-006", "name": "Coffee 250 g", "minimum": 50},
        ],
        "warehouses": [
            {"code": "W-01", "name": "Main Warehouse", "location": "Cairo"},
            {"code": "W-02", "name": "Branch Warehouse", "location": "Giza"},
        ],
        "suppliers": [
            {"code": "S-001", "name": "Delta Foods", "contact": "Mona Samir", "phone": "0100 000 0001"},
            {"code": "S-002", "name": "Nile Trading", "contact": "Khaled Adel", "phone": "0100 000 0002"},
        ],
        "stock": [
            {"product": "P-001", "warehouse": "W-01", "qty": 130},
            {"product": "P-001", "warehouse": "W-02", "qty": 80},
            {"product": "P-002", "warehouse": "W-01", "qty": 40},
            {"product": "P-002", "warehouse": "W-02", "qty": 25},
            {"product": "P-003", "warehouse": "W-01", "qty": 100},
            {"product": "P-003", "warehouse": "W-02", "qty": 50},
            {"product": "P-004", "warehouse": "W-01", "qty": 180},
            {"product": "P-004", "warehouse": "W-02", "qty": 0},
            {"product": "P-005", "warehouse": "W-01", "qty": 25},
            {"product": "P-005", "warehouse": "W-02", "qty": 0},
            {"product": "P-006", "warehouse": "W-01", "qty": 67},
            {"product": "P-006", "warehouse": "W-02", "qty": 50},
        ],
        "purchase_orders": [
            {"id": "PO-0001", "supplier": "S-001", "product": "P-002", "qty": 95,
             "status": "Pending approval", "created_by": "pemployee", "date": "2026-12-08"},
            {"id": "PO-0002", "supplier": "S-002", "product": "P-005", "qty": 55,
             "status": "On the way", "created_by": "pmanager", "date": "2026-12-05"},
        ],
        "audit": [],
    }


def save_db():
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.db, f, indent=2, ensure_ascii=False)


def init_db():
    if "db" not in st.session_state:
        if os.path.exists(DB_FILE):
            with open(DB_FILE, "r", encoding="utf-8") as f:
                st.session_state.db = json.load(f)
        else:
            st.session_state.db = default_db()
            save_db()


def log(action, details=""):
    st.session_state.db["audit"].append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user": st.session_state.user["username"],
        "action": action,
        "details": details,
    })
    save_db()


def total_stock(code):
    return sum(s["qty"] for s in st.session_state.db["stock"] if s["product"] == code)


def pname(code):
    return next((p["name"] for p in st.session_state.db["products"] if p["code"] == code), code)


def sname(code):
    return next((s["name"] for s in st.session_state.db["suppliers"] if s["code"] == code), code)


def wname(code):
    return next((w["name"] for w in st.session_state.db["warehouses"] if w["code"] == code), code)


# ---------------- Styling ----------------
CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] {visibility: visible !important;}
header {background: transparent !important;}
[data-testid="stSidebarCollapsedControl"] *, [data-testid="collapsedControl"] * {color: #14233f !important;}
.stApp {background: linear-gradient(180deg, #f4f8ff 0%, #dbe8fb 100%); color: #14233f;}
.block-container {padding-top: 2rem; max-width: 1100px;}
h1, h2, h3, h4, p, label, span, div {color: #14233f;}
[data-testid="stSidebar"] {background: #14305a;}
[data-testid="stSidebar"] * {color: #ffffff !important;}
[data-testid="stSidebar"] .stButton button {
    width: 100%; text-align: left; justify-content: flex-start;
    background: transparent; border: none; border-radius: 6px; padding: 6px 10px;
}
[data-testid="stSidebar"] .stButton button:hover {background: rgba(255,255,255,0.12);}
[data-testid="stSidebar"] .stButton button[kind="primary"] {background: #2f6bc4;}
.brand {font-weight: 700; font-size: 15px; margin-bottom: 0;}
.brand-sub {font-size: 12px; opacity: .8; margin-bottom: 14px;}
.userbox-name {font-weight: 700; font-size: 13px; margin: 0;}
.userbox-role {font-size: 12px; opacity: .8; margin-bottom: 8px;}
.summary {font-size: 14px; margin-bottom: 22px;}
.summary b {font-size: 16px; margin-left: 14px;}
.summary b:first-child {margin-left: 0;}
.tbl {width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #d5dfef;
      border-radius: 8px; overflow: hidden; font-size: 14px;}
.tbl th {text-align: left; padding: 9px 12px; background: #f1f5fb; font-weight: 600; font-size: 13px;}
.tbl td {padding: 9px 12px; border-top: 1px solid #e6ecf5;}
.low {color: #b42318; font-weight: 700;}
.note {font-size: 12px; opacity: .75; margin-top: 8px;}
.demo code {font-size: 11px; background: #eef2f8; padding: 2px 5px; border-radius: 4px; margin-right: 4px;}
</style>
"""
HIDE_SIDEBAR = "<style>[data-testid='stSidebar'], [data-testid='collapsedControl'] {display: none;}</style>"


# ---------------- Login ----------------
def login_page():
    st.markdown(HIDE_SIDEBAR, unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        st.write("")
        st.write("")
        with st.container(border=True):
            st.markdown("### Supply Chain & Inventory Management")
            st.caption("Log in to continue.")
            with st.form("login"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                ok = st.form_submit_button("Log in", type="primary", use_container_width=True)
            if ok:
                user = USERS.get(u.strip())
                if user and user["pw"] == h(p):
                    st.session_state.user = {"username": u.strip(), **{k: v for k, v in user.items() if k != "pw"}}
                    st.session_state.page = "Dashboard"
                    log("Login", "User logged in")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
            st.markdown("---")
            st.markdown(
                "<div class='demo'><small>Demo accounts (username / password):</small><br>"
                "<code>admin / admin123</code> <code>owner / owner123</code> <code>wmanager / wm123</code> "
                "<code>wemployee / we123</code> <code>pmanager / pm123</code> <code>pemployee / pe123</code></div>",
                unsafe_allow_html=True,
            )


# ---------------- Sidebar ----------------
def sidebar():
    with st.sidebar:
        st.markdown("<p class='brand'>Inventory Platform</p><p class='brand-sub'>Supply chain & stock control</p>",
                    unsafe_allow_html=True)
        for pg in PAGES:
            if st.button(pg, key=f"nav_{pg}", use_container_width=True,
                         type="primary" if st.session_state.page == pg else "secondary"):
                st.session_state.page = pg
                st.rerun()
        st.markdown("---")
        u = st.session_state.user
        st.markdown(f"<p class='userbox-name'>{u['name']}</p><p class='userbox-role'>{u['label']}</p>",
                    unsafe_allow_html=True)
        if st.button("Log out", key="logout"):
            log("Logout", "User logged out")
            st.session_state.pop("user", None)
            st.rerun()


# ---------------- Pages ----------------
def page_dashboard():
    db = st.session_state.db
    st.title("Dashboard")
    units = sum(s["qty"] for s in db["stock"])
    waiting = sum(1 for o in db["purchase_orders"] if o["status"] == "Pending approval")
    way = sum(1 for o in db["purchase_orders"] if o["status"] == "On the way")
    st.markdown(
        f"<div class='summary'><b>{len(db['products'])}</b> products <b>{units}</b> units in stock "
        f"<b>{waiting}</b> orders waiting for approval <b>{way}</b> orders on the way</div>",
        unsafe_allow_html=True,
    )
    st.markdown("#### Products below minimum stock")
    rows = ""
    for p in db["products"]:
        stock = total_stock(p["code"])
        if stock < p["minimum"]:
            reorder = p["minimum"] * 2 - stock
            rows += (f"<tr><td>{p['code']}</td><td>{p['name']}</td><td class='low'>{stock}</td>"
                     f"<td>{p['minimum']}</td><td>{reorder}</td></tr>")
    if rows:
        st.markdown(
            "<table class='tbl'><tr><th>Code</th><th>Product</th><th>In stock</th><th>Minimum</th>"
            f"<th>Suggested reorder</th></tr>{rows}</table>"
            "<div class='note'>Suggested reorder brings a product back to twice its minimum level.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.success("All products are above their minimum stock level.")


def page_products():
    db = st.session_state.db
    st.title("Products")
    df = pd.DataFrame([{"Code": p["code"], "Product": p["name"], "Minimum": p["minimum"],
                        "In stock": total_stock(p["code"])} for p in db["products"]])
    st.dataframe(df, use_container_width=True, hide_index=True)
    if can("product_edit"):
        with st.expander("Add / update product"):
            with st.form("prod_form", clear_on_submit=True):
                name = st.text_input("Product name")
                minimum = st.number_input("Minimum stock", min_value=0, value=50)
                if st.form_submit_button("Save product", type="primary"):
                    if name.strip():
                        ex = next((p for p in db["products"] if p["name"].lower() == name.strip().lower()), None)
                        if ex:
                            ex["minimum"] = int(minimum)
                            log("Update product", f"{ex['code']} minimum={minimum}")
                        else:
                            n = max(int(p["code"].split("-")[1]) for p in db["products"]) + 1 if db["products"] else 1
                            code = f"P-{n:03d}"
                            db["products"].append({"code": code, "name": name.strip(), "minimum": int(minimum)})
                            for w in db["warehouses"]:
                                db["stock"].append({"product": code, "warehouse": w["code"], "qty": 0})
                            log("Add product", f"{code} {name.strip()}")
                        save_db()
                        st.rerun()


def page_stock():
    db = st.session_state.db
    st.title("Stock")
    rows = []
    for s in db["stock"]:
        rows.append({"Code": s["product"], "Product": pname(s["product"]),
                     "Warehouse": wname(s["warehouse"]), "Quantity": s["qty"]})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    if can("stock_adjust"):
        st.markdown("#### Stock movement")
        with st.form("stock_form"):
            c1, c2 = st.columns(2)
            prod = c1.selectbox("Product", [p["code"] for p in db["products"]], format_func=pname)
            wh = c2.selectbox("Warehouse", [w["code"] for w in db["warehouses"]], format_func=wname)
            c3, c4 = st.columns(2)
            kind = c3.selectbox("Movement", ["Receive (add)", "Issue (remove)", "Set exact quantity"])
            qty = c4.number_input("Quantity", min_value=0, value=1)
            if st.form_submit_button("Apply", type="primary"):
                rec = next((s for s in db["stock"] if s["product"] == prod and s["warehouse"] == wh), None)
                if rec is None:
                    rec = {"product": prod, "warehouse": wh, "qty": 0}
                    db["stock"].append(rec)
                old = rec["qty"]
                if kind.startswith("Receive"):
                    rec["qty"] += int(qty)
                elif kind.startswith("Issue"):
                    if qty > old:
                        st.error("Not enough stock to issue that quantity.")
                        st.stop()
                    rec["qty"] -= int(qty)
                else:
                    rec["qty"] = int(qty)
                log("Stock movement", f"{prod} @ {wh}: {old} -> {rec['qty']} ({kind})")
                st.rerun()
    else:
        st.info("Your role has read-only access to stock.")


def page_po():
    db = st.session_state.db
    st.title("Purchase orders")
    rows = [{"Order": o["id"], "Date": o["date"], "Supplier": sname(o["supplier"]),
             "Product": pname(o["product"]), "Quantity": o["qty"], "Status": o["status"],
             "Created by": o["created_by"]} for o in db["purchase_orders"]]
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    if can("po_create"):
        with st.expander("Create purchase order"):
            with st.form("po_form", clear_on_submit=True):
                c1, c2, c3 = st.columns(3)
                sup = c1.selectbox("Supplier", [s["code"] for s in db["suppliers"]], format_func=sname)
                prod = c2.selectbox("Product", [p["code"] for p in db["products"]], format_func=pname)
                qty = c3.number_input("Quantity", min_value=1, value=10)
                if st.form_submit_button("Submit for approval", type="primary"):
                    n = max([int(o["id"].split("-")[1]) for o in db["purchase_orders"]], default=0) + 1
                    oid = f"PO-{n:04d}"
                    db["purchase_orders"].append({
                        "id": oid, "supplier": sup, "product": prod, "qty": int(qty),
                        "status": "Pending approval", "created_by": st.session_state.user["username"],
                        "date": datetime.now().strftime("%Y-%m-%d")})
                    log("Create PO", f"{oid} {prod} x{qty}")
                    st.rerun()

    pending = [o for o in db["purchase_orders"] if o["status"] == "Pending approval"]
    if pending and can("po_approve"):
        st.markdown("#### Approvals")
        for o in pending:
            with st.container(border=True):
                a, b, c = st.columns([3, 1, 1])
                a.write(f"**{o['id']}** · {pname(o['product'])} × {o['qty']} · {sname(o['supplier'])}")
                if b.button("Approve", key=f"ap_{o['id']}", type="primary"):
                    o["status"] = "On the way"
                    log("Approve PO", o["id"])
                    st.rerun()
                if c.button("Reject", key=f"rj_{o['id']}"):
                    o["status"] = "Rejected"
                    log("Reject PO", o["id"])
                    st.rerun()

    transit = [o for o in db["purchase_orders"] if o["status"] == "On the way"]
    if transit and can("po_receive"):
        st.markdown("#### Receive goods")
        for o in transit:
            with st.container(border=True):
                a, b, c = st.columns([3, 2, 1])
                a.write(f"**{o['id']}** · {pname(o['product'])} × {o['qty']}")
                wh = b.selectbox("Warehouse", [w["code"] for w in db["warehouses"]],
                                 format_func=wname, key=f"rw_{o['id']}", label_visibility="collapsed")
                if c.button("Receive", key=f"rc_{o['id']}", type="primary"):
                    rec = next((s for s in db["stock"] if s["product"] == o["product"] and s["warehouse"] == wh), None)
                    if rec is None:
                        rec = {"product": o["product"], "warehouse": wh, "qty": 0}
                        db["stock"].append(rec)
                    rec["qty"] += o["qty"]
                    o["status"] = "Received"
                    log("Receive PO", f"{o['id']} -> {wh} (+{o['qty']})")
                    st.rerun()


def page_suppliers():
    db = st.session_state.db
    st.title("Suppliers")
    st.dataframe(pd.DataFrame(db["suppliers"]).rename(columns=str.title), use_container_width=True, hide_index=True)
    if can("supplier_edit"):
        with st.expander("Add supplier"):
            with st.form("sup_form", clear_on_submit=True):
                name = st.text_input("Supplier name")
                contact = st.text_input("Contact person")
                phone = st.text_input("Phone")
                if st.form_submit_button("Save supplier", type="primary") and name.strip():
                    n = max([int(s["code"].split("-")[1]) for s in db["suppliers"]], default=0) + 1
                    code = f"S-{n:03d}"
                    db["suppliers"].append({"code": code, "name": name.strip(), "contact": contact, "phone": phone})
                    log("Add supplier", f"{code} {name.strip()}")
                    st.rerun()


def page_warehouses():
    db = st.session_state.db
    st.title("Warehouses")
    st.dataframe(pd.DataFrame(db["warehouses"]).rename(columns=str.title), use_container_width=True, hide_index=True)
    if can("warehouse_edit"):
        with st.expander("Add warehouse"):
            with st.form("wh_form", clear_on_submit=True):
                name = st.text_input("Warehouse name")
                loc = st.text_input("Location")
                if st.form_submit_button("Save warehouse", type="primary") and name.strip():
                    n = max([int(w["code"].split("-")[1]) for w in db["warehouses"]], default=0) + 1
                    code = f"W-{n:02d}"
                    db["warehouses"].append({"code": code, "name": name.strip(), "location": loc})
                    for p in db["products"]:
                        db["stock"].append({"product": p["code"], "warehouse": code, "qty": 0})
                    log("Add warehouse", f"{code} {name.strip()}")
                    st.rerun()


def page_audit():
    st.title("Audit log")
    audit = st.session_state.db["audit"]
    if not audit:
        st.info("No activity recorded yet.")
        return
    df = pd.DataFrame(audit[::-1]).rename(columns=str.title)
    st.dataframe(df, use_container_width=True, hide_index=True)


# ---------------- Main ----------------
init_db()
st.markdown(CSS, unsafe_allow_html=True)
st.session_state.setdefault("page", "Dashboard")

if "user" not in st.session_state:
    login_page()
else:
    
    sidebar()
    PAGE_FUNCS = {
        "Dashboard": page_dashboard,
        "Products": page_products,
        "Stock": page_stock,
        "Purchase orders": page_po,
        "Suppliers": page_suppliers,
        "Warehouses": page_warehouses,
        "Audit log": page_audit,
    }
    PAGE_FUNCS[st.session_state.page]()
