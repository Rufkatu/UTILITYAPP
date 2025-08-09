import streamlit as st
import pandas as pd
import datetime
import sqlite3
import os

# Setup
st.set_page_config(page_title="Excavation Permit System", layout="wide")
st.title("Smart Excavation Permit Application System")

DB_NAME = "UD.db"
UPLOAD_FOLDER = "UTILITIES_FOLDER"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Create table with UNIQUE constraint
with sqlite3.connect(DB_NAME) as conn:
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilities(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            FACILITY_CUSTODIAN TEXT,
            PERMIT_APPLICATION_DATE DATE,
            CONTACT TEXT,
            EXPECTED_START_DATE DATE,
            EXPECTED_FINISH_DATE DATE,
            LOCATION_OF_WORK TEXT,
            SCOPE_OF_WORK TEXT,
            EXCAVATION_DIMENSION TEXT,
            TYPE_OF_SERVICE_TO_BE_INSTALLED TEXT,
            UNIQUE(FACILITY_CUSTODIAN, PERMIT_APPLICATION_DATE, LOCATION_OF_WORK)
        )
    """)
    conn.commit()

# Function to submit data
def submit_data(name, permit_date, contact, start_date, finish_date, location, scope, dimension, service):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        # Check for duplicate
        cursor.execute("""
            SELECT COUNT(*) FROM utilities
            WHERE FACILITY_CUSTODIAN = ? AND PERMIT_APPLICATION_DATE = ? AND LOCATION_OF_WORK = ?
        """, (name, permit_date, location))
        if cursor.fetchone()[0] > 0:
            return False  # Duplicate exists
        cursor.execute("""
            INSERT INTO utilities (
                FACILITY_CUSTODIAN, PERMIT_APPLICATION_DATE, CONTACT,
                EXPECTED_START_DATE, EXPECTED_FINISH_DATE,
                LOCATION_OF_WORK, SCOPE_OF_WORK, EXCAVATION_DIMENSION,
                TYPE_OF_SERVICE_TO_BE_INSTALLED
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, permit_date, contact, start_date, finish_date, location, scope, dimension, service))
        conn.commit()
        return True

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📝 Permit Request Form",
    "📡 Utility Information (DATABASE)",
    "⏳ Deadline Tracker",
    "🚨 Monitoring Panel",
    "📠 Utility Dashboard"
])

# --- Tab 1: Form ---
with tab1:
    st.header("📝 PERMIT REQUEST FORM")
    name = st.text_input("Facility Custodian Name")
    permit_date = st.date_input("Permit Application Date")
    contact = st.text_input("Contact")
    start_date = st.date_input("Expected Start Date")
    finish_date = st.date_input("Expected Finish Date")
    location = st.text_input("Location of Work")
    scope = st.text_input("Scope of Work")
    dimension = st.text_input("Excavation Dimension (L x W x D)")
    dept = st.selectbox("Department", ["Survey", "Environment", "Safety", "Digital Technology"])
    service = st.selectbox("Service Type", [
        "Electrical Line", "Water Line", "Comm Cable", "Fibre Cable",
        "Sub Station", "Transformer", "Drainage Line", "Structure"
    ])
    st.write(f"Hello {name}")

    if st.button("Submit"):
        if name and contact and location:
            success = submit_data(name, permit_date, contact, start_date, finish_date, location, scope, dimension, service)
            if success:
                st.success("Permit request submitted successfully.")
            else:
                st.warning("This request already exists in the system.")
        else:
            st.error("Please fill in all required fields.")

    # File upload
    img_file = st.file_uploader("Upload location image", type=["pdf", "jpeg", "png"])
    kml_file = st.file_uploader("Upload Google Earth file", type=["kml", "kmz"])

    for f in [img_file, kml_file]:
        if f:
            path = os.path.join(UPLOAD_FOLDER, f.name)
            with open(path, "wb") as file:
                file.write(f.getbuffer())
            st.success(f"{f.name} uploaded successfully.")

    st.text_input("Submit Work Email")

# --- Tab 2: Database View ---
with tab2:
    st.header("📡 UTILITY INFORMATION (DATABASE)")
    with sqlite3.connect(DB_NAME) as conn:
        df = pd.read_sql_query("SELECT * FROM utilities", conn)
    st.dataframe(df, use_container_width=True)
    st.markdown(f"**Total entries:** {len(df)}")

# --- Tab 3: Deadline Tracker ---
with tab3:
    st.header("⏳ DEADLINE TRACKER")
    with sqlite3.connect(DB_NAME) as conn:
        df = pd.read_sql_query("SELECT FACILITY_CUSTODIAN, LOCATION_OF_WORK, EXPECTED_FINISH_DATE FROM utilities", conn)

    if not df.empty:
        df["EXPECTED_FINISH_DATE"] = pd.to_datetime(df["EXPECTED_FINISH_DATE"])
        df["Days Remaining"] = (df["EXPECTED_FINISH_DATE"] - pd.Timestamp.today()).dt.days
        df = df.sort_values(by="Days Remaining")
        st.dataframe(df)
    else:
        st.info("No permits submitted yet.")

# --- Tab 4: Monitoring Panel ---
with tab4:
    st.header("🚨 MONITORING PANEL")
    st.markdown("This panel will be configured to pull sensor data and GIS alerts in real time.")
    st.info("Integration with geospatial alerts, IoT sensors, and vision-based monitoring coming soon.")

# --- Tab 5: Dashboard Placeholder ---
with tab5:
    st.header("📠 UTILITY DASHBOARD")
    st.markdown("Data visualizations, KPIs, and summaries will be displayed here.")