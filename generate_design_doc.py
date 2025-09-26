from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()
pdf.set_font("Arial", "B", 16)
pdf.cell(0, 10, "Campus Event Management System - Design Document", ln=True, align="C")

pdf.set_font("Arial", "", 12)
pdf.ln(10)
pdf.multi_cell(0, 8, """1. Project Overview
The Campus Event Management System is a prototype API-based system designed to manage events in colleges.
It supports college registration, student registration, event creation, attendance, feedback, and reports generation.
Scale: ~50 colleges, ~500 students per college, ~20 events per semester.""")

pdf.ln(5)
pdf.multi_cell(0, 8, """2. Data to Track
- College: college_id, name, location
- Student: student_id, name, roll_no, email, college_id
- Event: event_id, name, type, date, status, college_id
- Registration: registration_id, student_id, event_id
- Attendance: attendance_id, student_id, event_id, attended
- Feedback: feedback_id, student_id, event_id, rating, comment""")

pdf.ln(5)
pdf.multi_cell(0, 8, """3. Database Schema
ER Diagram:
College (college_id PK)
    |
    |---< Student (student_id PK, college_id FK)
    |
    |---< Event (event_id PK, college_id FK)
            |
            |---< Registration (registration_id PK, student_id FK, event_id FK)
            |---< Attendance (attendance_id PK, student_id FK, event_id FK)
            |---< Feedback (feedback_id PK, student_id FK, event_id FK)""")

pdf.ln(5)
pdf.multi_cell(0, 8, """4. API Design
Example Endpoints:
- GET / -> API Home
- POST /colleges -> Add College
- POST /students -> Add Student
- POST /events -> Create Event
- POST /register -> Register Student
- POST /attendance -> Mark Attendance
- POST /feedback -> Submit Feedback
- GET /reports/popularity -> Event Popularity
- GET /reports/student/<id> -> Student Participation
- GET /reports/top-students -> Top 3 Active Students""")

pdf.ln(5)
pdf.multi_cell(0, 8, """5. Workflows
Student Registration -> Attendance -> Feedback -> Reports
Admin fetches reports via GET endpoints""")

pdf.ln(5)
pdf.multi_cell(0, 8, """6. Assumptions & Edge Cases
- Unique email and roll number for students
- Duplicate registration prevented
- One attendance record per student per event
- One feedback per student per event
- Only active events counted in reports
- Data separated by college_id""")

pdf.ln(5)
pdf.multi_cell(0, 8, """7. Bonus Features
- Report filtering by event type
- Top 3 most active students
- Automated unique emails in Postman
- Flexible reports via GET query parameters""")

pdf.output("DesignDocument.pdf")
print("DesignDocument.pdf created successfully!")
