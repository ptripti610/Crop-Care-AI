
import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import secrets
import hmac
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
# PASSWORD HASHING
# ==========================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()


# ==========================================
# SIGNUP FUNCTION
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

        return False, "Username or Email already exists!"

    finally:

        conn.close()


# ==========================================
# LOGIN FUNCTION
# ==========================================

def authenticate_user(login_input, password):

    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, password, salt
        FROM users
        WHERE LOWER(username) = LOWER(?)
        OR LOWER(email) = LOWER(?)
    """, (login_input, login_input))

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
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "Login"


# ==========================================
# AUTHENTICATION PAGE DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F7FAF7;
}

.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

.auth-card {
    background: white;
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #DCE9DF;
    box-shadow: 0 4px 15px rgba(0,0,0,0.06);
}

.auth-title {
    color: #164B32;
    text-align: center;
    font-size: 32px;
    font-weight: 700;
}

.auth-subtitle {
    color: #64748B;
    text-align: center;
    font-size: 15px;
}

div[data-testid="stTextInput"] input {
    background-color: white !important;
    color: #111827 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

div[data-testid="stTextInput"] label {
    color: #1F2937 !important;
    font-weight: 600 !important;
}

.stButton > button {
    background-color: #176B45;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    width: 100%;
}

.stButton > button:hover {
    background-color: #104D32;
    color: white;
    border: none;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #E2E8F0;
    padding: 20px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOGIN AND SIGNUP PAGE
# ==========================================

def authentication_page():

    st.markdown("<br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.2, 1])

    with center:

        st.markdown("""
        <div class="auth-card">

            <div class="auth-title">
                🌱 Crop Care AI
            </div>

            <div class="auth-subtitle">
                Smart Farming, Better Future
            </div>

        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        auth_choice = st.radio(
            "Select Option",
            ["Login", "Sign Up"],
            horizontal=True,
            key="auth_selection"
        )

        # ==================================
        # LOGIN PAGE
        # ==================================

        if auth_choice == "Login":

            st.subheader("Welcome Back!")

            st.write(
                "Login to access your Crop Care AI dashboard."
            )

            with st.form("login_form"):

                login_input = st.text_input(
                    "Username or Email",
                    placeholder="Enter username or email"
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

                    if not login_input or not login_password:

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

                            st.success("Login successful!")

                            st.rerun()

                        else:

                            st.error(
                                "Invalid username/email or password."
                            )

        # ==================================
        # SIGNUP PAGE
        # ==================================

        else:

            st.subheader("Create Your Account")

            st.write(
                "Register to get started with Crop Care AI."
            )

            with st.form("signup_form"):

                new_username = st.text_input(
                    "Username",
                    placeholder="Choose a username"
                )

                new_email = st.text_input(
                    "Email",
                    placeholder="Enter your email address"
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

                    if not all([
                        new_username,
                        new_email,
                        new_password,
                        confirm_password
                    ]):

                        st.error(
                            "Please fill in all the fields."
                        )

                    elif not re.match(
                        r"^[A-Za-z0-9_]{3,30}$",
                        new_username
                    ):

                        st.error(
                            "Username must contain 3-30 letters, numbers or underscores."
                        )

                    elif not re.match(
                        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                        new_email
                    ):

                        st.error(
                            "Please enter a valid email address."
                        )

                    elif len(new_password) < 6:

                        st.error(
                            "Password must be at least 6 characters long."
                        )

                    elif new_password != confirm_password:

                        st.error(
                            "Passwords do not match!"
                        )

                    else:

                        success, message = register_user(
                            new_username.strip(),
                            new_email.strip().lower(),
                            new_password
                        )

                        if success:

                            st.success(
                                "Account created successfully! Please login."
                            )

                        else:

                            st.error(message)

        st.markdown(
            "<p style='text-align:center;color:#64748B;'>"
            "© Crop Care AI | Smart Agriculture Support"
            "</p>",
            unsafe_allow_html=True
        )


# ==========================================
# CHECK LOGIN
# ==========================================

if not st.session_state.logged_in:

    authentication_page()

    st.stop()


# ==========================================
# MAIN DASHBOARD STYLING
# ==========================================

st.markdown("""
<style>

div[data-testid="stMetric"],
div[data-testid="stAlert"] {
    background-color: #F1F5F9 !important;
    border: 1px solid #64748B !important;
    border-radius: 10px !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stAlert"] p {
    color: #111827 !important;
    font-weight: 700 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-size: 24px !important;
}

.main {
    background: #f7faf7;
}

.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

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

div[data-testid="stMetric"] {
    background: white;
    padding: 1rem;
    border: 1px solid #e3eee5;
    border-radius: 14px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #d1d5db;
    border-radius: 8px;
    overflow: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# USER HEADER AND LOGOUT
# ==========================================

user_col, logout_col = st.columns([5, 1])

with user_col:

    st.markdown(
        f"### 👋 Welcome, {st.session_state.username}"
    )

with logout_col:

    if st.button("Logout", key="logout_button"):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.user_id = None
        st.session_state.auth_page = "Login"

        st.rerun()


# ==========================================
# MAIN HEADING
# ==========================================

st.markdown("""
<div class="hero">

    <h1>🌱 Crop Care AI</h1>

    <p>
    Practical, data-driven support for smarter farming decisions.
    </p>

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

                    st.success(
                        "AI screening completed!"
                    )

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

        st.write(
            f"Total Records: {len(history)}"
        )

        history_df = pd.DataFrame(history)

        history_df = history_df.rename(columns={
            "id": "ID",
            "feature": "Feature",
            "result": "Result",
            "created_at": "Date",
            "confidence": "Confidence"
        })

        display_columns = [
            col for col in [
                "ID",
                "Feature",
                "Result",
                "Date",
                "Confidence"
            ]
            if col in history_df.columns
        ]

        history_df = history_df[display_columns]

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True,
            height=350,
            column_config={

                "ID": st.column_config.NumberColumn(
                    "ID",
                    width="small"
                ),

                "Feature": st.column_config.TextColumn(
                    "Feature",
                    width="medium"
                ),

                "Result": st.column_config.TextColumn(
                    "Result",
                    width="large"
                ),

                "Date": st.column_config.TextColumn(
                    "Date & Time",
                    width="medium"
                ),

                "Confidence": st.column_config.NumberColumn(
                    "Confidence",
                    width="small",
                    format="%.2f"
                )
            }
        )

        st.caption(
            "Scroll horizontally to view all columns if needed."
        )

        st.divider()

        # ==================================
        # DELETE INDIVIDUAL RECORD
        # ==================================

        st.markdown(
            "### 🗑️ Delete Individual Record"
        )

        record_ids = [
            record["id"] for record in history
        ]

        selected_id = st.selectbox(
            "Select Record ID to delete",
            record_ids,

            format_func=lambda x: (
                f"Record #{x} - "
                f"{next(
                    (r['feature'] for r in history if r['id'] == x),
                    'Record'
                )}"
            ),

            key="selected_history_id"
        )

        if st.button(
            "🗑️ Delete Selected Record"
        ):

            st.session_state["confirm_delete_record"] = selected_id

        if "confirm_delete_record" in st.session_state:

            confirm_id = st.session_state[
                "confirm_delete_record"
            ]

            st.warning(
                f"Are you sure you want to delete Record #{confirm_id}?"
            )

            yes, no = st.columns(2)

            with yes:

                if st.button(
                    "Yes, Delete",
                    key="confirm_single_delete"
                ):

                    delete_record(confirm_id)

                    del st.session_state[
                        "confirm_delete_record"
                    ]

                    st.success(
                        "Record deleted successfully!"
                    )

                    st.rerun()

            with no:

                if st.button(
                    "Cancel",
                    key="cancel_single_delete"
                ):

                    del st.session_state[
                        "confirm_delete_record"
                    ]

                    st.rerun()

        st.divider()

        # ==================================
        # DELETE ALL HISTORY
        # ==================================

        st.markdown(
            "### Delete All History"
        )

        if st.button(
            "🗑️ Delete All History"
        ):

            st.session_state["confirm_delete_all"] = True

        if st.session_state.get(
            "confirm_delete_all",
            False
        ):

            st.warning(
                "Are you sure you want to permanently delete all history?"
            )

            yes, no = st.columns(2)

            with yes:

                if st.button(
                    "Yes, Delete All"
                ):

                    delete_all_history()

                    st.session_state[
                        "confirm_delete_all"
                    ] = False

                    st.success(
                        "All history deleted!"
                    )

                    st.rerun()

            with no:

                if st.button(
                    "Cancel Delete All"
                ):

                    st.session_state[
                        "confirm_delete_all"
                    ] = False

                    st.rerun()

    else:

        st.info(
            "No history available yet."
        )
