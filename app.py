
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import hmac
import re
import html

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
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Crop Care AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# 2. AUTHENTICATION DATABASE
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


create_user_table()


# ==========================================
# 3. PASSWORD SECURITY
# ==========================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()


# ==========================================
# 4. REGISTER USER
# ==========================================

def register_user(username, email, password):

    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    try:

        salt = secrets.token_hex(16)

        hashed_password = hash_password(
            password,
            salt
        )

        cursor.execute("""
            INSERT INTO users
            (username, email, password, salt)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            email,
            hashed_password,
            salt
        ))

        conn.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "Username or email already exists!"

    finally:

        conn.close()


# ==========================================
# 5. LOGIN AUTHENTICATION
# ==========================================

def authenticate_user(login_input, password):

    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, password, salt
        FROM users
        WHERE LOWER(username) = LOWER(?)
        OR LOWER(email) = LOWER(?)
    """, (
        login_input,
        login_input
    ))

    user = cursor.fetchone()
    conn.close()

    if user:

        user_id, username, stored_password, salt = user

        entered_password = hash_password(
            password,
            salt
        )

        if hmac.compare_digest(
            entered_password,
            stored_password
        ):

            return True, user_id, username

    return False, None, None


# ==========================================
# 6. SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "auth_selection" not in st.session_state:
    st.session_state.auth_selection = "Login"


# ==========================================
# 7. AUTHENTICATION CSS
# ==========================================

if not st.session_state.logged_in:

    st.markdown("""
    <style>

    /* Login Background */

    .stApp {
        background: linear-gradient(
            135deg,
            #0B2419 0%,
            #123D2A 50%,
            #1B573B 100%
        ) !important;

        color: #FFFFFF !important;
    }

    .block-container {
        max-width: 1100px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    /* Login Heading */

    .auth-heading {
        text-align: center;
        color: #FFFFFF !important;
        font-size: 38px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .auth-subheading {
        text-align: center;
        color: #D1E7D8 !important;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .auth-logo {
        text-align: center;
        font-size: 58px;
        margin-bottom: 5px;
    }

    /* Login Form */

    div[data-testid="stForm"] {
        background: #FFFFFF !important;
        padding: 28px !important;
        border: 1px solid #DCE8DF !important;
        border-radius: 16px !important;
        box-shadow: 0 12px 35px rgba(0,0,0,0.20) !important;
    }

    div[data-testid="stForm"] label,
    div[data-testid="stForm"] p,
    div[data-testid="stForm"] span {
        color: #24372C !important;
        font-weight: 600 !important;
    }

    div[data-testid="stTextInput"] input {
        background: #FFFFFF !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        border: 1px solid #C8D5CC !important;
        border-radius: 8px !important;
        height: 45px !important;
    }

    div[data-testid="stTextInput"] input::placeholder {
        color: #84918A !important;
        -webkit-text-fill-color: #84918A !important;
    }

    div[data-testid="stFormSubmitButton"] button {
        background: #176B45 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 9px !important;
        height: 45px !important;
        font-weight: 700 !important;
        width: 100% !important;
    }

    div[data-testid="stFormSubmitButton"] button p {
        color: #FFFFFF !important;
    }

    .stRadio label,
    .stRadio p,
    .stRadio span {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }

    div[data-testid="stAlert"] p {
        color: #17251D !important;
    }

    .auth-footer {
        text-align: center;
        color: #C7DCCF !important;
        font-size: 13px;
        padding-top: 20px;
    }

    </style>
    """, unsafe_allow_html=True)


# ==========================================
# 8. LOGIN / SIGNUP PAGE
# ==========================================

