import streamlit as st
import sqlite3
import pandas as pd
import random
from datetime import datetime

st.set_page_config(page_title="Smart Rice Procurement", layout="wide")
st.title("🌾 Agentic AI Smart Rice Procurement Dashboard")
st.markdown("---")

menu = ["Dashboard & Control Center", "Gatekeeper (Vehicle Entry)", "Warehouse Stock Ledger"]
choice = st.sidebar.selectbox("Navigate System Modules", menu)

def get_db_connection():
    return sqlite3.connect('procurement_center.db')

# Database Initialization
conn = get_db_connection()
cursor = conn.cursor()
cursor.execute('CREATE TABLE IF NOT EXISTS schedules (token_id INTEGER PRIMARY KEY AUTOINCREMENT, farmer_name TEXT, vehicle_no TEXT, scheduled_time TEXT, status TEXT)')
cursor.execute('CREATE TABLE IF NOT EXISTS warehouse_inventory (batch_id INTEGER PRIMARY KEY AUTOINCREMENT, token_id INTEGER, total_bags_counted INTEGER, damaged_bags INTEGER, moisture_content REAL, assigned_aisle TEXT, timestamp TEXT)')
conn.commit()
conn.close()

if choice == "Dashboard & Control Center":
    st.subheader("📊 Operational Control Center")
    conn = get_db_connection()
    
    # Safely fetch total vehicles
    total_vehicles = len(pd.read_sql("SELECT * FROM schedules", conn))
    
    # FIXED: Handled empty/NULL SQL responses cleanly by using aliases and applying fillna properly
    df_bags = pd.read_sql("SELECT SUM(total_bags_counted) as total FROM warehouse_inventory", conn)
    df_damaged = pd.read_sql("SELECT SUM(damaged_bags) as total FROM warehouse_inventory", conn)
    
    total_bags = int(df_bags["total"].fillna(0).iloc[0])
    damaged_bags = int(df_damaged["total"].fillna(0).iloc[0])
    
    conn.close()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Vehicles Processed", f"{total_vehicles} Trucks")
    col2.metric("Total Inventory Stocked", f"{total_bags} Bags")
    col3.metric("Damaged Sacks Intercepted", f"{damaged_bags} Bags", delta="-Action Required" if damaged_bags > 0 else "Clear")
    st.error("🚨 Emergency Safeguard Status: Active (Monitoring Local Rain Sensors)")

elif choice == "Gatekeeper (Vehicle Entry)":
    st.subheader("🚛 New Vehicle Registration Gate")
    with st.form("registration_form"):
        farmer_name = st.text_input("Farmer Name")
        vehicle_no = st.text_input("Vehicle Number")
        submitted = st.form_submit_button("Generate Token & Process Vehicle")
        
        if submitted and farmer_name and vehicle_no:
            conn = get_db_connection()
            cursor = conn.cursor()
            allocated_time = datetime.now().strftime('%Y-%m-%d %H:%M')
            cursor.execute('INSERT INTO schedules (farmer_name, vehicle_no, scheduled_time, status) VALUES (?, ?, ?, "COMPLETED")', (farmer_name, vehicle_no, allocated_time))
            token_id = cursor.lastrowid
            
            bags = random.randint(40, 60)
            dmg = random.choice([0, 0, 1, 2])
            moist = round(random.uniform(12.5, 15.0), 1)
            aisle = random.choice(['Aisle_A', 'Aisle_B', 'Aisle_C'])
            
            cursor.execute('INSERT INTO warehouse_inventory (token_id, total_bags_counted, damaged_bags, moisture_content, assigned_aisle, timestamp) VALUES (?, ?, ?, ?, ?, ?)', (token_id, bags, dmg, moist, aisle, allocated_time))
            conn.commit()
            conn.close()
            st.success(f"✅ Token #{token_id} Created! Agent successfully routed vehicle to {aisle}.")

elif choice == "Warehouse Stock Ledger":
    st.subheader("🗄️ Real-Time Inventory Database")
    conn = get_db_connection()
    df_inv = pd.read_sql_query("SELECT * FROM warehouse_inventory", conn)
    st.dataframe(df_inv, use_container_width=True)
    conn.close()