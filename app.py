import streamlit as st
import pandas as pd
import numpy as np
import numbers
import datetime
import sqlite3
import os

# UI Layout
st.set_page_config(page_title="Excavation Permit System", layout="wide")
st.title("Excavation Permit Application & Utility Management System")

UTILITIES = sqlite3.connect("UD.db")
CURSOR = UTILITIES.cursor()
CURSOR.execute("""
    CREATE TABLE IF NOT EXISTS utilities(
    FACILITY_CUSTODIAN TEXT,
    PERMIT_APPLICATION_DATE DATE,
    CONTACT TEXT,
    EXPECTED_START_DATE,
    EXPECTED_FINISH_DATE,
    LOCATION_OF_WORK TEXT,
    SCOPE_OF_WORK TEXT,
    EXCAVATION_DIMENSION INTEGER,
    TYPE_OF_SERVICE_TO_BE_INSTALLED TEXT)
""")

UTILITIES.commit()

def submit_data(
        FACILITY_CUSTODIAN,
        PERMIT_APPLICATION_DATE,
        CONTACT,
        EXPECTED_START_DATE,
        EXPECTED_FINISH_DATE,
        LOCATION_OF_WORK,
        SCOPE_OF_WORK,
        EXCAVATION_DIMENSION,
        TYPE_OF_SERVICE_TO_BE_INSTALLED,
):
    UTILITIES = sqlite3.connect("UD.db")
    CURSOR = UTILITIES.cursor()
    CURSOR.execute("""
    INSERT OR IGNORE INTO utilities(
        FACILITY_CUSTODIAN, 
        PERMIT_APPLICATION_DATE, 
        CONTACT, 
        EXPECTED_START_DATE,
        EXPECTED_FINISH_DATE,
        LOCATION_OF_WORK,
        SCOPE_OF_WORK,
        EXCAVATION_DIMENSION,
        TYPE_OF_SERVICE_TO_BE_INSTALLED
        )
        VALUES(?,?,?,?,?,?,?,?,?)
    """, (FACILITY_CUSTODIAN,
          PERMIT_APPLICATION_DATE,
          CONTACT,
          EXPECTED_START_DATE,
          EXPECTED_FINISH_DATE,
          LOCATION_OF_WORK,
          SCOPE_OF_WORK,
          EXCAVATION_DIMENSION,
          TYPE_OF_SERVICE_TO_BE_INSTALLED))
    UTILITIES.commit()


UPLOAD_FOLDER = "UTILITIES FOLDER"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📝 PERMIT REQUEST FORM & 🔍 AUTHORIZATIONS", "📡 UTILITY INFORMATION (DATABASE)", "⏳ DEADLINE TRACKER",
     "📠 UTILITY DASHBOARD", "🚨 MONITORING PANEL"])

with tab1:
    st.header("📝 PERMIT REQUEST FORM & 🔍 AUTHORIZATIONS")
    FACILITY_CUSTODIAN = st.text_input(label="Name")
    PERMIT_APPLICATION_DATE = st.date_input(label="Date")
    CONTACT = st.text_input(label="contact_details")
    EXPECTED_START_DATE = st.text_input(label="expected_start_date")
    EXPECTED_FINISH_DATE = st.text_input(label="application_date")
    LOCATION_OF_WORK = st.text_input("work_location")
    SCOPE_OF_WORK = st.text_input("work_scope")
    EXCAVATION_DIMENSION = st.text_input("Length_Width_Depth")
    DEPARTMENT = st.selectbox("Department", ["Survey", "Environment", "Safety", "Digital Technology"])
    TYPE_OF_SERVICE_TO_BE_INSTALLED = st.selectbox("Service Type",
                                                   ["Electrical Line", "Water Line", "Comm Cable", "Fibre Cable",
                                                    "Sub Station", "Transformer", "Drainage Line", "Structure"])

    st.write(f"Hello {FACILITY_CUSTODIAN}")

    st.button(label="Submit", on_click=submit_data(
        FACILITY_CUSTODIAN,
        PERMIT_APPLICATION_DATE,
        CONTACT,
        EXPECTED_START_DATE,
        EXPECTED_FINISH_DATE,
        LOCATION_OF_WORK,
        SCOPE_OF_WORK,
        EXCAVATION_DIMENSION,
        TYPE_OF_SERVICE_TO_BE_INSTALLED
    ))

    Uploaded_image = st.file_uploader(label="Upload location Image", type=["PDF", "JPEG", "PNG"])
    Uploaded_file = st.file_uploader(label="Upload google earth file", type=[".kml", ".kmz"])

    if Uploaded_image is not None:
        # To read file as bytes
        bytes_data = Uploaded_image.getvalue()
        FILE_PATH = os.path.join(UPLOAD_FOLDER, Uploaded_image.name)
        with open(FILE_PATH, "wb") as file:
            file.write(bytes_data)

    if Uploaded_file is not None:
        bytes_data = Uploaded_file.getvalue()
        FILE_PATH = os.path.join(UPLOAD_FOLDER, Uploaded_file.name)
        with open(FILE_PATH, "wb") as file:
            file.write(bytes_data)

    st.text_input(label="Submit Work Email")

    UTILITIES.commit()
    st.success("Permit request submitted and pending approval.")

with tab2:
    st.header("📡 UTILITY INFORMATION (DATABASE)")
    UTILITIES = sqlite3.connect("UD.db")
    CURSOR = UTILITIES.cursor()

    # Use read_sql_query instead of read_sql_table
    query = "SELECT * FROM utilities"
    Table = pd.read_sql_query(query, UTILITIES)

    # Display in Streamlit
    st.dataframe(Table)

with tab3:
    st.header("⏳ DEADLINE TRACKER")
    today = datetime.date.today()
    deadline_df = pd.read_sql_query("SELECT * FROM utilities", UTILITIES)
    deadline_df['EXPECTED_FINISH_DATE'] = pd.to_datetime(deadline_df['EXPECTED_FINISH_DATE'])
    deadline_df['days_remaining'] = (deadline_df['EXPECTED_FINISH_DATE'] - pd.Timestamp(today)).dt.days
    st.dataframe(deadline_df.sort_values(by="days_remaining"))

with tab4:
    st.header("📠 UTILITY DASHBOARD")
    st.markdown("Data visualizations, KPIs, and summaries will be displayed here.")

with tab5:
    st.header("🚨 MONITORING PANEL")
    st.markdown("This panel will be configured to pull sensor data and GIS alerts in real time.")
    st.info("Integration with geospatial alerts, IoT sensors, and vision-based monitoring coming soon.")
