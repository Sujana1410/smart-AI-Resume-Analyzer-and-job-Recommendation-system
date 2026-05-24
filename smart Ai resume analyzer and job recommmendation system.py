from flask import Flask, render_template, request, redirect,send_file, url_for, session
import sqlite3
import requests
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user
)
from werkzeug.utils import secure_filename
from PyPDF2 import PdfReader
from docx import Document
import os

app = Flask(__name__)

# ---------------- CONFIG ---------------- #

app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['UPLOAD_FOLDER'] = 'uploads'

# ---------------- DATABASE ---------------- #

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)

# ---------------- CREATE UPLOAD FOLDER ---------------- #

if not os.path.exists("uploads"):
    os.makedirs("uploads")

# ---------------- GLOBAL VARIABLES ---------------- #

latest_score = 0
latest_ats = 0
latest_skills = []
latest_jobs = []

# ---------------- DATABASE MODELS ---------------- #

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))


class Resume(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200))
    skills = db.Column(db.Text)
    score = db.Column(db.Integer)
    jobs = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# ---------------- LOGIN LOADER ---------------- #

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------------- HOME ---------------- #

@app.route('/')
def home():
    return render_template('index.html')

# ---------------- REGISTER ---------------- #

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered"

        user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

# ---------------- LOGIN ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:
            login_user(user)
            return redirect('/upload')

    return render_template('login.html')

# ---------------- LOGOUT ---------------- #

@app.route('/logout')
@login_required
def logout():

    logout_user()

    return redirect('/')

# ---------------- UPLOAD PAGE ---------------- #

@app.route('/upload')
@login_required
def upload_page():

    return render_template('upload.html')

# ---------------- UPLOAD RESUME ---------------- #

@app.route('/upload', methods=['POST'])
@login_required
def upload():

    global latest_score
    global latest_ats
    global latest_skills
    global latest_jobs

    if 'resume' not in request.files:
        return "No file uploaded"

    file = request.files['resume']

    if file.filename == '':
        return "No selected file"

    filename = secure_filename(file.filename)

    filepath = os.path.join(
        app.config['UPLOAD_FOLDER'],
        filename
    )

    file.save(filepath)

    resume_text = ""

    # ---------------- PDF ---------------- #

    if filename.endswith('.pdf'):

        try:

            reader = PdfReader(filepath)

            for page in reader.pages:

                text = page.extract_text()

                if text:
                    resume_text += text

        except:
            return "Invalid PDF File"

    # ---------------- DOCX ---------------- #

    elif filename.endswith('.docx'):

        try:

            doc = Document(filepath)

            for para in doc.paragraphs:
                resume_text += para.text

        except:
            return "Invalid DOCX File"

    # ---------------- TXT ---------------- #

    elif filename.endswith('.txt'):

        try:

            with open(filepath, 'r', encoding='utf-8') as f:
                resume_text = f.read()

        except:
            return "Invalid TXT File"

    else:
        return "Only PDF, DOCX, TXT allowed"

    # ---------------- SKILLS ---------------- #

    skills_list = [

        "python",
        "java",
        "html",
        "css",
        "javascript",
        "flask",
        "django",
        "react",
        "sql",
        "excel",
        "communication",
        "ai",
        "machine learning",
        "cloud",
        "accounting",
        "finance",
        "banking",
        "marketing",
        "sales",
        "management",
        "leadership",
        "hr",
        "power bi",
        "tableau",
        "c++",
        "node js",
        "mongodb",
        "aws",
        "azure",
        "devops",
        "autocad",
        "mechanical",
        "civil",
        "electrical",
        "nursing",
        "medical",
        "teaching",
        "photoshop",
        "figma",
        "ui ux",
        "canva"
    ]

    detected_skills = []

    resume_text = resume_text.lower()

    for skill in skills_list:

        if skill in resume_text:
            detected_skills.append(skill.title())

    # ---------------- REAL JOB API ---------------- #

    url = "https://remotive.com/api/remote-jobs"

    response = requests.get(url)

    data = response.json()

    unique_jobs = []

    job_details = {

    "Senior Independent Software Developer": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg"
    },

    "Senior Independent AI Engineer / Architect": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/4/44/Microsoft_logo.svg"
    },

    "Senior Full-stack React Developer": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg"
    }

}
    

    linkedin_jobs = [

        "https://www.linkedin.com/jobs/search/?keywords=python",

        "https://www.linkedin.com/jobs/search/?keywords=data+analyst"
    ]

    company_links = {

        "Google":
        "https://careers.google.com/",

        "Microsoft":
        "https://careers.microsoft.com/",

        "Amazon":
        "https://www.amazon.jobs/",

        "Infosys":
        "https://www.infosys.com/careers/",

        "TCS":
        "https://www.tcs.com/careers"
    }

    for job in data['jobs'][:20]:

        title = job['title']
        company = job['company_name']
        location = job['candidate_required_location']

        link = company_links.get(
            company,
            job['url']
        )

        if title not in unique_jobs:

            unique_jobs.append(title)

            job_details[title] = {

                "company": company,
                "manager": "HR Team",
                "salary": "₹6 - ₹18 LPA",
                "location": location,
                "link": link,
            }

    print(unique_jobs)
    print(len(unique_jobs))

    # ---------------- INTERVIEW QUESTIONS ---------------- #

    question_bank = {

        "Python": [
            "What is Python?",
            "Explain OOPs concepts in Python.",
            "What is a list in Python?"
        ],

        "Sql": [
            "What is SQL?",
            "What is primary key?"
        ],

        "Html": [
            "What is HTML?"
        ],

        "Javascript": [
            "What is JavaScript?"
        ],

        "Ai": [
            "What is Artificial Intelligence?"
        ]
    }

    interview_questions = []

    for skill in detected_skills:

        if skill in question_bank:
            interview_questions.extend(question_bank[skill])


    # ---------------- SCORE ---------------- #

    resume_score = min(len(detected_skills) * 10, 100)

   # ---------------- SALARY PREDICTION ---------------- #

    if len(detected_skills) >= 10:
            predicted_salary = "₹12 LPA"

    elif len(detected_skills) >= 5:
            predicted_salary = "₹7 LPA"

    else:
           predicted_salary = "₹4 LPA"

    # ---------------- RANK ---------------- #

    if resume_score >= 80:
        rank = "Expert"

    elif resume_score >= 60:
        rank = "Advanced"

    elif resume_score >= 40:
        rank = "Intermediate"

    else:
        rank = "Beginner"

    # ---------------- TIPS ---------------- #

    tips = []

    if len(detected_skills) < 5:
        tips.append("Add more technical skills")

    if "communication" not in resume_text:
        tips.append("Add communication skills")

    if "project" not in resume_text:
        tips.append("Add projects section")


