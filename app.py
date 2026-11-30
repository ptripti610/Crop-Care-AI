
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import re
import json
from PIL import Image

from yield_prediction import predict_yield
from fertilizer import fertilizer_plan
from disease_detection import inspect_leaf

from database import (
    save_record,
    get_all_history,
    get_total_records,
    delete_all_history,
    delete_record
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Crop Care AI",
    page_icon="🌱",
    layout="wide"
)


# ==========================================
# WHITE AND GREEN DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F9F5 !important;
    color: #222222 !important;
}

header[data-testid="stHeader"] {
    background-color: #F5F9F5 !important;
}

h1, h2, h3, h4 {
    color: #236B3B !important;
}

p, label, span, div {
    color: inherit;
}

div[data-testid="stTextInput"] label,
div[data-testid="stNumberInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stFileUploader"] label {
    color: #222222 !important;
    font-weight: 600 !important;
}

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #222222 !important;
    -webkit-text-fill-color: #222222 !important;
    border: 1px solid #B7CFBC !important;
    border-radius: 8px !important;
    color-scheme: light !important;
}

div[data-testid="stTextInput"] input::placeholder {
    color: #777777 !important;
    -webkit-text-fill-color: #777777 !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #222222 !important;
    border-color: #B7CFBC !important;
}

.stButton > button {
    background-color: #278347 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    min-height: 42px;
}

.stButton > button p {
    color: #FFFFFF !important;
}

.stButton > button:hover {
    background-color: #1D6635 !important;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCEBDD !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricValue"] {
    color: #222222 !important;
}

section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
}

div[data-testid="stForm"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCEBDD !important;
    border-radius: 12px !important;
    padding: 18px !important;
}

div[data-testid="stFileUploader"] {
    background-color: #FFFFFF !important;
}

hr {
    border-color: #DCEBDD !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# USER DATABASE
# ==========================================

AUTH_DB = "users.db"


def create_user_table():
    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()


def register_user(username, email, password):
    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username = ? OR email = ?",
        (username, email)
    )

    if cursor.fetchone():
        conn.close()
        return False, "Username or email already exists."

    salt = secrets.token_hex(16)
    hashed_password = hash_password(password, salt)

    try:
        cursor.execute("""
            INSERT INTO users (username, email, password, salt)
            VALUES (?, ?, ?, ?)
        """, (username, email, hashed_password, salt))

        conn.commit()
        conn.close()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        conn.close()
        return False, "Username or email already exists."


def verify_user(identity, password):
    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, password, salt
        FROM users
        WHERE username = ? OR email = ?
    """, (identity, identity))

    user = cursor.fetchone()
    conn.close()

    if user:
        username, stored_password, salt = user
        entered_password = hash_password(password, salt)

        if secrets.compare_digest(entered_password, stored_password):
            return True, username

    return False, None


create_user_table()


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "Login"

if "delete_confirm" not in st.session_state:
    st.session_state.delete_confirm = None

if "confirm_delete_all" not in st.session_state:
    st.session_state.confirm_delete_all = False


# ==========================================
# BRAND HEADER
# ==========================================

def show_brand():
    st.markdown(
        """
        <div style="
            text-align:center;
            padding:12px;
            margin-bottom:15px;
        ">
            <h1 style="color:#278347; margin-bottom:0;">
                🌱 Crop Care AI
            </h1>
            <p style="color:#333333; margin-top:5px;">
                Smart Agriculture • Better Farming • Better Future
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# SIGNUP PAGE
# ==========================================

