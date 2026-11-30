
# ==========================================
# CUSTOM STYLING - WHITE & GREEN
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F5F9F5 !important;
}

/* Login and Signup headings */
h1, h2, h3, h4 {
    color: #205C37 !important;
}

/* Input labels */
.stTextInput label {
    color: #263D2E !important;
    font-weight: 600 !important;
}

/* Input boxes */
.stTextInput input {
    background-color: #FFFFFF !important;
    color: #1F2937 !important;
    border: 1px solid #C8DCCB !important;
    border-radius: 8px !important;
    -webkit-text-fill-color: #1F2937 !important;
}

/* Input placeholder */
.stTextInput input::placeholder {
    color: #89968D !important;
    opacity: 1 !important;
}

/* Input focus */
.stTextInput input:focus {
    border: 1px solid #278347 !important;
    box-shadow: 0 0 0 1px #278347 !important;
}

/* Login and Signup buttons */
.stButton > button {
    background-color: #278347 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* Button hover */
.stButton > button:hover {
    background-color: #1D6335 !important;
    color: #FFFFFF !important;
}

/* Captions and normal text */
.stMarkdown p,
.stCaption {
    color: #53665A;
}

/* Divider */
hr {
    border-color: #DCEBDD !important;
}

/* Main dashboard */
.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

/* Dashboard hero */
.hero {
    padding: 1.5rem 1.8rem;
    border-radius: 18px;
    background: linear-gradient(110deg, #123c2b, #2d7650);
    color: white;
}

.hero h1 {
    color: white !important;
    margin-bottom: .2rem;
}

.hero p {
    color: #e4f4e9 !important;
    font-size: 1.05rem;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 1rem;
    border: 1px solid #DCEBDD !important;
    border-radius: 14px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 700 !important;
}

/* History cards */
div[data-testid="stDataFrame"] {
    border: 1px solid #D1D5DB;
    border-radius: 8px;
    overflow: hidden;
}

</style>
""", unsafe_allow_html=True)
