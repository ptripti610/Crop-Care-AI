import streamlit as st
from yield_prediction import predict_yield
from fertilizer import fertilizer_plan
from disease_detection import inspect_leaf

st.markdown("""
<style>
/* Prediction result boxes */
div[data-testid="stMetric"],
div[data-testid="stAlert"] {
    background-color: #F1F5F9 !important;
    border: 1px solid #64748B !important;
    border-radius: 10px !important;
}

/* Make text dark and readable */
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stAlert"] p {
    color: #111827 !important;
    font-weight: 700 !important;
}

/* Improve metric value visibility */
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-size: 24px !important;
}
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="Crop Care AI", page_icon="🌱", layout="wide")
st.markdown("""
<style>
.main {background:#f7faf7}
.block-container {padding-top:2rem;max-width:1200px}
.hero {padding:1.5rem 1.8rem;border-radius:18px;background:linear-gradient(110deg,#123c2b,#2d7650);color:white}
.hero h1 {color:white;margin-bottom:.2rem}
.hero p {color:#e4f4e9;font-size:1.05rem}
div[data-testid="stMetric"] {background:white;padding:1rem;border:1px solid #e3eee5;border-radius:14px}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🌱 Crop Care AI</h1><p>Practical, data-driven support for smarter farming decisions.</p></div>', unsafe_allow_html=True)


tab1, tab2, tab3, tab4 = st.tabs(["📊 Yield Prediction", "🧪 Fertilizer Guide", "🍃 Disease Check", "ℹ️ About"])

with tab1:
    st.subheader("Estimate crop yield")
    c1, c2, c3 = st.columns(3)
    with c1:
        crop = st.selectbox("Crop", ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Potato"])
        rainfall = st.slider("Annual rainfall (mm)", 200, 2500, 900, 50)
    with c2:
        temperature = st.slider("Average temperature (°C)", 5, 40, 25)
        soil = st.selectbox("Soil type", ["Loamy", "Clay", "Sandy", "Black", "Alluvial"])
    with c3:
        area = st.number_input("Farm area (hectares)", min_value=0.1, max_value=10000.0, value=1.0, step=0.1)
        irrigation = st.selectbox("Irrigation", ["Rainfed", "Limited", "Good"])
    if st.button("Predict yield", type="primary"):
        result = predict_yield(crop, rainfall, temperature, soil, irrigation, area)
        
        a, b = st.columns(2)
        a.metric("Estimated yield", f"{result['yield_per_hectare']:.2f} tonnes/ha")
        b.metric("Estimated total production", f"{result['total_tonnes']:.2f} tonnes")
        st.caption(result["explanation"])

with tab2:
    st.subheader("Basic fertilizer planning guide")
    st.write("General educational guidance only. Confirm exact doses with a soil test and local agriculture officer.")
    crop_f = st.selectbox("Select crop", ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Potato"], key="fert_crop")
    soil_f = st.selectbox("Select soil", ["Loamy", "Clay", "Sandy", "Black", "Alluvial"], key="fert_soil")
    if st.button("Show fertilizer guidance"):
        st.write(fertilizer_plan(crop_f, soil_f)["guidance"])
        

with tab3:
    st.subheader("AI Crop Disease Detection")
    st.write("Upload a clear photo of one crop leaf.")

    photo = st.file_uploader(
        "Choose a leaf image",
        type=["jpg", "jpeg", "png"],
        key="disease_leaf"
    )

    if photo:
        st.image(photo, caption="Uploaded leaf image")

        if st.button("Analyze leaf", type="primary"):
            with st.spinner("Analyzing leaf..."):
                result = inspect_leaf(photo)

            if result.get("success"):
                st.success("AI screening completed!")

                st.metric("Detected crop", result["crop"])
                st.metric("Predicted condition", result["disease"])
                st.metric(
                    "Confidence",
                    f'{result["confidence"]:.2%}'
                )

                st.subheader("Top predictions")
                for item in result["top_predictions"]:
                    st.write(
                        f'{item["label"]}: '
                        f'{item["confidence"]:.2%}'
                    )

                
            else:
                st.error("Prediction failed")
                st.code(result.get("error", "Unknown error"))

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

    st.markdown("### 🚀 Our Vision")

    st.write(
        "Our goal is to support smarter farming through "
        "data-driven insights, AI-based solutions, and "
        "accessible agricultural technology."
    )

    st.caption("Crop Care AI – Smart Farming, Better Future 🌱")

st.markdown("### 🚀 Our Vision")

st.write(
    "Our goal is to support smarter farming through "
    "data-driven insights, AI-based solutions, and "
    "accessible agricultural technology."
)

st.caption("Crop Care AI – Smart Farming, Better Future 🌱")


