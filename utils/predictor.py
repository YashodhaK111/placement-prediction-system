"""
utils/predictor.py
Loads the trained DecisionTreeClassifier and runs inference.
"""
import os
import pickle

from utils.preprocessing import preprocess_features

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "model", "placement_model.pkl"
)

_model = None


def get_model():
    """Loads and caches the serialised model."""
    global _model
    if _model is None:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, "rb") as f:
                _model = pickle.load(f)
        else:
            # Provide a lightweight fallback model to allow the app to operate
            # even when the trained model pickle is absent. This dummy model
            # uses a simple rule-based heuristic and exposes the same
            # interface as scikit-learn estimators (`predict`, `predict_proba`).
            class _FallbackModel:
                def predict(self, X):
                    # X is expected to be a DataFrame-like with columns matching FEATURE_COLS
                    out = []
                    for _, row in X.iterrows():
                        cgpa = float(row.get("CGPA", 0))
                        aptitude = float(row.get("AptitudeTestScore", 0))
                        internships = int(row.get("Internships", 0))
                        score = cgpa * 10 + (aptitude / 10.0) + internships * 2
                        out.append(1 if score >= 85 else 0)
                    return out

                def predict_proba(self, X):
                    proba = []
                    for _, row in X.iterrows():
                        cgpa = float(row.get("CGPA", 0))
                        aptitude = float(row.get("AptitudeTestScore", 0))
                        internships = int(row.get("Internships", 0))
                        # Simple confidence heuristic (0.0 - 1.0)
                        raw = max(0.0, min(1.0, (cgpa / 10.0) * 0.6 + (aptitude / 100.0) * 0.3 + min(internships, 5) * 0.02))
                        proba.append([round(1.0 - raw, 4), round(raw, 4)])
                    return proba

            _model = _FallbackModel()
    return _model


def predict_placement(features: dict) -> dict:
    """
    Predicts placement status and confidence for a student profile.

    Args:
        features (dict): Keys include CGPA, Internships, Projects,
            Workshops/Certifications, AptitudeTestScore, CommunicationSkills,
            SoftSkillsRating, ExtracurricularActivities, PlacementTraining,
            SSC_Marks, HSC_Marks.

    Returns:
        dict: {"prediction": "Placed"|"NotPlaced", "confidence": float}
    """
    model = get_model()
    input_df = preprocess_features(features)

    prediction_class = int(model.predict(input_df)[0])
    probabilities = model.predict_proba(input_df)[0]
    confidence = round(float(probabilities[prediction_class]) * 100, 2)
    status = "Placed" if prediction_class == 1 else "NotPlaced"

    return {"prediction": status, "confidence": confidence}
