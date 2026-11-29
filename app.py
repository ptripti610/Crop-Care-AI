import streamlit as st
from modules.yield_prediction import predict_yield
from modules.fertilizer import fertilizer_plan
from modules.disease_detection import inspect_leaf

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
st.info("Original student-project starter. Yield estimates use a demo formula; disease diagnosis is not enabled until a trained model is added.")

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
        st.success("Demo estimate generated. Use local agricultural data before relying on this result.")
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
        st.caption("This is not a laboratory soil-test recommendation.")

with tab3:
    st.subheader("Crop leaf image")
    st.write("Upload a clear leaf image. A trained disease-classification model is not bundled in this starter version.")
    photo = st.file_uploader("Choose a leaf image", type=["jpg", "jpeg", "png"])
    if photo:
        st.image(photo, caption="Uploaded leaf image", width=420)
        st.warning(inspect_leaf(photo))
        st.caption("No disease prediction has been made. Do not use this screen as a diagnosis.")

with tab4:
    st.subheader("About Crop Care AI")
    st.write("A student-built agriculture support application. The starter version includes a demo yield estimator, general fertilizer guidance and a clearly marked image-upload placeholder for future disease-model integration.")
    st.markdown("""**Planned improvements**
- Train and validate a crop disease image classifier.
- Replace demo yield logic with a documented, real agricultural dataset and ML pipeline.
- Add weather data using a secure API key.
- Add farmer profiles and regional crop recommendations.""")
    st.caption("Always verify agricultural decisions with local experts and soil-test results.")
