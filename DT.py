import streamlit as st
import pandas as pd
import numpy as np
import numbers
import datetime
import sqlite3
import os
from datetime import datetime, date
import tkinter as tk

# UI Layout
st.set_page_config(page_title="Excavation Permit System", layout="wide")
st.title("EXCAVATION PERMIT APPLICATION & UTILITY MANAGEMENT SYSTEM")

@st.dialog("Projects Status")
def popup(message, df):
    st.write(message)
    if st.button("show tasks"):
        st.dataframe(df)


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
    FACILITY_CUSTODIAN = st.text_input(label="Facility Custodian")
    PERMIT_APPLICATION_DATE = st.date_input(label="Permit Application Date", value = "today", disabled=False)
    CONTACT = st.text_input(label="Contact Details")
    EXPECTED_START_DATE = st.date_input(label="Expected Start Date")
    EXPECTED_FINISH_DATE = st.date_input(label="Expected Finish Date")
    LOCATION_OF_WORK = st.text_input("Work Location")
    SCOPE_OF_WORK = st.text_input("Work Scope")
    EXCAVATION_DIMENSION = st.text_input("Length Width Depth")
    DEPARTMENT = st.selectbox("Department", ["", "Survey", "Environment", "Safety", "Digital Technology"])
    TYPE_OF_SERVICE_TO_BE_INSTALLED = st.selectbox("Service Type",
                                                   ["", "Electrical Line", "Water Line", "Comm Cable", "Fibre Cable",
                                                    "Sub Station", "Transformer", "Drainage Line", "Structure"])

    st.write(f"Hello {FACILITY_CUSTODIAN}")
    if st.button("submit"):
        if all([FACILITY_CUSTODIAN,
        PERMIT_APPLICATION_DATE,
        CONTACT,
        EXPECTED_START_DATE,
        EXPECTED_FINISH_DATE,
        LOCATION_OF_WORK,
        SCOPE_OF_WORK,
        EXCAVATION_DIMENSION,
        TYPE_OF_SERVICE_TO_BE_INSTALLED]):

            submit_data(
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
            st.success("Request successfully submitted")
        else:
            st.warning("Kindly complete fields")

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
    # st.success("Permit request submitted and pending approval.")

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

    def fetch_utilities():
        conn = sqlite3.connect("UD.db")
        query = """
        SELECT 
            FACILITY_CUSTODIAN, 
            LOCATION_OF_WORK, 
            EXPECTED_FINISH_DATE 
        FROM utilities
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def analyze_deadlines(df):
        today = date.today()
        #df["EXPECTED_FINISH_DATE"] = pd.to_datetime(df["EXPECTED_FINISH_DATE"], errors='coerce').dt.date
        #df = df.dropna(subset=["EXPECTED_FINISH_DATE"])

        results = []
        for _, row in df.iterrows():
            custodian = row["FACILITY_CUSTODIAN"]
            location = row["LOCATION_OF_WORK"]
            deadline = row["EXPECTED_FINISH_DATE"]
            deadline_date = datetime.strptime(deadline, "%Y-%m-%d").date()
            delta_days = (deadline_date - today).days

            if delta_days > 0:
                status = f"{delta_days} days remaining ✅"
            elif delta_days == 0:
                status = "Due today ⚠️"
            else:
                status = f"Overdue by {-delta_days} days ❌"

            results.append({
                "Custodian": custodian,
                "Location": location,
                "Deadline": deadline,
                "Status": status
            })

        return pd.DataFrame(results)

    # Get data and show tracker
    df_utilities = fetch_utilities()
    if not df_utilities.empty:
        tracked_df = analyze_deadlines(df_utilities)
        st.dataframe(tracked_df)
        # Get all due today
        due_today_df = tracked_df[tracked_df["Status"] == "Due today ⚠️"]

        # Get all overdue tasks
        overdue_df = tracked_df[tracked_df["Status"].str.contains("Overdue by")]

        # Combine both
        alert_df = pd.concat([due_today_df, overdue_df])

        # Only show popup if there's something to alert
        if "popup_shown" not in st.session_state:
            st.session_state.popup_shown = False

        if not st.session_state.popup_shown and not alert_df.empty:
            popup("Tasks due for pickup", alert_df)
            st.session_state.popup_shown = True


    else:
        st.info("No data found in the utilities table.")

with tab4:
    st.header("📠 UTILITY DASHBOARD")
    st.markdown("Data visualizations, KPIs, and summaries will be displayed here.")

with tab5:
    st.header("🚨 MONITORING PANEL")
    st.markdown("This panel will be configured to pull sensor data and GIS alerts in real time.")
    st.info("Integration with geospatial alerts, IoT sensors, and vision-based monitoring coming soon.")


