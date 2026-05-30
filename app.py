
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# Database Connection
conn = sqlite3.connect("health.db", check_same_thread=False)
cursor = conn.cursor()

# Create Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
""")

conn.commit()

# AI Prediction Function
def predict_health(glucose, haemoglobin, cholesterol):

    if glucose > 140:
        return "Possible Diabetes Risk"

    elif haemoglobin < 12:
        return "Possible Anemia Risk"

    elif cholesterol > 240:
        return "Possible Heart Disease Risk"

    else:
        return "Healthy"

# Title
st.title("Health Prediction Application")

# Form
with st.form("patient_form"):

    fullname = st.text_input("Full Name")

    dob = st.date_input("Date of Birth")

    email = st.text_input("Email Address")

    glucose = st.number_input("Glucose")

    haemoglobin = st.number_input("Haemoglobin")

    cholesterol = st.number_input("Cholesterol")

    submit = st.form_submit_button("Save Patient")

# Save Data
if submit:

    if "@" not in email:
        st.error("Invalid Email")

    elif dob > date.today():
        st.error("Future date not allowed")

    else:

        remarks = predict_health(glucose, haemoglobin, cholesterol)

        cursor.execute("""
        INSERT INTO patients
        (fullname, dob, email, glucose, haemoglobin, cholesterol, remarks)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (fullname, str(dob), email, glucose, haemoglobin, cholesterol, remarks))

        conn.commit()

        st.success("Patient Saved Successfully")

# Display Records
st.subheader("Patient Records")

df = pd.read_sql_query("SELECT * FROM patients", conn)

st.dataframe(df)

# Update Patient
st.subheader("Update Patient")

update_id = st.number_input("Enter Patient ID to Update", step=1)

new_name = st.text_input("New Full Name")

new_email = st.text_input("New Email")

new_glucose = st.number_input("New Glucose")

new_haemoglobin = st.number_input("New Haemoglobin")

new_cholesterol = st.number_input("New Cholesterol")

if st.button("Update Patient"):

    new_remarks = predict_health(
        new_glucose,
        new_haemoglobin,
        new_cholesterol
    )

    cursor.execute("""
    UPDATE patients
    SET fullname=?,
        email=?,
        glucose=?,
        haemoglobin=?,
        cholesterol=?,
        remarks=?
    WHERE id=?
    """,
    (
        new_name,
        new_email,
        new_glucose,
        new_haemoglobin,
        new_cholesterol,
        new_remarks,
        update_id
    ))

    conn.commit()

    st.success("Patient Updated Successfully")

# Delete Feature
st.subheader("Delete Patient")

delete_id = st.number_input("Enter Patient ID to Delete", step=1)

if st.button("Delete"):

    cursor.execute(
        "DELETE FROM patients WHERE id=?",
        (delete_id,)
    )

    conn.commit()

    st.success("Patient Deleted Successfully")
