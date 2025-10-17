from lab_inventory_db import (
    init_db,
    add_equipment,
    get_equipment,
    update_status,
    delete_equipment,
    renumber_ids,
    log_action,
    get_history,
    log_lab_usage,
    get_lab_usage_history,
    update_lab_usage,
    delete_lab_usage 
)

import streamlit as st
import pandas as pd
import json
from datetime import date
import os

# ----- Login Section -----
def login():
    st.sidebar.header("\U0001F512 Login")
    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")

    with open("users.json", "r") as f:
        users = json.load(f)

    if st.sidebar.button("Login"):
        if username in users and users[username] == password:
            st.session_state["logged_in"] = True
            st.session_state["user"] = username
        else:
            st.sidebar.error("Invalid credentials.")

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    login()

# ----- App Setup -----
st.set_page_config(page_title="\U0001F52C Lab Inventory", layout="wide")
st.title("\U0001F52C Science Laboratory Inventory System")

st.image("amparo_logo.png", width=100)
st.markdown("""
    <style>
        .main { background-color: #f0f2f6; }
    </style>
""", unsafe_allow_html=True)

init_db()

# ----- Tabs -----
tab1, tab2, tab3, tab4 = st.tabs([
    "\U0001F4CB Inventory", 
    "\U0001F553 History Log", 
    "\U0001F4DD Lab Usage Log", 
    "\U0001F4AC Feedback"])

# ----- Inventory Tab -----
with tab1:
    st.sidebar.header("🔍 Filter")
    category_filter = st.sidebar.text_input("Category")
    status_filter = st.sidebar.selectbox("Status", ["", "Available", "In Use", "Under Repair"])
    condition_filter = st.sidebar.selectbox("Condition", ["", "Good", "Fair", "Poor"])

    equipment = get_equipment()
    df = pd.DataFrame(equipment, columns=[
        "ID", "Name", "Category", "Quantity", "Condition",
        "Status", "Last Inspected", "Image"
    ])
    df["Status"] = pd.Categorical(df["Status"],
                                  categories=["Available", "In Use", "Under Repair"],
                                  ordered=True)
    df = df.sort_values(by=["Status", "Name"])

    if category_filter:
        df = df[df["Category"].str.contains(category_filter, case=False)]
    if status_filter:
        df = df[df["Status"] == status_filter]
    if condition_filter:
        df = df[df["Condition"] == condition_filter]

    st.subheader("📋 Equipment Inventory")

    # Loop for visual inventory display with images
    for _, row in df.iterrows():
        cols = st.columns([1, 2, 2, 1, 1, 1, 2, 2])
        cols[0].markdown(f"**ID:** {row['ID']}")
        cols[1].markdown(f"**Name:** {row['Name']}")
        cols[2].markdown(f"**Category:** {row['Category']}")
        cols[3].markdown(f"**Qty:** {row['Quantity']}")
        cols[4].markdown(f"**Condition:** {row['Condition']}")
        cols[5].markdown(f"**Status:** {row['Status']}")
        cols[6].markdown(f"**Last Inspected:** {row['Last Inspected']}")

        if row["Image"] and os.path.exists(row["Image"]):
            cols[7].image(row["Image"], width=80)
        else:
            cols[7].text("No image")
        st.markdown("---")

    # Forms shown only once, after inventory list
    if st.session_state.get("logged_in", False):
        st.subheader("➕ Add New Equipment")
        with st.form("add_form"):
            name = st.text_input("Name")
            category = st.text_input("Category")
            quantity = st.number_input("Quantity", min_value=1)
            condition = st.selectbox("Condition", ["Good", "Fair", "Poor"])
            status = st.selectbox("Status", ["Available", "In Use", "Under Repair"])
            last_inspected = st.date_input("Last Inspected", date.today())
            uploaded_image = st.file_uploader("Upload Image (optional)",
                                              type=["png", "jpg", "jpeg"])
            submitted = st.form_submit_button("Add Equipment")

            image_path = ""
            if uploaded_image is not None:
                if not os.path.exists("uploaded_images"):
                    os.makedirs("uploaded_images")
                image_path = os.path.join("uploaded_images", uploaded_image.name)
                with open(image_path, "wb") as f:
                    f.write(uploaded_image.getbuffer())

            if submitted:
                add_equipment(name, category, quantity, condition, status,
                              last_inspected, image_path)
                renumber_ids()
                log_action(st.session_state["user"], "Add",
                           f"{name} ({quantity} pcs)")
                st.success(f"{name} added!")
                st.rerun()

        st.subheader("✏️ Update or Delete Equipment")
        selected_id = st.number_input("Enter ID to Edit/Delete", min_value=1, step=1)

        with st.form("update_form"):
            new_status = st.selectbox("New Status",
                                      ["Available", "In Use", "Under Repair"])
            updated = st.form_submit_button("Update Status")

            if updated:
                update_status(selected_id, new_status)
                log_action(st.session_state["user"], "Update",
                           f"Set status of ID {selected_id} to {new_status}")
                st.success(f"Equipment ID {selected_id} status updated to {new_status}")
                st.rerun()

        if st.button("Delete"):
            delete_equipment(selected_id)
            renumber_ids()
            log_action(st.session_state["user"], "Delete",
                       f"Equipment ID {selected_id}")
            st.warning(f"Equipment with ID {selected_id} deleted.")
            st.rerun()
    else:
        st.info("🔒 Login to add, edit, or delete equipment.")

