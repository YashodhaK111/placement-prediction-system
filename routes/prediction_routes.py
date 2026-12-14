import secrets
import logging
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from utils.predictor import predict_placement
from utils.recommendations import generate_recommendations
from database.db import save_prediction, get_all_predictions, get_prediction_by_id

logger = logging.getLogger("Routes")
prediction_bp = Blueprint("prediction", __name__)

@prediction_bp.before_app_request
def ensure_csrf_token():
    """Generates a secure CSRF token in the user's session if not present."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

@prediction_bp.app_context_processor
def inject_csrf():
    """Makes the CSRF token available globally in Jinja2 templates."""
    return dict(csrf_token=session.get("csrf_token"))

def validate_and_sanitize_inputs(form_data):
    """
    Validates form data ranges and data types.
    Returns (cleaned_data_dict, list_of_error_strings).
    """
    errors = []
    sanitized = {}
    
    # 1. Name
    name_val = form_data.get("Name", "").strip()
    if not name_val:
        errors.append("Student Name is required.")
    elif len(name_val) > 100:
        errors.append("Student Name must be 100 characters or fewer.")
    else:
        sanitized["Name"] = name_val
        
    # 2. CGPA
    try:
        cgpa_val = float(form_data.get("CGPA", "").strip())
        if not (0.0 <= cgpa_val <= 10.0):
            errors.append("CGPA must be between 0.0 and 10.0.")
        else:
            sanitized["CGPA"] = cgpa_val
    except ValueError:
        errors.append("CGPA must be a valid numeric value.")
        
    # 3. Internships
    try:
        intern_val = int(form_data.get("Internships", "").strip())
        if not (0 <= intern_val <= 20):
            errors.append("Internships count must be between 0 and 20.")
        else:
            sanitized["Internships"] = intern_val
    except ValueError:
        errors.append("Internships must be a valid integer.")
        
    # 3. Projects
    try:
        proj_val = int(form_data.get("Projects", "").strip())
        if not (0 <= proj_val <= 20):
            errors.append("Projects count must be between 0 and 20.")
        else:
            sanitized["Projects"] = proj_val
    except ValueError:
        errors.append("Projects must be a valid integer.")
        
    # 4. Workshops
    try:
        work_val = int(form_data.get("Workshops/Certifications", "").strip())
        if not (0 <= work_val <= 30):
            errors.append("Workshops/Certifications must be between 0 and 30.")
        else:
            sanitized["Workshops/Certifications"] = work_val
    except ValueError:
        errors.append("Workshops/Certifications must be a valid integer.")
        
    # 5. AptitudeTestScore
    try:
        apt_val = float(form_data.get("AptitudeTestScore", "").strip())
        if not (0.0 <= apt_val <= 100.0):
            errors.append("Aptitude Test Score must be between 0.0 and 100.0.")
        else:
            sanitized["AptitudeTestScore"] = apt_val
    except ValueError:
        errors.append("Aptitude Test Score must be a valid numeric percentage.")
        
    # 6. CommunicationSkills (1–10 integer rating)
    try:
        comm_val = int(form_data.get("CommunicationSkills", "").strip())
        if not (1 <= comm_val <= 10):
            errors.append("Communication Skills must be between 1 and 10.")
        else:
            sanitized["CommunicationSkills"] = comm_val
    except ValueError:
        errors.append("Communication Skills must be a valid integer (1 - 10).")
        
    # 7. SoftSkillsRating
    try:
        soft_val = float(form_data.get("SoftSkillsRating", "").strip())
        if not (1.0 <= soft_val <= 5.0):
            errors.append("Soft Skills Rating must be between 1.0 and 5.0.")
        else:
            sanitized["SoftSkillsRating"] = soft_val
    except ValueError:
        errors.append("Soft Skills Rating must be a valid rating (1.0 - 5.0).")
        
    # 8. ExtracurricularActivities
    extra_val = form_data.get("ExtracurricularActivities", "").strip()
    if extra_val not in ["Yes", "No"]:
        errors.append("Extracurricular Activities must be either 'Yes' or 'No'.")
    else:
        sanitized["ExtracurricularActivities"] = extra_val
        
    # 9. PlacementTraining
    train_val = form_data.get("PlacementTraining", "").strip()
    if train_val not in ["Yes", "No"]:
        errors.append("Placement Training must be either 'Yes' or 'No'.")
    else:
        sanitized["PlacementTraining"] = train_val
        
    # 10. SSC Marks
    try:
        ssc_val = float(form_data.get("SSC_Marks", "").strip())
        if not (0.0 <= ssc_val <= 100.0):
            errors.append("SSC Marks must be between 0.0 and 100.0%.")
        else:
            sanitized["SSC_Marks"] = ssc_val
    except ValueError:
        errors.append("SSC Marks must be a valid numeric percentage.")
        
    # 11. HSC Marks
    try:
        hsc_val = float(form_data.get("HSC_Marks", "").strip())
        if not (0.0 <= hsc_val <= 100.0):
            errors.append("HSC Marks must be between 0.0 and 100.0%.")
        else:
            sanitized["HSC_Marks"] = hsc_val
    except ValueError:
        errors.append("HSC Marks must be a valid numeric percentage.")
        
    return sanitized, errors

@prediction_bp.route("/")
def home():
    """Renders the main input form page."""
    return render_template("index.html")

@prediction_bp.route("/predict", methods=["POST"])
def predict():
    """Validates the inputs, runs prediction, saves to DB, and redirects to result page."""
    # 1. CSRF Verification
    user_token = request.form.get("csrf_token")
    session_token = session.get("csrf_token")
    
    if not session_token or not user_token or not secrets.compare_digest(session_token, user_token):
        logger.warning("CSRF token validation failure detected.")
        flash("Invalid security token. Please try again.", "danger")
        return redirect(url_for("prediction.home"))
        
    # 2. Input Validation and Type Sanitization (prevents SQL Injection via parameterized queries)
    sanitized_data, errors = validate_and_sanitize_inputs(request.form)
    
    if errors:
        for err in errors:
            flash(err, "warning")
        # Keep submitted values in session to prepopulate form on error
        session["form_prepopulate"] = {k: v for k, v in request.form.items() if k != "csrf_token"}
        return redirect(url_for("prediction.home"))
    
    # Clear prepopulated data on success
    session.pop("form_prepopulate", None)
    
    try:
        # 3. Model Prediction
        pred_res = predict_placement(sanitized_data)
        prediction = pred_res["prediction"]
        confidence = pred_res["confidence"]
        
        # 4. Generate Career Recommendations
        recs = generate_recommendations(sanitized_data, prediction)
        
        # 5. Build full database record
        db_record = sanitized_data.copy()
        db_record["prediction"] = prediction
        db_record["confidence"] = confidence
        db_record["recommendations"] = recs
        
        # 6. Save in SQLite database (parameterized queries protect against SQL Injection)
        save_success = save_prediction(db_record)
        if not save_success:
            logger.error("Failed to write prediction record to SQLite.")
            
        # Store prediction result details in session to render in /result
        session["last_result"] = {
            "features": sanitized_data,
            "prediction": prediction,
            "confidence": confidence,
            "recommendations": recs
        }
        
        # Post/Redirect/Get Pattern to prevent form resubmissions
        return redirect(url_for("prediction.result"))
        
    except Exception as e:
        logger.error(f"Internal prediction processing error: {e}", exc_info=True)
        flash("An error occurred during prediction. Please verify your model is trained.", "danger")
        return redirect(url_for("prediction.home"))

@prediction_bp.route("/result")
def result():
    """Renders the prediction results and custom career guidelines."""
    result_data = session.get("last_result")
    if not result_data:
        flash("No active prediction result. Please submit the form first.", "info")
        return redirect(url_for("prediction.home"))
    
    return render_template(
        "result.html",
        features=result_data["features"],
        prediction=result_data["prediction"],
        confidence=result_data["confidence"],
        recommendations=result_data["recommendations"]
    )

@prediction_bp.route("/dashboard/delete", methods=["POST"])
def delete_prediction():
    """Deletes a prediction record by its database ID."""
    record_id = request.form.get("record_id")
    user_token = request.form.get("csrf_token")
    session_token = session.get("csrf_token")
    
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if not session_token or not user_token or not secrets.compare_digest(session_token, user_token):
        logger.warning("CSRF token validation failure on delete request.")
        if is_ajax:
            return {"success": False, "message": "Invalid security token. Please try again."}, 400
        flash("Invalid security token. Please try again.", "danger")
        return redirect(url_for("prediction.dashboard"))

    if not record_id or not record_id.isdigit():
        if is_ajax:
            return {"success": False, "message": "Invalid record selected for deletion."}, 400
        flash("Invalid record selected for deletion.", "warning")
        return redirect(url_for("prediction.dashboard"))

    from database.db import delete_prediction_by_id
    if delete_prediction_by_id(int(record_id)):
        if is_ajax:
            return {"success": True, "message": "Assessment record deleted successfully."}, 200
        flash("Assessment record deleted successfully.", "success")
    else:
        if is_ajax:
            return {"success": False, "message": "Unable to delete the selected record."}, 500
        flash("Unable to delete the selected record.", "danger")

    return redirect(url_for("prediction.dashboard"))

@prediction_bp.route("/dashboard")
def dashboard():
    """Fetches all past prediction items and shows them in the records grid."""
    predictions = get_all_predictions()
    # SQLite is always locally available; db_connected is always True
    db_connected = True
    return render_template(
        "dashboard.html",
        predictions=predictions,
        db_connected=db_connected
    )


@prediction_bp.route("/dashboard/report/<int:record_id>")
def view_report(record_id):
    """Renders a saved assessment report from history by record ID."""
    record = get_prediction_by_id(record_id)
    if not record:
        flash("Requested assessment report not found.", "warning")
        return redirect(url_for("prediction.dashboard"))

    return render_template(
        "result.html",
        features=record,
        prediction=record["prediction"],
        confidence=record["confidence"],
        recommendations=record["recommendations"]
    )
