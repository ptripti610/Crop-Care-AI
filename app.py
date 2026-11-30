import streamlit as st
import pandas as pd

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


import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="Crop Care AI - Login",
    page_icon="🌱",
    layout="wide"
)

# Login Function
def login_page():

    st.markdown(
        """
        <style>
        .stApp {
            background-color: #10251D;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        "<h1 style='text-align:center;color:#7CDB9B;'>🌱 Crop Care AI</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:white;'>Smart Agriculture & Crop Prediction System</p>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        st.subheader("Login to Your Account")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login", use_container_width=True):

            if username == "admin" and password == "crop123":
                st.session_state["logged_in"] = True
                st.rerun()

            else:
                st.error("Invalid username or password")


# Authentication Check
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    login_page()
    st.stop()

# Your existing Crop Care AI dashboard code starts below


# Page configuration
st.set_page_config(
    page_title="Crop Care AI",
    page_icon="🌱",
    layout="wide"
)

# Custom styling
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

/* Compact History Table */
div[data-testid="stDataFrame"] {
    border: 1px solid #d1d5db;
    border-radius: 8px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)


# Main heading
st.markdown("""
<div class="hero">
    <h1>🌱 Crop Care AI</h1>
    <p>Practical, data-driven support for smarter farming decisions.</p>
</div>
""", unsafe_allow_html=True)


# Application tabs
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

            st.success("Prediction saved to history successfully!")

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
            fertilizer_result = fertilizer_plan(crop_f, soil_f)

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

            st.success("Fertilizer guidance saved to history!")

        except Exception as e:
            st.error(f"Fertilizer error: {e}")


# ==========================================
# TAB 3: DISEASE CHECK
# ==========================================

with tab3:

    st.subheader("AI Crop Disease Detection")

    st.write("Upload a clear photo of one crop leaf.")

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

        if st.button("Analyze leaf", type="primary"):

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
                        confidence=float(disease_result["confidence"]),
                        image_name=photo.name
                    )

                    st.success("Disease prediction saved to history!")

                else:
                    st.error("Prediction failed")
                    st.code(
                        disease_result.get("error", "Unknown error")
                    )

            except Exception as e:
                st.error(f"Disease detection error: {e}")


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

    st.caption("Crop Care AI – Smart Farming, Better Future 🌱")


# ==========================================
# TAB 5: PREDICTION HISTORY
# ==========================================


# ==========================================
# TAB 5: PREDICTION HISTORY
# ==========================================

with tab5:

    st.subheader("📊 Prediction History")

    history = get_all_history()

    if history:

        st.caption(f"Total Records: {len(history)}")

        for index, record in enumerate(history, start=1):

            with st.container(border=True):

                col1, col2 = st.columns([5, 1])

                with col1:
                    st.markdown(
                        f"**{index}. {record['feature']}**"
                    )

                    st.write(f"**Result:** {record['result']}")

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
                    f"confirm_{record['id']}", False
                ):

                    st.warning("Are you sure you want to delete this record?")

                    yes, no = st.columns(2)

                    with yes:
                        if st.button(
                            "Yes, Delete",
                            key=f"yes_{record['id']}"
                        ):
                            delete_record(record['id'])

                            st.session_state.pop(
                                f"confirm_{record['id']}", None
                            )

                            st.rerun()

                    with no:
                        if st.button(
                            "Cancel",
                            key=f"no_{record['id']}"
                        ):
                            st.session_state.pop(
                                f"confirm_{record['id']}", None
                            )

                            st.rerun()

        st.divider()

        if st.button(
            "🗑️ Delete All History",
            key="delete_all_history"
        ):
            st.session_state["confirm_delete_all"] = True

        if st.session_state.get("confirm_delete_all", False):

            st.warning("Are you sure you want to delete all history?")

            yes, no = st.columns(2)

            with yes:
                if st.button("Yes, Delete All"):
                    delete_all_history()

                    st.session_state["confirm_delete_all"] = False

                    st.rerun()

            with no:
                if st.button("Cancel Delete All"):
                    st.session_state["confirm_delete_all"] = False

                    st.rerun()

    else:
        st.info("No history available yet.")
