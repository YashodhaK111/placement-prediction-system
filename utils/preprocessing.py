"""
utils/preprocessing.py
Preprocessing utilities that map raw form input to the feature vector
the trained DecisionTreeClassifier expects.
"""
import pandas as pd

# Exact column order the model was trained on
FEATURE_COLS = [
    "CGPA",
    "Internships",
    "Projects",
    "Workshops/Certifications",
    "AptitudeTestScore",
    "CommunicationSkills",
    "SoftSkillsRating",
    "ExtracurricularActivities",
    "PlacementTraining",
    "SSC_Marks",
    "HSC_Marks",
]


def preprocess_features(features: dict) -> pd.DataFrame:
    """
    Converts a raw features dictionary into a single-row DataFrame
    that matches the model's training schema.

    Categorical Yes/No fields are encoded as 1/0.
    All numeric fields are cast to the correct Python type.

    Args:
        features (dict): Dictionary with keys matching the dataset columns.

    Returns:
        pd.DataFrame: Single-row DataFrame ready for model.predict().
    """
    row = [
        float(features.get("CGPA", 0)),
        int(features.get("Internships", 0)),
        int(features.get("Projects", 0)),
        int(features.get("Workshops/Certifications", 0)),
        float(features.get("AptitudeTestScore", 0)),
        int(features.get("CommunicationSkills", 5)),
        float(features.get("SoftSkillsRating", 1.0)),
        1 if features.get("ExtracurricularActivities") == "Yes" else 0,
        1 if features.get("PlacementTraining") == "Yes" else 0,
        float(features.get("SSC_Marks", 0)),
        float(features.get("HSC_Marks", 0)),
    ]
    return pd.DataFrame([row], columns=FEATURE_COLS)
