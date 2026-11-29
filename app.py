import streamlit as st
import pandas as pd

from yield_prediction import predict_yield
from fertilizer import fertilizer_plan
from disease_detection import inspect_leaf

from database import (
    save_record,
    get_all_history,
    get_total_records,
    delete_all_history
)

# Page configuration must come before other Streamlit commands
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
</style>
""", unsafe_allow_html=True)


# Main heading
st.markdown("""
<div class="hero">
    <h1>🌱 Crop Care AI</h1>
    <p>Practical, data-driven support for smarter farming decisions.</p>
</div>
""", unsafe_allow_html=True)


# Five application tabs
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

            # Save prediction in database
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

            # Save fertilizer recommendation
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

                    # Save disease result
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
    - **Crop Disease Detection:** Provides an image upload interface for future crop disease analysis.
    - **Smart Agriculture Support:** Aims to make agricultural information easier to access.
    """)

    st.caption("Crop Care AI – Smart Farming, Better Future 🌱")


# ==========================================
# TAB 5: PREDICTION HISTORY
# ==========================================

with tab5:

    st.subheader("📊 Crop Care AI - Prediction History")

    total_records = get_total_records()

    st.metric(
        "Total Saved Records",
        total_records
    )

    history = get_all_history()

    if history:

        df = pd.DataFrame(history)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Download history as CSV
        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download History CSV",
            data=csv_data,
            file_name="Crop_Care_AI_History.csv",
            mime="text/csv"
        )

        st.divider()

        st.subheader("🗑️ Manage History")

        confirm_delete = st.checkbox(
            "I confirm that I want to delete all saved history.",
            key="confirm_delete_history"
        )

        if st.button(
            "Delete All History",
            type="secondary",
            disabled=not confirm_delete
        ):

            delete_all_history()

            st.success("All prediction history has been deleted!")

            st.rerun()

    else:

        st.info("No prediction history available yet.")

        st.write(
            "Your crop predictions, fertilizer guidance "
            "and disease results will appear here."
        )
