import streamlit as st
from datetime import date

def generate_bill(conn):
    cur = conn.cursor()

    if "cart" not in st.session_state:
        st.session_state.cart = []

    st.header("🧾 Generate Bill")

    cur.execute("SELECT id, name, price, stock FROM products")
    products = cur.fetchall()

    if not products:
        st.warning("No products available")
        return

    product_map = {p[1]: p for p in products}

    col1, col2 = st.columns(2)

    with col1:
        product = st.selectbox("Product", product_map.keys())
        qty = st.number_input("Quantity", min_value=1, step=1)

        if st.button("Add to Cart"):
            pid, name, price, stock = product_map[product]

            if qty <= stock:
                st.session_state.cart.append((pid, name, qty, price))

                cur.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s",
                    (qty, pid)
                )
                conn.commit()
                st.success("Added to cart")
            else:
                st.error("Insufficient stock")

    with col2:
        st.subheader("🛒 Cart")
        total = 0
        for _, name, qty, price in st.session_state.cart:
            amount = qty * price
            st.write(f"{name} × {qty} = ₹{amount}")
            total += amount

        st.write(f"### Total: ₹ {total}")

        if st.button("Generate Bill"):
            cur.execute(
                "INSERT INTO bills (bill_date, total_amount) VALUES (%s, %s)",
                (date.today(), total)
            )
            bill_id = cur.lastrowid

            for pid, _, qty, _ in st.session_state.cart:
                cur.execute(
                    "INSERT INTO bill_items (bill_id, product_id, quantity) VALUES (%s, %s, %s)",
                    (bill_id, pid, qty)
                )

            conn.commit()
            st.success("Bill Generated")

            st.download_button(
                "Download Bill",
                data=str(st.session_state.cart),
                file_name="bill.txt"
            )

            st.session_state.cart = []
