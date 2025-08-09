import streamlit as st
import sqlite3
import pandas as pd
import datetime
import geopandas as gpd
from shapely.geometry import Point, Polygon

st.set_page_config(layout="wide")
st.title("Smart Excavation Permit Application System")

# Database setup
conn = sqlite3.connect("utilities_permit.db", check_same_thread=False)
cursor = conn.cursor()

# Create necessary tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS excavation_permits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    applicant_name TEXT,
    project_name TEXT,
    start_date TEXT,
    end_date TEXT,
    excavation_area TEXT,
    depth REAL,
    status TEXT DEFAULT 'Pending'
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS utilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    type TEXT,
    depth REAL,
    condition TEXT,
    location TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS deadlines (
    permit_id INTEGER,
    deadline TEXT,
    FOREIGN KEY(permit_id) REFERENCES excavation_permits(id)
)
''')

# Tabs Layout
tab1, tab2, tab3, tab4 = st.tabs(["📝 Permit Request", "📊 Utility Database", "⏳ Deadline Tracker", "🛡️ Monitoring Panel"])

# Tab 1: Permit Request
with tab1:
    st.subheader("Submit Excavation Permit Request")
    with st.form("permit_form"):
        applicant_name = st.text_input("Applicant Name")
        project_name = st.text_input("Project Name")
        start_date = st.date_input("Start Date")
        end_date = st.date_input("End Date")
        depth = st.number_input("Excavation Depth (meters)", min_value=0.0)
        excavation_area = st.text_area("Excavation Area Coordinates (WKT Polygon)")
        submitted = st.form_submit_button("Submit Request")

        if submitted:
            cursor.execute("INSERT INTO excavation_permits (applicant_name, project_name, start_date, end_date, excavation_area, depth) VALUES (?, ?, ?, ?, ?, ?)",
                           (applicant_name, project_name, start_date.isoformat(), end_date.isoformat(), excavation_area, depth))
            conn.commit()
            st.success("Permit request submitted successfully!")

# Tab 2: Utility Database
with tab2:
    st.subheader("Utility Infrastructure Viewer")
    if st.button("Load Utility Data"):
        utilities = pd.read_sql("SELECT * FROM utilities", conn)
        st.dataframe(utilities)

# Tab 3: Deadline Tracker
with tab3:
    st.subheader("Permit Deadline Tracker")
    permits = pd.read_sql("SELECT * FROM excavation_permits", conn)
    today = datetime.date.today()
    permits['Days_Left'] = pd.to_datetime(permits['end_date']).dt.date - today
    st.dataframe(permits[['id', 'project_name', 'end_date', 'Days_Left', 'status']])

# Tab 4: Monitoring Panel
with tab4:
    st.subheader("Live Monitoring and Alert Dashboard")
    st.markdown("This section will display real-time sensor and computer vision alerts.")
    st.info("⚠️ Monitoring integration in progress — future implementation includes sensor feeds, object detection alerts, and geospatial validation.")
    st.map(pd.DataFrame({"lat": [5.55], "lon": [-0.21]}))  # Sample map