# ---------------- AI SUMMARY ---------------- #

        summary = ""

        if "Python" in detected_skills:
            summary += "Strong in Python development. "

        if "Sql" in detected_skills:
            summary += "Good database knowledge. "

        if "Ai" in detected_skills:
            summary += "Interested in Artificial Intelligence. "

        if "Power Bi" in detected_skills:
            summary += "Strong analytics skills. "

        if len(detected_skills) < 5:
            summary += "Need to improve technical skills. "

        if "communication" not in resume_text:
            summary += "Improve communication section. "

        if "project" not in resume_text:
            summary += "Add more projects to resume. "
            
    # ---------------- SAVE TO DATABASE ---------------- #

    resume_data = Resume(

        filename=filename,
        skills=', '.join(detected_skills),
        score=resume_score,
        jobs=', '.join(unique_jobs),
        user_id=current_user.id
    )

    db.session.add(resume_data)
    db.session.commit()

    # ---------------- STORE DATA ---------------- #

    ats_score = 85
    match_percentage = resume_score
    latest_score = resume_score
    latest_ats = ats_score
    latest_skills = detected_skills
    latest_jobs = unique_jobs

    summary = (
    f"Your resume matches {len(detected_skills)} skills. "
    f"Your ATS score is {ats_score}%. "
    f"You are suitable for roles like "
    f"{', '.join(unique_jobs[:3])}."
    )

    interview_questions = []

    for skill in detected_skills:

        interview_questions.append(
            f"Explain your experience in {skill}"
        )

        interview_questions.append(
            f"What projects have you done using {skill}"
        )

        interview_questions.append(
            f"What are the advantages of {skill}"
        )

    # ---------------- RESULTS ---------------- #

    return render_template(

        'results.html',

        skills=detected_skills,
        jobs=unique_jobs,
        job_details=job_details,
        score=resume_score,
        linkedin_jobs=linkedin_jobs,
        predicted_salary=predicted_salary,
        ats_score=ats_score,
        match_percentage=match_percentage,
        rank=rank,
        interview_questions=interview_questions,
        tips=tips,
        summary=summary,
       )

 # ---------------- HISTORY ---------------- #

@app.route('/history')
@login_required
def history():

    resumes = Resume.query.filter_by(
        user_id=current_user.id
    ).all()

    return render_template(
        'history.html',
        resumes=resumes
    )

