# Placement Prediction System

A complete web application that predicts student placement eligibility ("Placed" or "NotPlaced") using a machine learning Decision Tree model, featuring a modern glassmorphic dashboard interface, custom career recommendations, and a local SQLite database for persistent record storage.

## Features
- **Machine Learning**: Decision Tree Classifier (accuracy ~83%) trained on realistic student metrics (CGPA, Projects, Internships, Aptitude, Soft Skills, SSC/HSC marks).
- **Backend**: Flask with modular routing (blueprints) and error logging.
- **Database**: Local SQLite database (`database/placement_prediction.db`) for records and history storage.
- **Security**: Built-in CSRF validation, strict data type casting to prevent SQL injection, and secure Jinja2/vanilla JS escaping to block XSS payloads.
- **UX & Design**: Rich slate theme styling, responsive layouts, data analytics summary cards, form validations, and custom career recommendations.

---

## Directory Structure

```
placement_prediction/
├── app.py                     # Main application runner
├── requirements.txt           # Package dependencies
├── README.md                  # Setup and execution guide
├── secret_key.txt             # Auto-generated Flask session secret key
├── database/
│   ├── db.py                   # SQLite data access layer and schema initializer
│   ├── placement_prediction.db # Local SQLite database file
│   └── mock_predictions.json  # Legacy fallback/mock data file (not used by current app)
├── model/
│   ├── train_model.py         # Synthetic data generator & ML model trainer
│   ├── dataset.csv            # Auto-generated synthetic student dataset
│   └── placement_model.pkl    # Serialized trained Decision Tree classifier
├── routes/
│   └── prediction_routes.py   # Prediction, Result, and Dashboard route blueprint
├── utils/
│   ├── predictor.py           # Loads model and runs classification inference
│   └── recommendations.py     # Tailored career suggestions logic
├── static/
│   ├── css/
│   │   └── style.css          # Premium modern CSS variables and layouts
│   └── js/
│   │   └── script.js          # Interactive validations and UI loaders
└── templates/
    ├── index.html             # Profile evaluation input form
    ├── result.html            # Prediction outcome and career recommendations
    └── dashboard.html         # Historical analytics and record ledger
```

---

## Setup and Run Instructions

### 1. Install Dependencies
Ensure you have Python 3.10+ installed. In your terminal, run:
```bash
pip install -r requirements.txt
```

### 2. Train the Machine Learning Model
Generate the dataset and train the Decision Tree model by executing:
```bash
python model/train_model.py
```
This trains the classifier and outputs evaluation metrics (accuracy, feature importances) and saves the serialized model as `model/placement_model.pkl`.

### 3. Run the Web Application
No external database is required. The application stores records locally in `database/placement_prediction.db` using SQLite.

Start the Flask development server:
```bash
python app.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5005
```

---

## Security Specifications

### CSRF Protection
A secure token is generated in the Flask `session` on the client's first visit. When submitting the prediction form, this token is verified on the backend. Requests with missing or mismatched tokens are rejected.

### SQL Injection Prevention
Database input variables are strictly validated and cast to their correct data types (`float`, `int`, `str`) before constructing any database query or insertion payload, preventing query manipulation attempts.

### XSS Prevention
- All outputs in Jinja2 templates are automatically escaped. HTML attributes are strictly wrapped in double quotes.
- Client-side DOM manipulation in `script.js` uses `textContent` and `createElement` instead of `innerHTML` to prevent script execution vulnerabilities.
