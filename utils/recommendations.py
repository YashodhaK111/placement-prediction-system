def generate_recommendations(features, prediction):
    """
    Generates structured, actionable recommendations for students based on their profile and placement prediction.
    
    Args:
        features (dict): Dictionary of features input by the user.
        prediction (str): "Placed" or "NotPlaced"
        
    Returns:
        dict: {
            "summary": str (brief overview),
            "priority_actions": list of str (immediate actions to take),
            "strengths": list of str (profile highlights),
            "critical_improvements": list of str (areas needing urgent attention)
        }
    """
    cgpa = float(features.get("CGPA", 0))
    internships = int(features.get("Internships", 0))
    projects = int(features.get("Projects", 0))
    workshops = int(features.get("Workshops/Certifications", 0))
    aptitude = float(features.get("AptitudeTestScore", 0))
    communication_skills = int(features.get("CommunicationSkills", 5))
    soft_skills = float(features.get("SoftSkillsRating", 0))
    extracurricular = features.get("ExtracurricularActivities") == "Yes"
    placement_training = features.get("PlacementTraining") == "Yes"
    ssc_marks = float(features.get("SSC_Marks", 0))
    hsc_marks = float(features.get("HSC_Marks", 0))
    
    strengths = []
    critical_improvements = []
    priority_actions = []
    
    # 1. Evaluate Strengths
    if cgpa >= 8.5:
        strengths.append(f"Outstanding academic standing (CGPA: {cgpa}). You easily meet standard screening cutoffs.")
    elif cgpa >= 7.5:
        strengths.append(f"Solid academic baseline (CGPA: {cgpa}) that keeps you eligible for most campus recruiters.")
        
    if internships > 0:
        strengths.append(f"Practical industry experience with {internships} internship(s). This is highly attractive to recruiters.")
        
    if projects >= 3:
        strengths.append(f"Strong portfolio with {projects} projects. Shows self-motivation and coding competence.")
        
    if aptitude >= 80:
        strengths.append(f"Excellent analytical skills (Aptitude Score: {int(aptitude)}%). You are highly likely to clear initial assessment rounds.")
        
    if communication_skills >= 8:
        strengths.append(f"Outstanding communication skills (Rating: {communication_skills}/10). This makes you highly competitive in group discussions and interview rounds.")
    elif communication_skills >= 6:
        strengths.append(f"Good verbal communication skills (Rating: {communication_skills}/10) to support technical interviews.")

    if soft_skills >= 4.0:
        strengths.append(f"Strong professional soft skills (Rating: {soft_skills}/5). You'll perform well in HR and behavioral rounds.")
        
    if placement_training:
        strengths.append("Proactive preparation by attending campus placement training sessions.")

    # 2. Evaluate Critical Improvements
    if cgpa < 7.0:
        critical_improvements.append(f"Your CGPA is {cgpa}. Many companies set a minimum threshold of 7.0 or 7.5 for shortlisting.")
        priority_actions.append("Work on academic grades in current/upcoming semesters to push your CGPA above 7.0.")
        
    if internships == 0:
        critical_improvements.append("No internships listed. A lack of real-world exposure puts you at a disadvantage.")
        priority_actions.append("Apply for remote internships, research fellowships, or work on open-source projects to gain industrial exposure.")
        
    if projects <= 1:
        critical_improvements.append(f"Limited project experience ({projects} project(s)). Recruiters look for robust, deployable work.")
        priority_actions.append("Build at least 2 full-stack or data science applications and host them on GitHub with clean documentation.")
        
    if aptitude < 60:
        critical_improvements.append(f"Low aptitude assessment score ({int(aptitude)}%). The first round for most companies is an aptitude and coding test.")
        priority_actions.append("Dedicate 1 hour daily to practice quantitative aptitude, logical reasoning, and data interpretation on platforms like Indiabix or LeetCode.")
        
    if communication_skills < 6:
        critical_improvements.append(f"Communication skills rating ({communication_skills}/10) is below average. Communication is vital for clearing group discussions and technical interviews.")
        priority_actions.append("Practice explaining your code aloud, participate in mock interviews, and work on active speaking skills.")

    if soft_skills < 3.5:
        critical_improvements.append(f"Soft skills rating ({soft_skills}/5) could limit interview performance.")
        priority_actions.append("Participate in behavioral mock interviews and focus on professional body language.")
        
    if not placement_training:
        critical_improvements.append("Missed out on formal placement training.")
        priority_actions.append("Enroll in mock placement drives, resume review sessions, and career preparation bootcamps.")

    # Default fallback strengths if the list is empty
    if not strengths:
        if ssc_marks >= 80 or hsc_marks >= 80:
            strengths.append("Strong secondary and higher secondary foundation (SSC/HSC Marks > 80%).")
        else:
            strengths.append("Foundational academic credentials.")

    # 3. Overall Summary & Custom Message
    if prediction == "Placed":
        summary = (
            "Congratulations! Your profile meets the criteria for successful placement. "
            "To maximize your chances of getting placed in top-tier or product-based companies, "
            "focus on advanced topics like System Design, Data Structures & Algorithms, and Mock Interviews."
        )
        # General recommendations even if predicted Placed
        if not priority_actions:
            priority_actions.append("Conduct mock technical interviews simulating live coding under pressure.")
            priority_actions.append("Customize your resume for specific job profiles (e.g., Software Engineer, Data Analyst).")
    else:
        summary = (
            "Based on the model prediction, your profile currently faces placement challenges. "
            "Do not be discouraged! By addressing the key areas highlighted in the improvements "
            "list, you can substantially improve your chances before the actual placement season starts."
        )
        if not priority_actions:
            priority_actions.append("Identify a specific technology stack (e.g. MERN, Python Django) and build a capstone project.")
            priority_actions.append("Review previous placement papers to understand the format of aptitude tests.")

    return {
        "summary": summary,
        "priority_actions": priority_actions,
        "strengths": strengths,
        "critical_improvements": critical_improvements
    }
