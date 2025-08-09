import streamlit as st
import sqlite3
import pandas as pd
import datetime

# Database connection
conn = sqlite3.connect('utility_monitoring.db', check_same_thread=False)
cursor = conn.cursor()

# Create tables if not exist
cursor.execute('''CREATE TABLE IF NOT EXISTS excavation_permits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    requester_name TEXT,
    department TEXT,
    location TEXT,
    purpose TEXT,
    start_date DATE,
    end_date DATE,
    status TEXT DEFAULT 'Pending'
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS utilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    location TEXT,
    custodian TEXT,
    description TEXT,
    last_updated DATE
)''')

# UI Layout
st.set_page_config(page_title="Excavation Permit System", layout="wide")
st.title("Smart Excavation Permit Application System")

# Tabs
tabs = st.tabs(["Permit Request", "Utility Database", "Deadline Tracker", "Monitoring Panel"])

# Tab 1: Permit Request
with tabs[0]:
    st.subheader("📝 Permit Request Form")
    with st.form("permit_form"):
        requester_name = st.text_input("Requester Name")
        department = st.selectbox("Department", ["Survey", "Environment", "Safety", "Digital Technology"])
        location = st.text_area("Excavation Location")
        purpose = st.text_area("Purpose of Excavation")
        start_date = st.date_input("Start Date", datetime.date.today())
        end_date = st.date_input("End Date", datetime.date.today())
        submitted = st.form_submit_button("Submit Request")

        if submitted:
            cursor.execute('''INSERT INTO excavation_permits (requester_name, department, location, purpose, start_date, end_date) 
                              VALUES (?, ?, ?, ?, ?, ?)''',
                              (requester_name, department, location, purpose, start_date, end_date))
            conn.commit()
            st.success("Permit request submitted and pending approval.")

# Tab 2: Utility Database
with tabs[1]:
    st.subheader("📡 Utility Information")
    utility_df = pd.read_sql_query("SELECT * FROM utilities", conn)
    st.dataframe(utility_df)

# Tab 3: Deadline Tracker
with tabs[2]:
    st.subheader("⏳ Deadline Tracker")
    today = datetime.date.today()
    deadline_df = pd.read_sql_query("SELECT requester_name, location, end_date FROM excavation_permits", conn)
    deadline_df['end_date'] = pd.to_datetime(deadline_df['end_date'])
    deadline_df['days_remaining'] = (deadline_df['end_date'] - pd.Timestamp(today)).dt.days
    st.dataframe(deadline_df.sort_values(by="days_remaining"))

# Tab 4: Monitoring Panel
with tabs[3]:
    st.subheader("🚨 Monitoring Panel")
    st.markdown("This panel will be configured to pull sensor data and GIS alerts in real time.")
    st.info("Integration with geospatial alerts, IoT sensors, and vision-based monitoring coming soon.")
