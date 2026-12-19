# University Student Management System (ADBMS)

A Python + MongoDB command-line project for managing university students, courses and enrollments.

## Features
- Add and list students
- Add and list courses
- Enroll students in courses
- View course details for a student using MongoDB `$lookup`
- Department-wise student report using `$group`
- Delete a student and their related enrollments
- Unique indexes to prevent duplicate IDs, emails and enrollments

## Database design
- `students`: `student_id`, `name`, `email`, `department`
- `courses`: `course_code`, `title`, `credit_hours`
- `enrollments`: `student_id`, `course_code`, `status`

The enrollment collection references students and courses by their unique IDs/codes.

## Requirements
- Python 3.10+
- MongoDB Community Server running locally, or a MongoDB Atlas connection string
- Python package listed in `requirements.txt`

## Run on Windows (Command Prompt)
```cmd
cd path\to\University_Student_Management_System
python -m pip install -r requirements.txt
python main.py
```

If the `python` command is not recognized, use the full path to your Python executable.

For MongoDB Atlas, set the environment variable before running:
```cmd
set MONGODB_URI=mongodb+srv://YOUR_USER:YOUR_PASSWORD@YOUR_CLUSTER/
python main.py
```
Do not publish your real database password or connection string on GitHub.

## Suggested test sequence
1. Add a student (e.g. STU001).
2. Add a course (e.g. ADBMS101).
3. Enroll STU001 in ADBMS101.
4. View all students and courses.
5. Select option 6 and enter STU001 to test `$lookup`.
6. Select option 7 to test the aggregation report.

## ADBMS concepts demonstrated
CRUD, document collections, referencing, aggregation pipeline (`$match`, `$lookup`, `$unwind`, `$project`, `$group`, `$sort`) and indexing.