def signup_page():

    show_brand()

    st.markdown(
        "<h3 style='text-align:center;color:#236B3B;'>Create Your Account</h3>",
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 1.5, 1])

    with center:
        with st.form("signup_form"):

            username = st.text_input(
                "Username",
                placeholder="Enter username"
            )

            email = st.text_input(
                "Email",
                placeholder="Enter email address"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Create password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Confirm password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if submitted:

                username = username.strip()
                email = email.strip().lower()

                if not username or not email or not password or not confirm_password:
                    st.error("Please fill in all fields.")

                elif not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
                    st.error(
                        "Username must be 3-30 characters and contain only letters, numbers or underscores."
                    )

                elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                    st.error("Please enter a valid email address.")

                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    success, message = register_user(
                        username, email, password
                    )

                    if success:
                        st.success(message)
                        st.session_state.auth_page = "Login"
                        st.rerun()
                    else:
                        st.error(message)

        st.markdown(
            "<p style='text-align:center;color:#222222;'>Already have an account?</p>",
            unsafe_allow_html=True
        )

        if st.button("Go to Login", use_container_width=True):
            st.session_state.auth_page = "Login"
            st.rerun()


# ==========================================
# LOGIN PAGE
# ==========================================

def login_page():

    show_brand()

    st.markdown(
        "<h3 style='text-align:center;color:#236B3B;'>Welcome Back</h3>",
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        with st.form("login_form"):

            identity = st.text_input(
                "Username or Email",
                placeholder="Enter username or email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                if not identity.strip() or not password:
                    st.error("Please enter username/email and password.")

                else:
                    success, username = verify_user(
                        identity.strip(), password
                    )

                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.rerun()
                    else:
                        st.error("Invalid username/email or password.")

        st.markdown(
            "<p style='text-align:center;color:#222222;'>Don't have an account?</p>",
            unsafe_allow_html=True
        )

        if st.button("Create New Account", use_container_width=True):
            st.session_state.auth_page = "Signup"
            st.rerun()


# ==========================================
# AUTHENTICATION CHECK
# ==========================================

if not st.session_state.logged_in:

    if st.session_state.auth_page == "Signup":
        signup_page()
    else:
        login_page()

    st.stop()


# ==========================================
# LOGGED IN DASHBOARD
# ==========================================

with st.sidebar:

    st.markdown("## 🌱 Crop Care AI")

    st.write("Welcome,", st.session_state.username)

    st.divider()

    if st.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.auth_page = "Login"
        st.rerun()


show_brand()

st.markdown(
    f"<p style='text-align:center;color:#333333;'>Welcome, {st.session_state.username}! Manage your smart farming activities below.</p>",
    unsafe_allow_html=True
)

# Dashboard metrics
try:
    total_records = get_total_records()
except Exception:
    total_records = 0

m1, m2 = st.columns(2)

with m1:
    st.metric("Total Predictions", total_records)

with m2:
    st.metric("Account", "Active")


# ==========================================
# DASHBOARD TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🌾 Yield Prediction",
    "🧪 Fertilizer Guide",
    "🍃 Disease Check",
    "ℹ️ About",
    "📊 History"
])


# ==========================================
# TAB 1 - YIELD PREDICTION
# ==========================================

with tab1:

    st.subheader("🌾 Crop Yield Prediction")

    st.write("Enter the farming details to predict crop yield.")

    with st.form("yield_form"):

        col1, col2 = st.columns(2)

        with col1:
            crop = st.selectbox(
                "Select Crop",
                ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Sugarcane"]
            )

            rainfall = st.number_input(
                "Rainfall (mm)",
                min_value=0.0,
                value=800.0
            )

            temperature = st.number_input(
                "Temperature (°C)",
                min_value=-10.0,
                max_value=60.0,
                value=25.0
            )

        with col2:
            soil = st.selectbox(
                "Soil Type",
                ["Loamy", "Clay", "Sandy", "Black", "Red", "Alluvial"]
            )

            irrigation = st.selectbox(
                "Irrigation",
                ["Rainfed", "Irrigated"]
            )

            area = st.number_input(
                "Land Area (Hectares)",
                min_value=0.01,
                value=1.0
            )

        predict_button = st.form_submit_button(
            "Predict Yield",
            use_container_width=True
        )

    if predict_button:

        try:
            result = predict_yield(
                crop,
                rainfall,
                temperature,
                soil,
                irrigation,
                area
            )

            st.success("Prediction completed successfully!")

            c1, c2 = st.columns(2)

            with c1:
                st.metric(
                    "Yield per Hectare",
                    f"{result['yield_per_hectare']}"
                )

            with c2:
                st.metric(
                    "Total Production",
                    f"{result['total_tonnes']}"
                )

            st.info(result["explanation"])

            save_record(
                feature="Yield Prediction",
                input_data={
                    "crop": crop,
                    "rainfall": rainfall,
                    "temperature": temperature,
                    "soil": soil,
                    "irrigation": irrigation,
                    "area": area
                },
                result=result
            )

            st.toast("Prediction saved to history.")

        except Exception as e:
            st.error(f"Prediction error: {e}")


# ==========================================
# TAB 2 - FERTILIZER GUIDE
# ==========================================

with tab2:

    st.subheader("🧪 Fertilizer Recommendation Guide")

    st.write("Select your crop and soil type to get fertilizer guidance.")

    with st.form("fertilizer_form"):

        crop_f = st.selectbox(
            "Select Crop",
            ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Sugarcane"],
            key="fert_crop"
        )

        soil_f = st.selectbox(
            "Select Soil Type",
            ["Loamy", "Clay", "Sandy", "Black", "Red", "Alluvial"],
            key="fert_soil"
        )

        fertilizer_button = st.form_submit_button(
            "Get Fertilizer Guide",
            use_container_width=True
        )

    if fertilizer_button:

        try:
            fertilizer_result = fertilizer_plan(crop_f, soil_f)

            st.success("Fertilizer guidance generated!")

            guidance = fertilizer_result["guidance"]

            st.markdown("### Recommended Guidance")
            st.write(guidance)

            save_record(
                feature="Fertilizer Guide",
                input_data={
                    "crop": crop_f,
                    "soil": soil_f
                },
                result=guidance
            )

            st.toast("Fertilizer guide saved to history.")

        except Exception as e:
            st.error(f"Fertilizer error: {e}")


# ==========================================
# TAB 3 - DISEASE CHECK
# ==========================================

with tab3:

    st.subheader("🍃 Plant Disease Detection")

    st.write("Upload a leaf image to check for possible plant diseases.")

    photo = st.file_uploader(
        "Upload Leaf Image",
        type=["jpg", "jpeg", "png"]
    )

    if photo:

        image = Image.open(photo).convert("RGB")

        st.image(
            image,
            caption="Uploaded Leaf Image",
            width=300
        )

        if st.button("Check Disease", use_container_width=True):

            try:
                with st.spinner("Analyzing leaf image..."):

                    disease_result = inspect_leaf(image)

                if disease_result["success"]:

                    st.success("Image analysis completed!")

                    st.write("**Crop:**", disease_result["crop"])
                    st.write("**Disease:**", disease_result["disease"])

                    confidence = float(
                        disease_result["confidence"]
                    )

                    st.metric(
                        "Confidence",
                        f"{confidence:.2f}%"
                    )

                    if disease_result.get("top_predictions"):
                        st.markdown("### Top Predictions")
                        st.write(disease_result["top_predictions"])

                    save_record(
                        feature="Disease Check",
                        input_data={
                            "crop": disease_result["crop"]
                        },
                        result=disease_result["disease"],
                        confidence=confidence,
                        image_name=photo.name
                    )

                    st.toast("Disease check saved to history.")

                else:
                    st.error(
                        disease_result.get(
                            "error",
                            "Unable to analyze image."
                        )
                    )

            except Exception as e:
                st.error(f"Disease detection error: {e}")


# ==========================================
# TAB 4 - ABOUT
# ==========================================

with tab4:

    st.subheader("About Crop Care AI")

    st.write("""
    Crop Care AI is a smart agriculture application designed to help
    farmers make better farming decisions with the help of Artificial
    Intelligence and Machine Learning.
    """)

    st.markdown("### Main Features")

    st.markdown("""
    - **Yield Prediction:** Predicts expected crop production.
    - **Fertilizer Guide:** Provides fertilizer recommendations.
    - **Disease Check:** Helps identify possible plant diseases from leaf images.
    - **Prediction History:** Stores and displays previous analyses.
    """)

    st.markdown("### Technologies Used")

    st.write("""
    Python, Streamlit, Machine Learning, SQLite, Pandas and AI-based
    image analysis.
    """)


# ==========================================
# TAB 5 - PREDICTION HISTORY
# ==========================================

with tab5:

    st.subheader("📊 Prediction History")

    history = get_all_history()

    if history:

        st.write(f"Total Records: {len(history)}")

        # Download history
        history_df = pd.DataFrame(history)

        csv_data = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download History CSV",
            data=csv_data,
            file_name="crop_care_history.csv",
            mime="text/csv"
        )

        st.divider()

        # Delete all option
        if st.button("🗑️ Delete All History", key="delete_all_btn"):
            st.session_state.confirm_delete_all = True

        if st.session_state.confirm_delete_all:

            st.warning("Are you sure you want to delete all history?")

            yes_col, no_col = st.columns(2)

            with yes_col:
                if st.button("Yes, Delete All", key="confirm_all"):
                    delete_all_history()
                    st.session_state.confirm_delete_all = False
                    st.session_state.delete_confirm = None
                    st.success("All history deleted.")
                    st.rerun()

            with no_col:
                if st.button("Cancel", key="cancel_all"):
                    st.session_state.confirm_delete_all = False
                    st.rerun()

        st.divider()

        # Individual history records
        for record in history:

            with st.container(border=True):

                st.markdown(
                    f"**{record.get('feature', 'Prediction')}**"
                )

                st.caption(
                    f"Date: {record.get('created_at', 'Not available')}"
                )

                result_value = record.get("result", "")

                st.write("**Analysis Result:**")

                if isinstance(result_value, (dict, list)):
                    st.json(result_value)
                else:
                    st.write(result_value)

                if record.get("confidence") is not None:
                    st.write(
                        f"Confidence: {record['confidence']}"
                    )

                if record.get("image_name"):
                    st.caption(
                        f"Image: {record['image_name']}"
                    )

                record_id = record["id"]

                if st.button(
                    "Delete This Record",
                    key=f"delete_{record_id}"
                ):
                    st.session_state.delete_confirm = record_id
                    st.rerun()

                if st.session_state.delete_confirm == record_id:

                    st.warning("Delete this particular record?")

                    d1, d2 = st.columns(2)

                    with d1:
                        if st.button(
                            "Confirm Delete",
                            key=f"confirm_{record_id}"
                        ):
                            delete_record(record_id)
                            st.session_state.delete_confirm = None
                            st.success("Record deleted.")
                            st.rerun()

                    with d2:
                        if st.button(
                            "Cancel",
                            key=f"cancel_{record_id}"
                        ):
                            st.session_state.delete_confirm = None
                            st.rerun()

    else:

        st.info("No prediction history available yet.")
