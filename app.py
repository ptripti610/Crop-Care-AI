
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import re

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
# USER AUTHENTICATION DATABASE
# ==========================================

def create_user_table():

    conn = sqlite3.connect("users.db")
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

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    salt = secrets.token_hex(16)
    hashed_password = hash_password(password, salt)

    try:

        cursor.execute("""
            INSERT INTO users (username, email, password, salt)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            email,
            hashed_password,
            salt
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def verify_user(identity, password):

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, password, salt
        FROM users
        WHERE username = ? COLLATE NOCASE
           OR email = ? COLLATE NOCASE
    """, (identity, identity))

    user = cursor.fetchone()
    conn.close()

    if user:

        username, stored_password, salt = user

        entered_password = hash_password(password, salt)

        if secrets.compare_digest(
            entered_password,
            stored_password
        ):
            return True, username

    return False, None


create_user_table()


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "Login"


# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #F5F9F5;
}

/* Headings */

h1, h2, h3 {
    color: #205C37;
}

/* Authentication card */

.auth-card {
    background-color: white;
    padding: 25px;
    border-radius: 16px;
    border: 1px solid #DCEBDD;
}

/* Buttons */

.stButton > button {
    background-color: #278347;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #1D6335;
    color: white;
    border: none;
}

/* Dashboard */

.main {
    background: #f7faf7;
}

.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

/* Hero section */

