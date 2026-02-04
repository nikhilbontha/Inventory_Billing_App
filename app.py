import streamlit as st
import mysql.connector
from billing import generate_bill

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="inventory_db"
    )

st.set_page_config(page_title="Inventory & Billing Management", layout="wide")
st.title("🛒 Inventory & Billing Management")

menu = ["Add Product", "Billing", "Daily Sales"]
choice = st.sidebar.selectbox("Menu", menu)

conn = get_connection()
cur = conn.cursor()

# ---------------- ADD PRODUCT ----------------
if choice == "Add Product":
    st.header("➕ Add Product")

    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0)
    stock = st.number_input("Stock", min_value=0, step=1)

    if st.button("Add"):
        cur.execute(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)",
            (name, price, stock)
        )
        conn.commit()
        st.success("Product Added Successfully")

# ---------------- BILLING ----------------
elif choice == "Billing":
    generate_bill(conn)

# ---------------- DAILY SALES ----------------
elif choice == "Daily Sales":
    st.header("📊 Daily Sales Summary")

    cur.execute(
        "SELECT IFNULL(SUM(total_amount), 0) FROM bills WHERE bill_date = CURDATE()"
    )
    total = cur.fetchone()[0]

    st.metric("Today's Sales", f"₹ {total}")
