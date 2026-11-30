
# ==============================
# IMPORTS
# ==============================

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


# ==============================
# PAGE CONFIGURATION
# ==============================

st.set_page_config(
    page_title="Crop Care AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==============================
# CUSTOM STYLING
# ==============================

st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #F5F9F5 !important;
    color: #263D2E !important;
}

/* Headings */
h1, h2, h3 {
    color: #236B3B !important;
}

/* Input Labels */
div[data-testid="stTextInput"] label {
    color: #245C35 !important;
    font-weight: 600 !important;
}

/* Input Boxes */
div[data-testid="stTextInput"] input {
    background-color: #FFFFFF !important;
    color: #263D2E !important;
    -webkit-text-fill-color: #263D2E !important;
    border: 1px solid #A8C9AE !important;
    border-radius: 8px !important;
    color-scheme: light !important;
}

/* Placeholder */
div[data-testid="stTextInput"] input::placeholder {
    color: #888888 !important;
    -webkit-text-fill-color: #888888 !important;
}

/* Input Focus */
div[data-testid="stTextInput"] input:focus {
    border: 1px solid #278347 !important;
    box-shadow: 0 0 0 1px #278347 !important;
}

/* Buttons */
.stButton > button {
    background-color: #278347 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.stButton > button:hover {
    background-color: #1E6938 !important;
    color: #FFFFFF !important;
}

/* Captions */
.stCaption {
    color: #65796A !important;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCEBDD !important;
    padding: 15px !important;
    border-radius: 12px !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
}

</style>
""", unsafe_allow_html=True)


# ==============================
# AUTHENTICATION DATABASE
# ==============================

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


# ==============================
# PASSWORD SECURITY
# ==============================

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()


# ==============================
# REGISTER USER
# ==============================

def register_user(username, email, password):

    conn = sqlite3.connect(AUTH_DB)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username = ? OR email = ?",
        (username, email)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        conn.close()
        return False, "Username or email already registered."

    salt = secrets.token_hex(16)
    hashed_password = hash_password(password, salt)

    cursor.execute("""
        INSERT INTO users (username, email, password, salt)
        VALUES (?, ?, ?, ?)
    """, (username, email, hashed_password, salt))

    conn.commit()
    conn.close()

    return True, "Account created successfully!"


# ==============================
# VERIFY LOGIN
# ==============================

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
