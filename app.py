import math
import os
import pickle

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Vitals Check",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE = os.path.dirname(os.path.abspath(__file__))
INK = "#1B2A41"
RED = "#D62839"
TEAL = "#1E8A7A"

# In this heart model, class 0 = heart disease and class 1 = healthy
# (the label coding used in the popular Kaggle heart.csv). Verified with test profiles.
HEART_DISEASE_CLASS = 0

# ------------------------------------------------------------------
# Styling: ECG graph paper, ink-navy type, one animated heartbeat line
# ------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=DM+Sans:wght@400;500;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'DM Sans', sans-serif; color: #1B2A41; }

.stApp {
  background-color: #FBF4F3;
  background-image:
    linear-gradient(#F0CCC8 1px, transparent 1px),
    linear-gradient(90deg, #F0CCC8 1px, transparent 1px),
    linear-gradient(#F8E4E1 1px, transparent 1px),
    linear-gradient(90deg, #F8E4E1 1px, transparent 1px);
  background-size: 100px 100px, 100px 100px, 20px 20px, 20px 20px;
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding-top: 2.2rem; padding-bottom: 4rem; }

/* Hero */
.hero { margin-bottom: 1.6rem; }
.hero h1 {
  font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800;
  font-size: clamp(2.4rem, 6vw, 4.2rem); line-height: 1.0; letter-spacing: -0.03em;
  margin: 0 0 0.7rem 0; color: #1B2A41;
}
.hero p { max-width: 60ch; font-size: 1.08rem; line-height: 1.55; color: #44546A; margin: 0; }
.trace { width: 100%; height: 90px; margin-top: 1.1rem; display: block; }
.trace path {
  fill: none; stroke: #D62839; stroke-width: 2.6; stroke-linejoin: round; stroke-linecap: round;
  stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 2.4s ease-out 0.2s forwards;
}
@keyframes draw { to { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { .trace path { animation: none; stroke-dashoffset: 0; } }

/* Panels */
.st-key-panel_patient, .st-key-panel_diabetes, .st-key-panel_heart {
  background: #FFFDFC; border: 1.5px solid #1B2A41; border-radius: 3px; padding: 1.1rem 1.3rem 1.2rem 1.3rem;
}
.panel-title {
  font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; font-size: 1.45rem;
  letter-spacing: -0.01em; margin: 0 0 0.15rem 0; color: #1B2A41;
}
.panel-sub { font-size: 0.92rem; color: #5B6B80; margin: 0 0 0.9rem 0; }
.rule { height: 3px; width: 44px; background: #D62839; margin: 0.35rem 0 0.9rem 0; }

/* Inputs */
[data-testid="stWidgetLabel"] p { font-weight: 500; font-size: 0.93rem; color: #1B2A41; }
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
  border-radius: 2px !important; background: #FFFFFF !important;
}
[data-baseweb="input"] input, [data-baseweb="select"] div { color: #1B2A41 !important; }

/* Button */
button[kind="primary"] {
  background: #D62839; border: 0; border-radius: 2px; color: #fff;
  font-weight: 700; font-size: 1.05rem; padding: 0.75rem 2.2rem;
}
button[kind="primary"]:hover { background: #B81F2F; color: #fff; }
button[kind="primary"]:focus-visible { outline: 3px solid #1B2A41; outline-offset: 2px; }

/* Results */
.readout { min-height: 19rem; background: #FFFDFC; border: 1.5px solid #1B2A41; border-left: 10px solid var(--accent); border-radius: 3px; padding: 1.1rem 1.3rem 1.2rem 1.3rem; }
.readout .name { font-size: 0.95rem; color: #5B6B80; margin: 0; }
.readout .verdict { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 2.3rem; letter-spacing: -0.02em; color: var(--accent); margin: 0.1rem 0 0.8rem 0; line-height: 1.05; }
.scale { position: relative; height: 12px; background: linear-gradient(90deg, #BFE3DC 0%, #F5E3A6 55%, #F1B1B7 100%); border: 1px solid #1B2A41; border-radius: 1px; }
.scale .mark { position: absolute; top: -7px; width: 3px; height: 24px; background: #1B2A41; }
.scale-labels { display: flex; justify-content: space-between; font-size: 0.78rem; color: #5B6B80; margin-top: 0.35rem; }
.readout .score { font-size: 0.98rem; margin: 0.7rem 0 0 0; color: #1B2A41; }
.readout .note { font-size: 0.82rem; color: #5B6B80; margin: 0.25rem 0 0 0; }
.summary { margin-top: 1rem; padding: 0.95rem 1.2rem; background: #1B2A41; color: #FBF4F3; border-radius: 3px; font-size: 1.05rem; line-height: 1.5; }
.fine { margin-top: 1.4rem; font-size: 0.84rem; color: #5B6B80; max-width: 80ch; }
</style>
"""

HERO = """
<div class="hero">
<h1>Two checks,<br>one visit.</h1>
<p>Enter a few measurements. Two trained models screen for diabetes and for heart disease, and each one gives you a score.</p>
<svg class="trace" viewBox="0 0 1000 120" preserveAspectRatio="none" aria-hidden="true">
<path pathLength="1" d="M0,70 H110 l8,-10 l10,10 H200 l6,9 l10,-62 l12,88 l8,-35 H318 l14,-16 l18,16 H500 l6,9 l10,-62 l12,88 l8,-35 H618 l14,-16 l18,16 H800 l6,9 l10,-62 l12,88 l8,-35 H918 l14,-16 l18,16 H1000"/>
</svg>
</div>
"""

st.markdown(CSS, unsafe_allow_html=True)
st.markdown(HERO, unsafe_allow_html=True)


# ------------------------------------------------------------------
# Load models once
# ------------------------------------------------------------------
@st.cache_resource
def load_pickle(name):
    with open(os.path.join(BASE, name), "rb") as f:
        return pickle.load(f)


try:
    diabetes_model = load_pickle("diabetes_model.pkl")
    diabetes_scaler = load_pickle("diabetes_scaler.pkl")
    heart_model = load_pickle("heart_model.pkl")
except FileNotFoundError as e:
    st.error(
        f"Model file not found: {os.path.basename(str(e.filename))}. "
        "Put diabetes_model.pkl, diabetes_scaler.pkl and heart_model.pkl in the same folder as app.py."
    )
    st.stop()
except Exception as e:  # corrupt file, version mismatch, etc.
    st.error(f"A model file could not be loaded: {e}")
    st.stop()

D_COLS = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
          "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
H_COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
          "thalach", "exang", "oldpeak", "slope", "ca", "thal"]


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def readout(title, flagged, score, note):
    accent = RED if flagged else TEAL
    verdict = "Flagged" if flagged else "Not flagged"
    pct = max(0, min(100, round(score * 100)))
    return (
        f'<div class="readout" style="--accent:{accent}">'
        f'<p class="name">{title}</p>'
        f'<p class="verdict">{verdict}</p>'
        f'<div class="scale"><div class="mark" style="left:calc({pct}% - 1px)"></div></div>'
        f'<div class="scale-labels"><span>Lower</span><span>Higher</span></div>'
        f'<p class="score">Model score: <b>{pct}%</b></p>'
        f'<p class="note">{note}</p>'
        f"</div>"
    )


# ------------------------------------------------------------------
# Shared details (entered once, used by both models)
# ------------------------------------------------------------------
with st.container(key="panel_patient"):
    st.markdown('<p class="panel-title">About the patient</p><div class="rule"></div>',
                unsafe_allow_html=True)
    c1, c2, _ = st.columns([1, 1, 2])
    age = c1.number_input("Age (years)", 1, 120, 45, key="age")
    sex_label = c2.selectbox("Sex", ["Female", "Male"], key="sex")
    sex = 1 if sex_label == "Male" else 0

st.write("")
left, right = st.columns(2, gap="large")

# ------------------------------------------------------------------
# Diabetes inputs
# ------------------------------------------------------------------
with left:
    with st.container(key="panel_diabetes"):
        st.markdown('<p class="panel-title">Diabetes</p><div class="rule"></div>'
                    '<p class="panel-sub">Blood sugar and body measurements.</p>',
                    unsafe_allow_html=True)
        a, b = st.columns(2)
        pregnancies = a.number_input(
            "Pregnancies", 0, 20, 0, key="preg", disabled=(sex == 1),
            help="Set to 0 automatically when Sex is Male.")
        if sex == 1:
            pregnancies = 0
        glucose = b.number_input("Glucose (mg/dL)", 0, 300, 110, key="glu")
        bp = a.number_input("Blood pressure (mm Hg)", 0, 200, 70, key="bp",
                            help="Diastolic, as in the Pima dataset.")
        skin = b.number_input("Skin thickness (mm)", 0, 100, 20, key="skin")
        insulin = a.number_input("Insulin (mu U/ml)", 0, 900, 80, key="ins")
        bmi = b.number_input("BMI", 0.0, 70.0, 25.0, step=0.1, key="bmi")
        dpf = a.number_input("Diabetes pedigree function", 0.0, 3.0, 0.5, step=0.01, key="dpf",
                             help="A score for family history of diabetes.")

# ------------------------------------------------------------------
# Heart inputs
# ------------------------------------------------------------------
CP = {0: "Typical angina", 1: "Atypical angina", 2: "Non-anginal pain", 3: "No symptoms"}
ECG = {0: "Normal", 1: "ST-T wave abnormality", 2: "Left ventricular hypertrophy"}
SLOPE = {0: "Upsloping", 1: "Flat", 2: "Downsloping"}
YESNO = {0: "No", 1: "Yes"}

with right:
    with st.container(key="panel_heart"):
        st.markdown('<p class="panel-title">Heart</p><div class="rule"></div>'
                    '<p class="panel-sub">Chest pain, ECG and exercise test results.</p>',
                    unsafe_allow_html=True)
        a, b = st.columns(2)
        cp = a.selectbox("Chest pain type", list(CP), format_func=CP.get, index=0, key="cp")
        trestbps = b.number_input("Resting BP (mm Hg)", 80, 220, 120, key="trestbps")
        chol = a.number_input("Cholesterol (mg/dL)", 100, 600, 200, key="chol")
        thalach = b.number_input("Max heart rate", 60, 220, 150, key="thalach")
        fbs = a.selectbox("Fasting sugar above 120", list(YESNO), format_func=YESNO.get, key="fbs")
        exang = b.selectbox("Angina during exercise", list(YESNO), format_func=YESNO.get, key="exang")
        restecg = a.selectbox("Resting ECG", list(ECG), format_func=ECG.get, key="restecg")
        slope = b.selectbox("ST slope", list(SLOPE), format_func=SLOPE.get, key="slope")
        oldpeak = a.number_input("ST depression (oldpeak)", 0.0, 7.0, 1.0, step=0.1, key="oldpeak")
        ca = b.selectbox("Major vessels (0-4)", [0, 1, 2, 3, 4], key="ca")
        thal = a.selectbox("Thal code", [0, 1, 2, 3], index=2, key="thal",
                           help="Use the same numeric coding as your training dataset.")

st.write("")
run = st.button("Run both screenings", type="primary")

# ------------------------------------------------------------------
# Predictions
# ------------------------------------------------------------------
if run:
    d_row = pd.DataFrame(
        [[pregnancies, glucose, bp, skin, insulin, bmi, dpf, age]], columns=D_COLS)
    h_row = pd.DataFrame(
        [[age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal]],
        columns=H_COLS)

    d_scaled = diabetes_scaler.transform(d_row)
    d_flag = int(diabetes_model.predict(d_scaled)[0]) == 1
    if hasattr(diabetes_model, "predict_proba"):
        d_score = float(diabetes_model.predict_proba(d_scaled)[0][1])
    else:  # SVC without probability: squash the margin to 0-1
        d_score = sigmoid(float(diabetes_model.decision_function(d_scaled)[0]))

    h_flag = int(heart_model.predict(h_row)[0]) == HEART_DISEASE_CLASS
    h_idx = list(heart_model.classes_).index(HEART_DISEASE_CLASS)
    h_score = float(heart_model.predict_proba(h_row)[0][h_idx])

    st.write("")
    r1, r2 = st.columns(2, gap="large")
    r1.markdown(
        readout("Diabetes screening", d_flag, d_score,
                "Ranks how far the inputs sit from the model's decision line. It is not a calibrated probability."),
        unsafe_allow_html=True)
    r2.markdown(
        readout("Heart disease screening", h_flag, h_score,
                "Probability of heart disease from the logistic regression model."),
        unsafe_allow_html=True)

    st.write("")
    flags = int(d_flag) + int(h_flag)
    if flags == 0:
        msg = "Neither model flagged a concern for these values. Regular check-ups still matter."
    elif flags == 1:
        which = "diabetes" if d_flag else "heart disease"
        msg = f"One model flagged {which}. Treat this as a prompt to see a doctor and get a proper test."
    else:
        msg = "Both models flagged a concern. Please see a doctor for proper tests."
    st.markdown(f'<div class="summary">{msg}</div>', unsafe_allow_html=True)

st.write("")
st.markdown(
    '<p class="fine">This is a learning project. The models were trained on public datasets and '
    'are not medical devices. A result here is not a diagnosis.</p>',
    unsafe_allow_html=True,
)