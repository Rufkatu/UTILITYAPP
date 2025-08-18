from random import choice

import streamlit as st
import pandas as pd
import datetime
import sqlite3
import os
from datetime import datetime, date
import geopandas as gpd
import folium
from streamlit_folium import st_folium
from glob import glob

from pandas import wide_to_long

# UI Layout
st.set_page_config(page_title="Excavation Permit System", layout="wide", page_icon="Icon.jpg")
col1, col2, col3 = st.columns(3)
with col2:
    st.image("Icon.jpg", width=350)

st.title("ANGLOGOLD ASHANTI OBUASI MINE")
st.subheader("EXCAVATION PERMIT APPLICATION & UTILITY MANAGEMENT SYSTEM")
# st.markdown("<h1 style = 'text-align: center; 'My page Title</h1", unsafe_allow_html=True)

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
    TYPE_OF_SERVICE_TO_BE_INSTALLED TEXT
    WORK_ORDER_NUMBER TEXT)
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
        WORK_ORDER_NUMBER,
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
        WORK_ORDER_NUMBER)
        VALUES(?,?,?,?,?,?,?,?,?,?)
    """, (FACILITY_CUSTODIAN,
          PERMIT_APPLICATION_DATE,
          CONTACT,
          EXPECTED_START_DATE,
          EXPECTED_FINISH_DATE,
          LOCATION_OF_WORK,
          SCOPE_OF_WORK,
          EXCAVATION_DIMENSION,
          TYPE_OF_SERVICE_TO_BE_INSTALLED,
          WORK_ORDER_NUMBER))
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
                                                    "Sub Station", "Transformer", "Drainage Line", "Structure", "Air"])
    WORK_ORDER_NUMBER = st.text_input(label="Work Order Number")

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
        TYPE_OF_SERVICE_TO_BE_INSTALLED,
        WORK_ORDER_NUMBER]):

            submit_data(
                FACILITY_CUSTODIAN,
                PERMIT_APPLICATION_DATE,
                CONTACT,
                EXPECTED_START_DATE,
                EXPECTED_FINISH_DATE,
                LOCATION_OF_WORK,
                SCOPE_OF_WORK,
                EXCAVATION_DIMENSION,
                TYPE_OF_SERVICE_TO_BE_INSTALLED,
                WORK_ORDER_NUMBER
            )
            st.success("Request successfully submitted")
        else:
            st.warning("Kindly complete all fields")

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

    st.subheader("DEPARTMENTAL AUTHORIZATIONS")

    st.subheader("Environmental Approval 🏝👍 & Comment 💬")
    st.text_input("Area to be cleared (ha or m2)")
    st.text_input("Is cleaning of the land required ?")
    choice = st.radio("Select an option (land cleaning)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text("Area of Excavation on the AngloGold Ashanti Lease ?")
    choice = st.radio("Select an option (environmental)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text_input("Environmental Officer's Comments")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Environmental Officer")

    with col2:
        signature = st.text_input("Environmental Officer's signature")

    st.subheader("Electrical Approval ⚡👍 & Comment 💬")
    st.text("Have any power cable been identified ?")
    choice = st.radio("Select an option (electrical)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text("NOTE: The electrical supervisor must ensure the mandatory use of a buried utility detector before authorization for excavation to commence.")
    st.text_input("Electrical Supervisor's comment")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Electrical Supervisor")

    with col2:
        signature = st.text_input("Electrical Supervisor's signature")

    st.subheader("Mechanical Approval 🛠👍 & Comment 💬")
    st.text_input("Have there been any piping identified at the area ?")
    choice = st.radio("Select an option (piping)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text_input("Structures or foundations may be affected ?")
    choice = st.radio("Select an option (existing structures)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text_input("Insert Comments:")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Mechanical engineer")

    with col2:
        signature = st.text_input("Mechanical engineer's signature")

    st.subheader("Digital Technology Approval 💻👍 & Comment 💬")
    st.text_input("Have there been any communication cable found ?")
    choice = st.radio("Select an option (comm cable)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text_input("Input Comments:")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of IT Person")

    with col2:
        signature = st.text_input("IT Person's signature")

    st.subheader("Survey Approval 🎯👍 and Comment 💬")
    choice = st.radio("Select an option (underground services)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")
    choice = st.radio("Select an option (drawing update)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")
    choice = st.radio("Select an option (survey before backfill)", ("Yes", "No"))
    if choice == "Yes":
        st.write("You chose Yes ✅")
    else:
        st.write("You chose No ❌")

    st.text_input("Put in Comments:")

    st.text("I authorize the work defined in the scope to commence")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Authorizing Surveyor")

    with col2:
        signature = st.text_input("Authorizing Surveyor's signature")

    st.subheader("Acceptance 🟢✔")
    st.text("I have read, understood, and will ensure compliance with the scope and conditions of this permit including verifying the work precautions."
            "NOTE: Backfilling of the excavation should be done only once the survey department has surveyed the Excavation and signed off on the permit.")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Permit Acceptor")

    with col2:
        signature = st.text_input("Permit Acceptor's signature")

    st.subheader("Completion ✅ / Cancellation ❌")
    st.text("All persons have left the excavation site, the scope of work has been completed and all equipment has been  removed and the permit is closed.")
    st.text_input("Facility/Area Custodian (Name) & Signature")

    st.text("I have surveyed the excavation site and approved for backfill to commence")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Facility/Area Custodian")

    with col2:
        signature = st.text_input("Facility/Area Custodian's signature")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name of Closing Surveyor")

    with col2:
        signature = st.text_input("Closing Surveyor's signature")

    st.write(f"Name: {name}")
    st.write(f"Signature: {signature}")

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
            SCOPE_OF_WORK, 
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
            work_scope = row["SCOPE_OF_WORK"]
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
    kml_files = glob(os.path.join(UPLOAD_FOLDER, "*.kml"))
    kml_file = sorted(kml_files, key=os.path.getmtime)[-1]
    Visuals = gpd.read_file(kml_file)
    st.dataframe(Visuals)
    M = folium.Map(location=[Visuals.geometry.centroid.y.mean(), Visuals.geometry.centroid.x.mean()], zoom_start=15)
    folium.GeoJson(Visuals, name="Reader", tooltip="excavation", popup=folium.GeoJsonPopup(["Name"])).add_to(M)
    folium.LayerControl().add_to(M)
    st_folium(M, use_container_width=True)

with tab5:
    st.header("🚨 MONITORING PANEL")
    st.markdown("This panel will be configured to pull sensor data and GIS alerts in real time.")
    st.info("Integration with geospatial alerts, IoT sensors, and vision-based monitoring coming soon.")