@app.route('/delete-history/<int:id>')
@login_required
def delete_history(id):

    resume = Resume.query.get(id)

    if resume and resume.user_id == current_user.id:

        db.session.delete(resume)
        db.session.commit()

    return redirect('/history')


@app.route('/clear-history')
@login_required
def clear_history():

    Resume.query.filter_by(
        user_id=current_user.id
    ).delete()

    db.session.commit()

    return redirect('/history')

# ---------------- PROFILE ---------------- #

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    profile_image = None

    if request.method == 'POST':

        file = request.files['profile_pic']

        if file:

            filename = file.filename

            save_path = os.path.join(
                'static/profile_pics',
                filename
            )

            file.save(save_path)

            profile_image = '/' + save_path

    return render_template(
        'profile.html',
        user=current_user,
        profile_image=profile_image
    )

# ---------------- DOWNLOAD REPORT ---------------- #

@app.route("/download-report")
def download_report():

    pdf_file = "resume_report.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "AI Resume Analysis Report",
            styles['Title']
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"Resume Score: {latest_score}%",
            styles['BodyText']
        )
    )

    story.append(
        Paragraph(
            f"ATS Score: {latest_ats}%",
            styles['BodyText']
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Skills Detected:",
            styles['Heading2']
        )
    )

    story.append(
        Paragraph(
            ", ".join(latest_skills),
            styles['BodyText']
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Recommended Jobs:",
            styles['Heading2']
        )
    )

    story.append(
        Paragraph(
            ", ".join(latest_jobs),
            styles['BodyText']
        )
    )

    doc.build(story)

    return send_file(
        pdf_file,
        as_attachment=True
    )

# ---------------- CREATE DATABASE ---------------- #

with app.app_context():
    db.create_all()

#--------------------job match--------------------#

@app.route('/job-match', methods=['GET', 'POST'])
@login_required
def job_match():

    match_score = 0
    suggestions = []

    if request.method == 'POST':

        resume_text = request.form.get('resume_text')
        job_description = request.form.get('job_description')

        resume_text = resume_text.lower()
        job_description = job_description.lower()

        resume_skills = [
            "python",
            "html",
            "css",
            "javascript",
            "sql",
            "excel",
            "power bi",
            "ai"
        ]

        matched_skills = []

        for skill in resume_skills:
            if skill in resume_text and skill in job_description:
                matched_skills.append(skill)

        match_score = int(
            (len(matched_skills) / len(resume_skills)) * 100
        )

        if match_score < 40:
            suggestions.append("Need more matching skills.")
            suggestions.append("Improve resume keywords.")

        elif match_score < 80:
            suggestions.append("Resume is good but can improve.")
            suggestions.append("Add more project experience.")

        else:
            suggestions.append("Excellent resume match.")
            suggestions.append("Ready to apply for jobs.")

        return render_template(
            'job_match_results.html',
            match_score=match_score,
            suggestions=suggestions,
            matched_skills=matched_skills
        )

    return render_template('job_match.html')

#---------------forgot password-----------#

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():

    message = ""

    if request.method == 'POST':

        email = request.form['email']

        user = User.query.filter_by(email=email).first()

        if user:
            message = "Password reset link sent successfully"
        else:
            message = "Email not found"

    return render_template(
        'forgot_password.html',
        message=message
    )
   
@app.route("/dashboard")
def dashboard():

    resumes = Resume.query.filter_by(
       
    ).all()

    total_resumes = len(resumes)

    if total_resumes > 0:

        average_score = int(
            sum(r.score for r in resumes)
            / total_resumes
        )

    else:
        average_score = 0

    total_skills = 0

    for r in resumes:

        if r.skills:

            total_skills += len(
                r.skills.split(",")
            )

    # DASHBOARD DATA

    resume_score = latest_score

    ats_score = latest_ats

    job_match = latest_score

    ai_summary = (
        f"Your resume contains "
        f"{len(latest_skills)} detected skills."
    )

    ai_suggestions = [

        "Add more technical skills",

        "Improve ATS keywords",

        "Add more projects",

        "Add certifications"
    ]

    interview_questions = []

    for skill in latest_skills:

        interview_questions.append(
            f"Explain your experience in {skill}"
        )

    return render_template(

        "dashboard.html",

        resumes=resumes,

        total_resumes=total_resumes,

        average_score=average_score,

        total_skills=total_skills,

        resume_score=resume_score,

        ats_score=ats_score,

        job_match=job_match,

        ai_summary=ai_summary,

        ai_suggestions=ai_suggestions,

        interview_questions=interview_questions
    )