.hero {
    padding: 1.5rem 1.8rem;
    border-radius: 18px;
    background: linear-gradient(110deg, #123c2b, #2d7650);
    color: white;
}

.hero h1 {
    color: white;
    margin-bottom: .2rem;
}

.hero p {
    color: #e4f4e9;
    font-size: 1.05rem;
}

/* Metric boxes */

div[data-testid="stMetric"] {
    background: white;
    padding: 1rem;
    border: 1px solid #e3eee5;
    border-radius: 14px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 700 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-size: 24px !important;
}

/* Alerts */

div[data-testid="stAlert"] {
    background-color: #F1F5F9 !important;
    border: 1px solid #64748B !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] p {
    color: #111827 !important;
    font-weight: 700 !important;
}

/* History */

div[data-testid="stDataFrame"] {
    border: 1px solid #d1d5db;
    border-radius: 8px;
    overflow: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# BRAND SECTION
# ==========================================

def show_brand():

    st.markdown("""
        <h1 style="
            text-align:center;
            color:#278347;
            margin-bottom:5px;">
            🌱 Crop Care AI
        </h1>

        <p style="
            text-align:center;
            color:#607968;
            font-size:16px;">
            Smart Agriculture & Crop Prediction System
        </p>
    """, unsafe_allow_html=True)


# ==========================================
# SIGNUP PAGE
# ==========================================

def signup_page():

    show_brand()

    st.write("")

    left, center, right = st.columns([1, 1.2, 1])

    with center:

        st.subheader("Create Your Account")

        st.caption("Join Crop Care AI and get started.")

        username = st.text_input(
            "Username",
            key="signup_username"
        )

        email = st.text_input(
            "Email Address",
            key="signup_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="signup_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="signup_confirm"
        )

        if st.button(
            "Create Account",
            use_container_width=True
        ):

            username = username.strip()
            email = email.strip().lower()

            if not all([
                username,
                email,
                password,
                confirm_password
            ]):

                st.warning("Please fill in all fields.")

            elif not re.fullmatch(
                r"[A-Za-z0-9_]{3,30}",
                username
            ):

                st.error(
                    "Username must be 3-30 characters "
                    "and contain only letters, numbers or underscore."
                )

            elif not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                email
            ):

                st.error("Please enter a valid email address.")

            elif len(password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            elif password != confirm_password:

                st.error("Passwords do not match.")

            else:

                success = register_user(
                    username,
                    email,
                    password
                )

                if success:

                    st.success(
                        "Account created successfully! "
                        "Please login."
                    )

                    st.session_state.auth_page = "Login"
                    st.rerun()

                else:

                    st.error(
                        "Username or email already exists."
                    )

        st.divider()

        st.write("Already have an account?")

        if st.button(
            "Login Here",
            use_container_width=True
        ):

            st.session_state.auth_page = "Login"
            st.rerun()


# ==========================================
# LOGIN PAGE
# ==========================================

def login_page():

    show_brand()

    st.write("")

    left, center, right = st.columns([1, 1.2, 1])

    with center:

        st.subheader("Welcome Back!")

        st.caption(
            "Login to access your Crop Care AI dashboard."
        )

        identity = st.text_input(
            "Username or Email",
            key="login_identity"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button(
            "Login",
            use_container_width=True
        ):

            if not identity or not password:

                st.warning(
                    "Please enter your username/email and password."
                )

            else:

                valid, username = verify_user(
                    identity.strip(),
                    password
                )

                if valid:

                    st.session_state.logged_in = True
                    st.session_state.username = username

                    st.rerun()

                else:

                    st.error(
                        "Invalid username/email or password."
                    )

        st.divider()

        st.write("New to Crop Care AI?")

        if st.button(
            "Create New Account",
            use_container_width=True
        ):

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
# DASHBOARD LOGOUT
# ==========================================

st.sidebar.markdown("### 👤 Account")

st.sidebar.write(
    f"Welcome, **{st.session_state.get('username', 'User')}**"
)

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    st.session_state.logged_in = False
    st.session_state.auth_page = "Login"

    st.rerun()


# ==========================================
# MAIN DASHBOARD
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🌱 Crop Care AI</h1>
    <p>Practical, data-driven support for smarter farming decisions.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# APPLICATION TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Yield Prediction",
    "🧪 Fertilizer Guide",
    "🍃 Disease Check",
    "ℹ️ About",
    "📊 History"
])


# ==========================================
# TAB 1: YIELD PREDICTION
# ==========================================

with tab1:

    st.subheader("Estimate crop yield")

    c1, c2, c3 = st.columns(3)

    with c1:

        crop = st.selectbox(
            "Crop",
            ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Potato"]
        )

        rainfall = st.slider(
            "Annual rainfall (mm)",
            200, 2500, 900, 50
        )

    with c2:

        temperature = st.slider(
            "Average temperature (°C)",
            5, 40, 25
        )

        soil = st.selectbox(
            "Soil type",
            ["Loamy", "Clay", "Sandy", "Black", "Alluvial"]
        )

    with c3:

        area = st.number_input(
            "Farm area (hectares)",
            min_value=0.1,
            max_value=10000.0,
            value=1.0,
            step=0.1
        )

        irrigation = st.selectbox(
            "Irrigation",
            ["Rainfed", "Limited", "Good"]
        )

    if st.button("Predict yield", type="primary"):

        try:

            result = predict_yield(
                crop,
                rainfall,
                temperature,
                soil,
                irrigation,
                area
            )

            save_record(
                feature="Yield Prediction",
                input_data={
                    "Crop": crop,
                    "Rainfall": rainfall,
                    "Temperature": temperature,
                    "Soil Type": soil,
                    "Farm Area": area,
                    "Irrigation": irrigation
                },
                result=(
                    f"Yield: {result['yield_per_hectare']:.2f} tonnes/ha, "
                    f"Total Production: {result['total_tonnes']:.2f} tonnes"
                )
            )

            a, b = st.columns(2)

            a.metric(
                "Estimated yield",
                f"{result['yield_per_hectare']:.2f} tonnes/ha"
            )

            b.metric(
                "Estimated total production",
                f"{result['total_tonnes']:.2f} tonnes"
            )

            st.caption(result["explanation"])

            st.success(
                "Prediction saved to history successfully!"
            )

        except Exception as e:

            st.error(f"Prediction error: {e}")


# ==========================================
# TAB 2: FERTILIZER GUIDE
# ==========================================

with tab2:

    st.subheader("Basic fertilizer planning guide")

    st.write(
        "General educational guidance only. "
        "Confirm exact doses with a soil test and local agriculture officer."
    )

    crop_f = st.selectbox(
        "Select crop",
        ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Potato"],
        key="fert_crop"
    )

    soil_f = st.selectbox(
        "Select soil",
        ["Loamy", "Clay", "Sandy", "Black", "Alluvial"],
        key="fert_soil"
    )

    if st.button("Show fertilizer guidance"):

        try:

            fertilizer_result = fertilizer_plan(
                crop_f,
                soil_f
            )

            guidance = fertilizer_result["guidance"]

            save_record(
                feature="Fertilizer Guide",
                input_data={
                    "Crop": crop_f,
                    "Soil Type": soil_f
                },
                result=guidance
            )

            st.write(guidance)

            st.success(
                "Fertilizer guidance saved to history!"
            )

        except Exception as e:

            st.error(f"Fertilizer error: {e}")


# ==========================================
# TAB 3: DISEASE CHECK
# ==========================================

with tab3:

    st.subheader("AI Crop Disease Detection")

    st.write(
        "Upload a clear photo of one crop leaf."
    )

    photo = st.file_uploader(
        "Choose a leaf image",
        type=["jpg", "jpeg", "png"],
        key="disease_leaf"
    )

    if photo:

        st.image(
            photo,
            caption="Uploaded leaf image"
        )

        if st.button(
            "Analyze leaf",
            type="primary"
        ):

            try:

                with st.spinner("Analyzing leaf..."):

                    disease_result = inspect_leaf(photo)

                if disease_result.get("success"):

                    st.success("AI screening completed!")

                    st.metric(
                        "Detected crop",
                        disease_result["crop"]
                    )

                    st.metric(
                        "Predicted condition",
                        disease_result["disease"]
                    )

                    st.metric(
                        "Confidence",
                        f'{disease_result["confidence"]:.2%}'
                    )

                    st.subheader("Top predictions")

                    for item in disease_result["top_predictions"]:

                        st.write(
                            f'{item["label"]}: '
                            f'{item["confidence"]:.2%}'
                        )

                    save_record(
                        feature="Disease Check",
                        input_data={
                            "Detected Crop": disease_result["crop"],
                            "Disease": disease_result["disease"]
                        },
                        result=(
                            f'{disease_result["crop"]} - '
                            f'{disease_result["disease"]}'
                        ),
                        confidence=float(
                            disease_result["confidence"]
                        ),
                        image_name=photo.name
                    )

                    st.success(
                        "Disease prediction saved to history!"
                    )

                else:

                    st.error("Prediction failed")

                    st.code(
                        disease_result.get(
                            "error",
                            "Unknown error"
                        )
                    )

            except Exception as e:

                st.error(
                    f"Disease detection error: {e}"
                )


# ==========================================
# TAB 4: ABOUT
# ==========================================

with tab4:

    st.subheader("🌾 About Crop Care AI")

    st.write(
        "Crop Care AI is an agriculture support application "
        "designed to help farmers make informed decisions about "
        "crop selection, crop health, and fertilizer management."
    )

    st.markdown("### 🌱 Key Features")

    st.markdown("""
    - **Crop Prediction:** Helps identify suitable crops based on available input parameters.
    - **Fertilizer Guide:** Provides general fertilizer guidance for selected crops.
    - **Crop Disease Detection:** Provides an image upload interface for crop disease analysis.
    - **Smart Agriculture Support:** Aims to make agricultural information easier to access.
    """)

    st.caption(
        "Crop Care AI – Smart Farming, Better Future 🌱"
    )


# ==========================================
# TAB 5: PREDICTION HISTORY
# ==========================================

with tab5:

    st.subheader("📊 Prediction History")

    history = get_all_history()

    if history:

        st.caption(
            f"Total Records: {len(history)}"
        )

        for index, record in enumerate(
            history,
            start=1
        ):

            with st.container(border=True):

                col1, col2 = st.columns([5, 1])

                with col1:

                    st.markdown(
                        f"**{index}. {record['feature']}**"
                    )

                    st.write(
                        f"**Result:** {record['result']}"
                    )

                    st.caption(
                        f"Date: {record['created_at']}"
                    )

                with col2:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{record['id']}"
                    ):

                        st.session_state[
                            f"confirm_{record['id']}"
                        ] = True

                if st.session_state.get(
                    f"confirm_{record['id']}",
                    False
                ):

                    st.warning(
                        "Are you sure you want to delete this record?"
                    )

                    yes, no = st.columns(2)

                    with yes:

                        if st.button(
                            "Yes, Delete",
                            key=f"yes_{record['id']}"
                        ):

                            delete_record(record['id'])

                            st.session_state.pop(
                                f"confirm_{record['id']}",
                                None
                            )

                            st.rerun()

                    with no:

                        if st.button(
                            "Cancel",
                            key=f"no_{record['id']}"
                        ):

                            st.session_state.pop(
                                f"confirm_{record['id']}",
                                None
                            )

                            st.rerun()

        st.divider()

        if st.button(
            "🗑️ Delete All History",
            key="delete_all_history"
        ):

            st.session_state[
                "confirm_delete_all"
            ] = True

        if st.session_state.get(
            "confirm_delete_all",
            False
        ):

            st.warning(
                "Are you sure you want to delete all history?"
            )

            yes, no = st.columns(2)

            with yes:

                if st.button("Yes, Delete All"):

                    delete_all_history()

                    st.session_state[
                        "confirm_delete_all"
                    ] = False

                    st.rerun()

            with no:

                if st.button("Cancel Delete All"):

                    st.session_state[
                        "confirm_delete_all"
                    ] = False

                    st.rerun()

    else:

        st.info("No history available yet.")