# ----- History Log Tab -----
with tab2:
    st.subheader("\U0001F553 Action History")
    history = get_history()
    df_hist = pd.DataFrame(history, columns=["User", "Action", "Details", "Timestamp"])
    st.dataframe(df_hist, use_container_width=True)

# ----- Lab Usage Log Tab -----
with tab3:
    st.subheader("🧪 Science Lab Usage Log")

    usage_history = get_lab_usage_history()

    # === Unified Add / Update / Delete Form ===
    st.markdown("### ✏️ Manage Lab Usage Entries")
    with st.form("usage_management_form"):
        action = st.radio("Select Action", ["Add New Entry", "Update Existing Entry", "Delete Entry"])

        entry_id = None
        if action in ["Update Existing Entry", "Delete Entry"]:
            entry_id = st.number_input("Entry ID", min_value=1, step=1)

        if action != "Delete Entry":
            grade = st.selectbox("Grade", ["11", "12"])
            section = st.text_input("Section")
            teacher = st.text_input("Teacher Name")
            date_used = st.date_input("Date Used")
            borrowed = st.checkbox("Borrowed", value=True)
            returned = st.checkbox("Returned", value=False)

        submitted = st.form_submit_button("Submit")

        if submitted:
            if action == "Add New Entry":
                log_lab_usage(
                    st.session_state["user"],
                    grade,
                    section,
                    teacher,
                    date_used,
                    borrowed=borrowed,
                    returned=returned
                )
                st.success("✅ New lab usage entry added!")

            elif action == "Update Existing Entry":
                update_lab_usage(
                    entry_id,
                    grade,
                    section,
                    teacher,
                    date_used,
                    borrowed=borrowed,
                    returned=returned
                )
                st.success(f"✅ Entry ID {entry_id} updated successfully!")

            elif action == "Delete Entry":
                delete_lab_usage(entry_id)
                st.warning(f"🗑️ Entry ID {entry_id} deleted successfully!")

            st.rerun()

    st.markdown("---")

    # === Display Usage History ===
    st.markdown("### 📚 Lab Usage History")
    if usage_history:
        df_usage = pd.DataFrame(
            usage_history,
            columns=["ID", "User", "Grade", "Section", "Teacher", "Date Used", "Borrowed", "Returned", "Timestamp"]
        )
        st.dataframe(df_usage, use_container_width=True)
    else:
        st.info("No lab usage history found.")

# ----- Feedback Tab -----
with tab4:
    st.subheader("\U0001F4AC Feedback and Comments")

    with st.form("feedback_form"):
        sender = st.text_input("Your Name (optional)")
        message = st.text_area("Message or Comment")
        submit_feedback = st.form_submit_button("Submit Feedback")

        if submit_feedback:
            log_action(sender or "Anonymous", "Feedback", message)
            st.success("Thank you for your feedback!")

    st.markdown("📧 Or email us directly: [ralsdiemanrybcarta@gmail.com](mailto:ralsdiemanrybcarta@gmail.com)")