@app.route("/cover-letter")
def cover_letter():

    return render_template(
        "cover_letter.html"
    )

@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():

    answer = ""
    question = ""

    if request.method == "POST":

        question = request.form.get("question", "")

        user_message = question.lower()

        if "resume" in user_message:
            answer = "A good resume should contain skills, projects, education and certifications."

        elif "python" in user_message:
            answer = "Python is widely used for AI, Data Science, Web Development and Automation."

        elif "html" in user_message:
            answer = "HTML is used to create webpage structure."

        elif "css" in user_message:
            answer = "CSS is used for styling websites and making them attractive."

        elif "javascript" in user_message:
            answer = "JavaScript adds interactivity to websites."

        elif "interview" in user_message:
            answer = "Practice communication, projects and technical concepts for interviews."

        elif "job" in user_message:
            answer = "Apply consistently and improve your skills daily."

        elif "skills" in user_message:
            answer = "Learn Python, SQL, Power BI, Flask and communication skills."

        elif "ai" in user_message:
            answer = "Artificial Intelligence helps machines perform smart tasks like humans."

        elif "data science" in user_message:
            answer = "Data Science is used to analyze data and predict insights."

        else:
            answer = "Sorry, I can answer only career and resume related questions."

    return render_template(

        "chatbot.html",
        answer=answer,
        question=question
    )
    

@app.route('/keyword-optimizer', methods=['GET', 'POST'])
def keyword_optimizer():

    keywords = ""

    if request.method == 'POST':

        resume_text = request.form.get('resume_text')

        skill_keywords = [
            "Python",
            "HTML",
            "CSS",
            "JavaScript",
            "Flask",
            "SQL",
            "Power BI",
            "Excel",
            "Communication",
            "AI",
            "Machine Learning",
            "Data Analysis",
            "React",
            "Cloud",
            "Management"
        ]

        found = []

        if resume_text:

            for skill in skill_keywords:

                if skill.lower() in resume_text.lower():

                    found.append(skill)

            if found:

                keywords = ", ".join(found)

            else:

                keywords = "No important keywords found."

    return render_template(
        'keyword_optimizer.html',
        keywords=keywords
    )

@app.route('/grammar-checker', methods=['GET', 'POST'])
def grammar_checker():

    corrected_text = ""

    if request.method == 'POST':

        resume_text = request.form.get('resume_text')

        if resume_text:

            corrected_text = resume_text

            # Grammar improvements
            corrected_text = corrected_text.replace(" i ", " I ")
            corrected_text = corrected_text.replace("python", "Python")
            corrected_text = corrected_text.replace("flask", "Flask")
            corrected_text = corrected_text.replace("html", "HTML")
            corrected_text = corrected_text.replace("css", "CSS")
            corrected_text = corrected_text.replace("javascript", "JavaScript")

            corrected_text = corrected_text.replace(
                "I created AI job portal",
                "I created an AI Job Portal"
            )

            corrected_text = corrected_text.replace(
                "i know",
                "I know"
            )

    return render_template(
        'grammar_checker.html',
        corrected_text=corrected_text
    )

@app.route("/admin")
def admin():

    return render_template(
        "admin.html"
    )

@app.route('/resume-builder', methods=['GET', 'POST'])
def resume_builder():

    resume = None

    if request.method == 'POST':

        name = request.form['name']
        skills = request.form['skills']
        education = request.form['education']
        experience = request.form['experience']

        resume = {
            'name': name,
            'skills': skills,
            'education': education,
            'experience': experience
        }

    return render_template(
        'resume_builder.html',
        resume=resume
    )

@app.route("/mock-interview", methods=["GET", "POST"])
def mock_interview():

    interview_questions = [

        "Tell me about yourself",

        "Why should we hire you?",

        "What are your strengths?",

        "Explain your Python experience",

        "What are your weaknesses?",

        "Why do you want this job?"
    ]

    question_no = int(request.args.get("q", 0))

    if question_no >= len(interview_questions):

        return render_template(
            "mock_interview.html",
            completed=True
        )

    current_question = interview_questions[question_no]

    if request.method == "POST":

        next_question = question_no + 1

        return redirect(
            url_for(
                "mock_interview",
                q=next_question
            )
        )

    return render_template(

        "mock_interview.html",

        question=current_question,

        question_no=question_no,

        total_questions=len(interview_questions),

        completed=False
    )

#------------ Run App-------------------#

if __name__ == "__main__":
    app.run(debug=True)