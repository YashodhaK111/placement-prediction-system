import os
import sqlite3
import json
import logging
from datetime import datetime

# Configure Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Database")

# DB Configuration
DB_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(DB_DIR, "placement_prediction.db")

def get_db_connection():
    """Establishes and returns an SQLite database connection."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    # Configure rows to behave like dictionaries
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema and migrates the predictions table if needed."""
    try:
        with get_db_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_name TEXT NOT NULL,
                    cgpa REAL NOT NULL,
                    internships INTEGER NOT NULL,
                    projects INTEGER NOT NULL,
                    workshops INTEGER NOT NULL,
                    aptitude_score REAL NOT NULL,
                    communication_skills INTEGER NOT NULL,
                    soft_skills REAL NOT NULL,
                    extracurricular TEXT NOT NULL,
                    placement_training TEXT NOT NULL,
                    ssc_marks REAL NOT NULL,
                    hsc_marks REAL NOT NULL,
                    prediction TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    recommendations TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            conn.commit()

            cursor = conn.execute("PRAGMA table_info(predictions)")
            columns = {row[1] for row in cursor.fetchall()}
            if "student_name" not in columns:
                conn.execute("ALTER TABLE predictions ADD COLUMN student_name TEXT NOT NULL DEFAULT ''")
                conn.commit()
                logger.info("Added student_name column to existing predictions table.")

            logger.info("SQLite database initialized successfully.")
    except Exception as e:
        logger.error(f"Error initializing SQLite database: {e}", exc_info=True)

# Initialize on import
init_db()

def save_prediction(record):
    """
    Saves a prediction record in the SQLite database.
    
    Args:
        record (dict): Student features and prediction results.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        timestamp = datetime.now().isoformat()
        # Serialize recommendations dict to a JSON string
        recs_json = json.dumps(record.get("recommendations", {}))
        
        # SQL Insert statement using fully parameterized inputs (SQL Injection protection)
        query = """
            INSERT INTO predictions (
                student_name, cgpa, internships, projects, workshops, aptitude_score,
                communication_skills, soft_skills, extracurricular, 
                placement_training, ssc_marks, hsc_marks, prediction, 
                confidence, recommendations, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            str(record.get("Name", record.get("student_name", ""))),
            float(record.get("CGPA")),
            int(record.get("Internships")),
            int(record.get("Projects")),
            int(record.get("Workshops/Certifications", record.get("Workshops", 0))),
            float(record.get("AptitudeTestScore")),
            int(record.get("CommunicationSkills")),
            float(record.get("SoftSkillsRating")),
            str(record.get("ExtracurricularActivities")),
            str(record.get("PlacementTraining")),
            float(record.get("SSC_Marks")),
            float(record.get("HSC_Marks")),
            str(record.get("prediction")),
            float(record.get("confidence")),
            recs_json,
            timestamp
        )
        
        with get_db_connection() as conn:
            conn.execute(query, params)
            conn.commit()
            
        logger.info("Saved prediction successfully to SQLite database.")
        return True
    except Exception as e:
        logger.error(f"Failed to save prediction to SQLite: {e}", exc_info=True)
        return False

def get_all_predictions():
    """
    Retrieves all historical predictions sorted by timestamp descending.
    
    Returns:
        list: A list of dictionaries representing prediction records.
    """
    try:
        query = "SELECT * FROM predictions ORDER BY timestamp DESC"
        with get_db_connection() as conn:
            cursor = conn.execute(query)
            rows = cursor.fetchall()
            
        records = []
        for row in rows:
            rec = {
                "id": row["id"],
                "Name": row["student_name"],
                "CGPA": row["cgpa"],
                "Internships": row["internships"],
                "Projects": row["projects"],
                "Workshops/Certifications": row["workshops"],
                "AptitudeTestScore": row["aptitude_score"],
                "CommunicationSkills": row["communication_skills"],
                "SoftSkillsRating": row["soft_skills"],
                "ExtracurricularActivities": row["extracurricular"],
                "PlacementTraining": row["placement_training"],
                "SSC_Marks": row["ssc_marks"],
                "HSC_Marks": row["hsc_marks"],
                "prediction": row["prediction"],
                "confidence": row["confidence"],
                "timestamp": row["timestamp"]
            }
            try:
                rec["recommendations"] = json.loads(row["recommendations"])
            except Exception:
                rec["recommendations"] = {}
            records.append(rec)
            
        return records
    except Exception as e:
        logger.error(f"Failed to fetch predictions from SQLite: {e}", exc_info=True)
        return []


def get_prediction_by_id(record_id):
    """Retrieves a single prediction record by its database ID."""
    try:
        query = "SELECT * FROM predictions WHERE id = ?"
        with get_db_connection() as conn:
            cursor = conn.execute(query, (record_id,))
            row = cursor.fetchone()
        if not row:
            return None

        record = {
            "id": row["id"],
            "Name": row["student_name"],
            "CGPA": row["cgpa"],
            "Internships": row["internships"],
            "Projects": row["projects"],
            "Workshops/Certifications": row["workshops"],
            "AptitudeTestScore": row["aptitude_score"],
            "CommunicationSkills": row["communication_skills"],
            "SoftSkillsRating": row["soft_skills"],
            "ExtracurricularActivities": row["extracurricular"],
            "PlacementTraining": row["placement_training"],
            "SSC_Marks": row["ssc_marks"],
            "HSC_Marks": row["hsc_marks"],
            "prediction": row["prediction"],
            "confidence": row["confidence"]
        }
        try:
            record["recommendations"] = json.loads(row["recommendations"])
        except Exception:
            record["recommendations"] = {}

        return record
    except Exception as e:
        logger.error(f"Failed to fetch prediction id {record_id} from SQLite: {e}", exc_info=True)
        return None


def delete_prediction_by_id(record_id):
    """Deletes a prediction record by ID."""
    try:
        query = "DELETE FROM predictions WHERE id = ?"
        with get_db_connection() as conn:
            cursor = conn.execute(query, (record_id,))
            conn.commit()
            return cursor.rowcount > 0
    except Exception as e:
        logger.error(f"Failed to delete prediction with id {record_id}: {e}", exc_info=True)
        return False