def authentication_page():

    st.markdown("<br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.15, 1])

    with center:

        st.markdown("""
        <div class="auth-logo">🌱</div>

        <div class="auth-heading">
            Crop Care AI
        </div>

        <div class="auth-subheading">
            Smart Agriculture | Intelligent Farming
        </div>
        """, unsafe_allow_html=True)

        auth_choice = st.radio(
            "Choose an option",
            ["Login", "Sign Up"],
            horizontal=True,
            key="auth_selection",
            label_visibility="collapsed"
        )

        # ==================================
        # LOGIN
        # ==================================

        if auth_choice == "Login":

            st.markdown(
                "<h3 style='color:white;text-align:center;'>Welcome Back!</h3>",
                unsafe_allow_html=True
            )

            st.markdown(
                "<p style='color:#D1E7D8;text-align:center;'>"
                "Login to continue to your dashboard.</p>",
                unsafe_allow_html=True
            )

            with st.form("login_form"):

                login_input = st.text_input(
                    "Username or Email",
                    placeholder="Enter your username or email"
                )

                login_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                login_submit = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_submit:

                    if not login_input.strip() or not login_password:

                        st.error(
                            "Please enter username/email and password."
                        )

                    else:

                        success, user_id, username = authenticate_user(
                            login_input.strip(),
                            login_password
                        )

                        if success:

                            st.session_state.logged_in = True
                            st.session_state.user_id = user_id
                            st.session_state.username = username

                            st.rerun()

                        else:

                            st.error(
                                "Invalid username/email or password."
                            )

        # ==================================
        # SIGN UP
        # ==================================

        else:

            st.markdown(
                "<h3 style='color:white;text-align:center;'>Create Account</h3>",
                unsafe_allow_html=True
            )

            st.markdown(
                "<p style='color:#D1E7D8;text-align:center;'>"
                "Join Crop Care AI and explore smart farming.</p>",
                unsafe_allow_html=True
            )

            with st.form("signup_form"):

                new_username = st.text_input(
                    "Username",
                    placeholder="Choose a username"
                )

                new_email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                new_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Create a password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Re-enter your password"
                )

                signup_submit = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if signup_submit:

                    username = new_username.strip()
                    email = new_email.strip().lower()

                    if not all([
                        username,
                        email,
                        new_password,
                        confirm_password
                    ]):

                        st.error("Please fill in all fields.")

                    elif not re.fullmatch(
                        r"[A-Za-z0-9_]{3,30}",
                        username
                    ):

                        st.error(
                            "Username must contain 3-30 letters, numbers or underscores."
                        )

                    elif not re.fullmatch(
                        r"[^@\s]+@[^@\s]+\.[^@\s]+",
                        email
                    ):

                        st.error(
                            "Please enter a valid email address."
                        )

                    elif len(new_password) < 6:

                        st.error(
                            "Password must contain at least 6 characters."
                        )

                    elif new_password != confirm_password:

                        st.error("Passwords do not match!")

                    else:

                        success, message = register_user(
                            username,
                            email,
                            new_password
                        )

                        if success:

                            st.success(
                                "Account created successfully! Please login."
                            )

                        else:

                            st.error(message)

        st.markdown("""
        <div class="auth-footer">
            © 2026 Crop Care AI
            <br>
            Smart Farming, Better Future 🌱
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# 9. LOGIN CHECK
# ==========================================

if not st.session_state.logged_in:

    authentication_page()

    st.stop()


# ==========================================
# 10. PROFESSIONAL DASHBOARD CSS
# ==========================================

st.markdown("""
<style>

/* ==================================
   MAIN BACKGROUND
================================== */

.stApp {
    background-color: #F4F8F5 !important;
    color: #000000 !important;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* ==================================
   HIDE STREAMLIT TOOLBAR
================================== */

[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
footer {
    display: none !important;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

/* ==================================
   GENERAL TEXT
================================== */

.stApp p,
.stApp li,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp label {
    color: #000000;
}

/* ==================================
   WELCOME HEADER
================================== */

.welcome-container {
    background: #FFFFFF;
    border: 1px solid #DCE8DF;
    border-radius: 14px;
    padding: 12px 20px;
    min-height: 58px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.welcome-text {
    color: #174B31 !important;
    font-size: 20px;
    font-weight: 750;
}

/* ==================================
   BUTTONS
================================== */

.stButton > button {
    background-color: #176B45 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 48px !important;
}

.stButton > button p,
.stButton > button span {
    color: #FFFFFF !important;
}

.stButton > button:hover {
    background-color: #105435 !important;
}

/* ==================================
   INPUT FIELDS
================================== */

.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
.stDateInput input,
.stTimeInput input {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

.stTextInput input::placeholder,
.stNumberInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
}

/* Input labels */

.stTextInput label,
.stNumberInput label,
.stTextArea label,
.stDateInput label,
.stTimeInput label,
.stSelectbox label,
.stMultiSelect label,
.stFileUploader label,
.stSlider label {
    color: #000000 !important;
    font-weight: 600 !important;
}

/* ==================================
   SELECTBOX
================================== */

.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

.stSelectbox div[data-baseweb="select"] *,
.stMultiSelect div[data-baseweb="select"] * {
    color: #000000 !important;
}

/* Dropdown menu */

div[data-baseweb="popover"],
div[data-baseweb="menu"] {
    background-color: #FFFFFF !important;
}

div[data-baseweb="popover"] *,
div[data-baseweb="menu"] * {
    color: #000000 !important;
}

/* ==================================
   RADIO AND CHECKBOX
================================== */

.stRadio label,
.stRadio p,
.stRadio span,
.stCheckbox label,
.stCheckbox p,
.stCheckbox span {
    color: #000000 !important;
}

/* ==================================
   METRICS
================================== */

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 18px !important;
    border: 1px solid #DCE8DF !important;
    border-radius: 12px !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #000000 !important;
    font-weight: 700 !important;
}

/* ==================================
   ALERTS
================================== */

div[data-testid="stAlert"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {
    color: #000000 !important;
    font-weight: 600 !important;
}

/* ==================================
   TABS
================================== */

.stTabs [data-baseweb="tab"] {
    color: #000000 !important;
    font-weight: 600 !important;
}

.stTabs [aria-selected="true"] {
    color: #176B45 !important;
}

/* ==================================
   DISEASE IMAGE UPLOADER
================================== */

div[data-testid="stFileUploader"] {
    background: #FFFFFF !important;
    border: 2px dashed #78A88A !important;
    border-radius: 14px !important;
    padding: 20px !important;
}

div[data-testid="stFileUploader"] section {
    background: #FFFFFF !important;
}

div[data-testid="stFileUploader"] label,
div[data-testid="stFileUploader"] p,
div[data-testid="stFileUploader"] span,
div[data-testid="stFileUploader"] small {
    color: #000000 !important;
}

div[data-testid="stFileUploader"] button {
    background: #E8F5EC !important;
    color: #000000 !important;
    border: 1px solid #176B45 !important;
    border-radius: 7px !important;
    font-weight: 700 !important;
}

div[data-testid="stFileUploader"] button * {
    color: #000000 !important;
}

div[data-testid="stFileUploader"] button:hover {
    background: #D5EBDD !important;
}

/* ==================================
   HISTORY CARDS
================================== */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE8DF !important;
    border-radius: 12px !important;
    padding: 8px !important;
}

.history-number {
    color: #176B45 !important;
    font-size: 21px;
    font-weight: 800;
}

/* ==================================
   DIVIDER
================================== */

hr {
    border-color: #D5E1D8 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 11. DASHBOARD HEADER
# ==========================================

header_left, header_right = st.columns(
    [5, 1],
    gap="medium"
)

with header_left:

    safe_username = html.escape(
        str(st.session_state.username)
    )

    st.markdown(
        f"""
        <div class="welcome-container">
            <span class="welcome-text">
                🌱 Welcome, {safe_username}!
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

with header_right:

    if st.button(
        "🚪 Logout",
        key="logout_button",
        use_container_width=True
    ):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.user_id = None

        for key in list(st.session_state.keys()):

            if key.startswith((
                "confirm_",
                "delete_",
                "yes_",
                "no_"
            )):

                st.session_state.pop(key, None)

        st.rerun()


st.markdown("<br>", unsafe_allow_html=True)


# ==========================================
# 12. APPLICATION TABS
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

    st.subheader("Estimate Crop Yield")

    st.write(
        "Enter your farming details to estimate crop production."
    )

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

    if st.button(
        "Predict Yield",
        type="primary",
        key="predict_yield_button"
    ):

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

            st.markdown("### Prediction Results")

            a, b = st.columns(2)

            a.metric(
                "Estimated Yield",
                f"{result['yield_per_hectare']:.2f} tonnes/ha"
            )

            b.metric(
                "Estimated Total Production",
                f"{result['total_tonnes']:.2f} tonnes"
            )

            st.info(result["explanation"])

            st.success(
                "Prediction saved to history successfully!"
            )

        except Exception as e:

            st.error(f"Prediction error: {e}")


# ==========================================
# TAB 2: FERTILIZER GUIDE
# ==========================================

with tab2:

    st.subheader("Fertilizer Planning Guide")

    st.write(
        "Get fertilizer guidance based on crop and soil type."
    )

    crop_f = st.selectbox(
        "Select Crop",
        ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Potato"],
        key="fert_crop"
    )

    soil_f = st.selectbox(
        "Select Soil",
        ["Loamy", "Clay", "Sandy", "Black", "Alluvial"],
        key="fert_soil"
    )

    if st.button(
        "Show Fertilizer Guidance",
        key="fertilizer_button"
    ):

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

            st.markdown("### Recommended Guidance")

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
        "Upload a clear photograph of a crop leaf for AI screening."
    )

    photo = st.file_uploader(
        "Upload Image",
        type=["jpg", "jpeg", "png"],
        key="disease_leaf",
        help="Upload a clear JPG, JPEG or PNG image of a crop leaf."
    )

    if photo:

        st.image(
            photo,
            caption="Uploaded Leaf Image",
            width=350
        )

        if st.button(
            "Analyze Leaf",
            type="primary",
            key="analyze_leaf_button"
        ):

            try:

                with st.spinner("Analyzing leaf image..."):

                    disease_result = inspect_leaf(photo)

                if disease_result.get("success"):

                    st.success(
                        "AI screening completed!"
                    )

                    st.markdown("### Detection Results")

                    a, b, c = st.columns(3)

                    a.metric(
                        "Detected Crop",
                        disease_result["crop"]
                    )

                    b.metric(
                        "Predicted Condition",
                        disease_result["disease"]
                    )

                    c.metric(
                        "Confidence",
                        f'{disease_result["confidence"]:.2%}'
                    )

                    st.markdown("### Top Predictions")

                    for item in disease_result["top_predictions"]:

                        st.write(
                            f"**{item['label']}** — "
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

    st.markdown("### 🌱 Our Key Features")

    f1, f2 = st.columns(2)

    with f1:

        st.markdown("""
        #### 📊 Crop Yield Prediction

        Estimate crop yield using farming parameters such as
        rainfall, temperature, soil type and irrigation.

        #### 🧪 Fertilizer Guide

        Get general fertilizer recommendations according to
        selected crops and soil types.
        """)

    with f2:

        st.markdown("""
        #### 🍃 Disease Detection

        Upload crop leaf images for AI-based disease screening.

        #### 📁 Prediction History

        View previous analyses and manage saved records.
        """)

    st.divider()

    st.markdown("### Our Vision")

    st.write(
        "Our aim is to make smart agricultural technology "
        "accessible and support better farming decisions "
        "through data-driven solutions."
    )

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

        # Latest analysis first
        history = sorted(
            history,
            key=lambda record: record["id"],
            reverse=True
        )

        st.markdown(
            f"""
            <div style="
                background-color: #E8F5EC;
                border: 1px solid #B7DCC3;
                padding: 12px 18px;
                border-radius: 10px;
                margin-bottom: 20px;
            ">
                <span style="
                    color: #174B31;
                    font-size: 17px;
                    font-weight: 700;
                ">
                    Total Analyses: {len(history)}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

        # ==================================
        # INDIVIDUAL HISTORY CARDS
        # ==================================

        for index, record in enumerate(history, start=1):

            record_id = record["id"]

            with st.container(border=True):

                col1, col2 = st.columns([5, 1])

                with col1:

                    st.markdown(
                        f"""
                        <div class="history-number">
                            Analysis #{index}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.write(
                        f"**Feature:** {record['feature']}"
                    )

                    st.write(
                        f"**Result:** {record['result']}"
                    )

                    st.caption(
                        f"Date: {record['created_at']}"
                    )

                    if record.get("confidence") is not None:

                        st.write(
                            f"**Confidence:** "
                            f"{float(record['confidence']):.2%}"
                        )

                with col2:

                    st.write("")

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{record_id}",
                        use_container_width=True
                    ):

                        st.session_state[
                            f"confirm_{record_id}"
                        ] = True

                # ==================================
                # DELETE CONFIRMATION
                # ==================================

                if st.session_state.get(
                    f"confirm_{record_id}",
                    False
                ):

                    st.warning(
                        f"Are you sure you want to delete Analysis #{index}?"
                    )

                    yes, no = st.columns(2)

                    with yes:

                        if st.button(
                            "Yes, Delete",
                            key=f"yes_{record_id}",
                            use_container_width=True
                        ):

                            delete_record(record_id)

                            st.session_state.pop(
                                f"confirm_{record_id}",
                                None
                            )

                            st.success(
                                "Record deleted successfully!"
                            )

                            st.rerun()

                    with no:

                        if st.button(
                            "Cancel",
                            key=f"no_{record_id}",
                            use_container_width=True
                        ):

                            st.session_state.pop(
                                f"confirm_{record_id}",
                                None
                            )

                            st.rerun()

        # ==================================
        # DELETE ALL HISTORY
        # ==================================

        st.divider()

        st.markdown("### 🗑️ Manage History")

        if st.button(
            "🗑️ Delete All History",
            key="delete_all_history_button"
        ):

            st.session_state["confirm_delete_all"] = True

        if st.session_state.get(
            "confirm_delete_all",
            False
        ):

            st.warning(
                "Are you sure you want to delete all history? "
                "This action cannot be undone."
            )

            yes, no = st.columns(2)

            with yes:

                if st.button(
                    "Yes, Delete All",
                    key="confirm_delete_all_button",
                    use_container_width=True
                ):

                    delete_all_history()

                    st.session_state["confirm_delete_all"] = False

                    st.success(
                        "All history deleted successfully!"
                    )

                    st.rerun()

            with no:

                if st.button(
                    "Cancel Delete All",
                    key="cancel_delete_all_button",
                    use_container_width=True
                ):

                    st.session_state["confirm_delete_all"] = False

                    st.rerun()

    else:

        st.info(
            "No history available yet. Start using Crop Care AI!"
        )
