# Vitals Check: Diabetes and Heart Disease Screening

A Streamlit web app that screens for **diabetes** and **heart disease** in one visit. Enter a few measurements once, run both machine learning models together, and get a score for each.

**Live demo:** (https://healthapp-x9biumxwdt8lyu9vgqsd79.streamlit.app)


> **Disclaimer:** This is a learning project. The models are trained on public datasets and are not medical devices. A result from this app is not a diagnosis. Please see a doctor for real medical advice.

---

## Features

- Shared patient details (age and sex) entered once and used by both models
- Diabetes and heart inputs side by side on a single page
- One button runs both screenings
- Result cards with a Flagged / Not flagged verdict, a score bar, and a combined summary
- Readable labels for categorical inputs (for example "Typical angina") mapped to the numeric codes the model expects
- Custom ECG graph-paper design with an animated heartbeat line

## Models

| | Diabetes | Heart disease |
|---|---|---|
| Algorithm | Support Vector Classifier (SVC) | Logistic Regression |
| Preprocessing | `StandardScaler` | None |
| Inputs | 8 features | 13 features |
| Score shown | Squashed distance from the decision line (not a calibrated probability) | Probability of heart disease |

**Diabetes features:** Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age

**Heart features:** age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal

### Important note on heart labels

In the heart dataset used for training, the target coding is **0 = heart disease, 1 = no heart disease**. The app accounts for this with `HEART_DISEASE_CLASS = 0` in `app.py`. If you retrain the model with a different label coding, change that constant.

## Project structure

```
health_app/
├── app.py                 # Streamlit app (UI and prediction logic)
├── diabetes_model.pkl     # Trained SVC
├── diabetes_scaler.pkl    # StandardScaler fitted on the diabetes training data
├── heart_model.pkl        # Trained Logistic Regression
├── requirements.txt
└── .streamlit/
    └── config.toml        # Theme colours
```

The app finds the `.pkl` files by looking in the same folder as `app.py`, so keep them together.

## Run locally

```bash
git clone <your-repo-url>
cd health_app
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repository, including the three `.pkl` files.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Choose **New app**, select the repo, and set the main file to `app.py`.
4. Click **Deploy**.

Pin the `scikit-learn` version in `requirements.txt` to the one used for training, or the pickled models may fail to load.

## Tech stack

Python, Streamlit, scikit-learn, pandas, NumPy

## Limitations

- The models are trained on small public datasets and have not been clinically validated.
- Some inputs, such as the diabetes pedigree function and the `thal` code, depend on how the training data was encoded.
- Scores show how the model sees the inputs. They are not a probability of having the disease, except for the heart score, which is a model probability.

## Author

**Firoz**
[LinkedIn](https://linkedin.com/in/firoz-khan-02f) · [GitHub](https://github.com/Firoz7000) · [Behance](https://behance.net/firozkhan237)# health_app
