import streamlit as st
from supabase import create_client
import time

st.set_page_config(page_title="Dhaba POS", layout="centered")

# Connect to Supabase using Streamlit Secrets
url = st.secrets["SUPABASE_URL"]
key = st.secrets["SUPABASE_KEY"]
supabase = create_client(url, key)

# --- SIMPLE PIN LOGIN ---
if "role" not in st.session_state:
    st.session_state.role = None

if st.session_state.role is None:
    st.title("Dhaba POS Login")
    pin = st.text_input("Enter PIN (1111 = Waiter, 2222 = Kitchen)", type="password")
    if st.button("Login", use_container_width=True):
        if pin == "1111":
            st.session_state.role = "Waiter"
            st.rerun()
        elif pin == "2222":
            st.session_state.role = "Kitchen"
            st.rerun()
        else:
            st.error("Wrong PIN")
    st.stop()

# Logout button in top bar
col1, col2 = st.columns([3, 1])
col1.subheader(f"Mode: {st.session_state.role}")
if col2.button("Logout"):
    st.session_state.role = None
    st.rerun()

st.divider()

# ==========================================
# VIEW 1: WAITER VIEW (Run on Mobile)
# ==========================================
if st.session_state.role == "Waiter":
    table_no = st.selectbox("Select Table / Token", ["Table 1", "Table 2", "Table 3", "Table 4", "Takeaway"])
    
    st.write("**Quick Menu:**")
    c1, c2 = st.columns(2)
    chai = c1.number_input("Doodh Patti", min_value=0, step=1)
    paratha = c2.number_input("Sada Paratha", min_value=0, step=1)
    anda = c1.number_input("Anda Paratha", min_value=0, step=1)
    karahi = c2.number_input("Chicken Karahi", min_value=0, step=1)

    if st.button("Send Order to Kitchen", type="primary", use_container_width=True):
        order_list = []
        if chai > 0: order_list.append(f"{chai}x Doodh Patti")
        if paratha > 0: order_list.append(f"{paratha}x Sada Paratha")
        if anda > 0: order_list.append(f"{anda}x Anda Paratha")
        if karahi > 0: order_list.append(f"{karahi}x Chicken Karahi")

        if not order_list:
            st.warning("Select at least 1 item first!")
        else:
            summary = ", ".join(order_list)
            supabase.table("orders").insert({
                "table_no": table_no,
                "items": summary,
                "status": "Pending"
            }).execute()
            st.success(f"Sent to Kitchen: {summary}")

# ==========================================
# VIEW 2: KITCHEN VIEW (Run on Laptop)
# ==========================================
elif st.session_state.role == "Kitchen":
    if st.button("Refresh Orders Now"):
        st.rerun()

    # Fetch pending orders
    response = supabase.table("orders").select("*").eq("status", "Pending").order("id").execute()
    pending_orders = response.data

    if not pending_orders:
        st.info("No pending orders right now. Waiting for waiter...")
    else:
        for order in pending_orders:
            with st.container(border=True):
                st.markdown(f"### {order['table_no']} (Order #{order['id']})")
                st.write(f"**Items:** {order['items']}")
                if st.button("Mark Completed", key=f"done_{order['id']}", type="primary"):
                    supabase.table("orders").update({"status": "Completed"}).eq("id", order["id"]).execute()
                    st.rerun()

    # Auto-refresh kitchen screen every 5 seconds
    time.sleep(5)
    st.rerun()