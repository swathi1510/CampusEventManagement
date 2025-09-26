# CAMPUS EVENT MANAGEMENT PLATFORM

## Project Overview
This project is a prototype API based System for managing the college events like either technical or cultural.

-Using this platform College staff as well as student clubs can create events.

-This is very helpful for students to register,mark attendance and submit their feedback at one platform.

-The admins can generate reports based on the students participation,feedback and event popularity.

-This system is built using "Flask" and "SQLite".

---

## Technology Stack
- Backend: Python + Flask
- Database : SQLite
- API Testing : Postman

---

## Features
1. **College management**
- Add new Colleges
- List all Colleges

2. **Student Management**
- Add new Students
- Fetch Student details using ID

3. **Event Management**
- Creating new events
- List of events

4. **Registration**
- Preventing duplicate registrations
- Registering a student for an event

5. **Attendance**
- Marking attendance only for those who have registered for the event

6. **Feedback**
- Rating an event and optional comment
- This will be open for those whose attendance is marked

7. **Reports**
- Event popularity will be sorted by number of registrations
- Student participation will be calculated based on list of event attended
- list of top 3 active students will be display
- Percentage of attendance per event
- Average feedback score for each event

---

## Database Schema

- **College:** college_id, name, location
- **Student:** student_id, name, roll_no, email, college_id
- **Event:** event_id, name, type, date, status, college_id
- **Registration:** registration_id, student_id, event_id
- **Attendance:** attendance_id, student_id, event_id, attended
- **Feedback:** feedback_id, student_id, event_id, rating, comment

---

## Setup Instructions
- Install flask: pip install flask
- Run flask app: python app.py
- Import the Postman collection(After importing make sure everything is marked and sorted-then run the collection)
- Use APIs starting at  http://127.0.0.1:5000/
- For particular API you may continue as base_url/(student,colleges...)

---

## Assumptions
- Each college manages it's own events.
- A student can register only once for an event.
- Attendance will be mark for those who registered for the event.
- Only after marking of an attendance students re able to provide feedback.
- Cancelled events are not included in reports.
