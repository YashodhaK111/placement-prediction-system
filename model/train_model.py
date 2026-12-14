import os
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report

def generate_synthetic_data(num_samples=1000):
    np.random.seed(42)  # Set seed for reproducibility
    records = []
    
    for _ in range(num_samples):
        cgpa = round(np.random.uniform(5.0, 10.0), 2)
        internships = int(np.random.choice([0, 1, 2, 3], p=[0.4, 0.4, 0.15, 0.05]))
        projects = int(np.random.choice([0, 1, 2, 3, 4], p=[0.2, 0.3, 0.3, 0.15, 0.05]))
        workshops = int(np.random.choice([0, 1, 2, 3, 4, 5], p=[0.3, 0.3, 0.2, 0.1, 0.07, 0.03]))
        aptitude = int(np.random.uniform(30, 100))
        communication_skills = int(np.random.choice(list(range(1, 11)), p=[0.05, 0.05, 0.08, 0.12, 0.15, 0.2, 0.15, 0.1, 0.06, 0.04])) # Rating 1-10
        soft_skills = round(np.random.uniform(1.0, 5.0), 1)
        extracurricular = np.random.choice(["Yes", "No"], p=[0.4, 0.6])
        placement_training = np.random.choice(["Yes", "No"], p=[0.5, 0.5])
        ssc_marks = round(np.random.uniform(40.0, 100.0), 2)
        hsc_marks = round(np.random.uniform(40.0, 100.0), 2)
        
        # Calculate scoring function representing placement odds (incorporating Communication Skills)
        score = (
            (cgpa - 5.0) * 11.0 +            # max 55
            internships * 9.0 +             # max 27
            projects * 7.0 +                # max 28
            workshops * 2.0 +               # max 10
            ((aptitude - 30) / 70.0) * 18.0 + # max 18
            (communication_skills * 2.5) +  # max 25 (important addition)
            (soft_skills - 1.0) * 4.0 +      # max 16
            (8.0 if extracurricular == "Yes" else 0.0) +
            (12.0 if placement_training == "Yes" else 0.0) +
            ((ssc_marks - 40.0) / 60.0) * 8.0 + # max 8
            ((hsc_marks - 40.0) / 60.0) * 8.0   # max 8
        )
        
        # Introduce small Gaussian noise
        score += np.random.normal(0, 4)
        
        # Determine target state (increase threshold slightly due to new feature points)
        if score >= 98.0 and cgpa >= 6.0 and aptitude >= 40:
            status = "Placed"
        else:
            status = "NotPlaced"
            
        records.append({
            "CGPA": cgpa,
            "Internships": internships,
            "Projects": projects,
            "Workshops/Certifications": workshops,
            "AptitudeTestScore": aptitude,
            "CommunicationSkills": communication_skills,
            "SoftSkillsRating": soft_skills,
            "ExtracurricularActivities": extracurricular,
            "PlacementTraining": placement_training,
            "SSC_Marks": ssc_marks,
            "HSC_Marks": hsc_marks,
            "PlacementStatus": status
        })
        
    return pd.DataFrame(records)

def train():
    print("Generating synthetic student placement dataset (with Communication Skills)...")
    df = generate_synthetic_data(1000)
    
    # Save the raw dataset
    dataset_path = os.path.join(os.path.dirname(__file__), "dataset.csv")
    df.to_csv(dataset_path, index=False)
    print(f"Dataset successfully saved to: {dataset_path}")
    
    # Pre-processing data for ML model
    X = df.copy()
    y = X.pop("PlacementStatus")
    
    # Convert Yes/No labels to binary integers (1/0)
    X["ExtracurricularActivities"] = X["ExtracurricularActivities"].map({"Yes": 1, "No": 0})
    X["PlacementTraining"] = X["PlacementTraining"].map({"Yes": 1, "No": 0})
    y = y.map({"Placed": 1, "NotPlaced": 0})
    
    # Feature columns check (Order is critical for prediction mapping!)
    feature_cols = [
        "CGPA", "Internships", "Projects", "Workshops/Certifications", 
        "AptitudeTestScore", "CommunicationSkills", "SoftSkillsRating", 
        "ExtracurricularActivities", "PlacementTraining", "SSC_Marks", "HSC_Marks"
    ]
    X = X[feature_cols]
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Create and train Decision Tree Model
    print("Training Decision Tree classifier...")
    model = DecisionTreeClassifier(max_depth=5, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate model performance
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Evaluation:")
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["NotPlaced", "Placed"]))
    
    print("\nFeature Importances:")
    importances = model.feature_importances_
    for col, imp in zip(feature_cols, importances):
        print(f" - {col}: {imp:.4f}")
        
    # Serialize model file
    model_path = os.path.join(os.path.dirname(__file__), "placement_model.pkl")
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    print(f"\nTrained model successfully serialized and saved to: {model_path}")

if __name__ == "__main__":
    train()
