import os
from pymongo import MongoClient, ASCENDING
from pymongo.errors import PyMongoError
from bson import ObjectId

MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = "university_management"

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[DB_NAME]
students = db["students"]
courses = db["courses"]
enrollments = db["enrollments"]

def setup_indexes():
    students.create_index([("student_id", ASCENDING)], unique=True)
    students.create_index([("email", ASCENDING)], unique=True)
    courses.create_index([("course_code", ASCENDING)], unique=True)
    enrollments.create_index([("student_id", ASCENDING), ("course_code", ASCENDING)], unique=True)

def add_student():
    student_id = input("Student ID: ").strip()
    name = input("Student name: ").strip()
    email = input("Email: ").strip()
    department = input("Department: ").strip()
    if not all([student_id, name, email, department]):
        print("All fields are required.")
        return
    try:
        students.insert_one({
            "student_id": student_id,
            "name": name,
            "email": email,
            "department": department
        })
        print("Student added successfully.")
    except PyMongoError as exc:
        print(f"Could not add student: {exc}")

def add_course():
    code = input("Course code: ").strip().upper()
    title = input("Course title: ").strip()
    credits_text = input("Credit hours: ").strip()
    try:
        credits = int(credits_text)
        if not code or not title or credits <= 0:
            raise ValueError
        courses.insert_one({"course_code": code, "title": title, "credit_hours": credits})
        print("Course added successfully.")
    except ValueError:
        print("Enter a valid course code, title and positive credit hours.")
    except PyMongoError as exc:
        print(f"Could not add course: {exc}")

def enroll_student():
    student_id = input("Student ID: ").strip()
    course_code = input("Course code: ").strip().upper()
    student = students.find_one({"student_id": student_id})
    course = courses.find_one({"course_code": course_code})
    if not student:
        print("Student not found. Add the student first.")
        return
    if not course:
        print("Course not found. Add the course first.")
        return
    try:
        enrollments.insert_one({
            "student_id": student_id,
            "course_code": course_code,
            "status": "Enrolled"
        })
        print("Enrollment completed successfully.")
    except PyMongoError as exc:
        print(f"Could not enroll student: {exc}")

def list_students():
    print("\n--- STUDENTS ---")
    for item in students.find().sort("student_id", ASCENDING):
        print(f'{item["student_id"]} | {item["name"]} | {item["email"]} | {item["department"]}')

def list_courses():
    print("\n--- COURSES ---")
    for item in courses.find().sort("course_code", ASCENDING):
        print(f'{item["course_code"]} | {item["title"]} | {item["credit_hours"]} credit hours')

def student_enrollments():
    student_id = input("Enter Student ID: ").strip()
    pipeline = [
        {"$match": {"student_id": student_id}},
        {"$lookup": {
            "from": "courses",
            "localField": "course_code",
            "foreignField": "course_code",
            "as": "course"
        }},
        {"$unwind": {"path": "$course", "preserveNullAndEmptyArrays": True}},
        {"$project": {
            "_id": 0,
            "student_id": 1,
            "course_code": 1,
            "course_title": "$course.title",
            "credit_hours": "$course.credit_hours",
            "status": 1
        }}
    ]
    results = list(enrollments.aggregate(pipeline))
    if not results:
        print("No enrollments found for this student.")
    for row in results:
        print(row)

def department_report():
    pipeline = [
        {"$group": {"_id": "$department", "total_students": {"$sum": 1}}},
        {"$sort": {"total_students": -1}}
    ]
    print("\n--- STUDENTS BY DEPARTMENT ---")
    for row in students.aggregate(pipeline):
        print(f'{row["_id"]}: {row["total_students"]} student(s)')

def delete_student():
    student_id = input("Student ID to delete: ").strip()
    result = students.delete_one({"student_id": student_id})
    if result.deleted_count:
        enrollments.delete_many({"student_id": student_id})
        print("Student and related enrollments deleted.")
    else:
        print("Student not found.")

def menu():
    try:
        client.admin.command("ping")
        setup_indexes()
        print(f"Connected to MongoDB database: {DB_NAME}")
    except PyMongoError as exc:
        print(f"MongoDB connection failed: {exc}")
        print("Start MongoDB or check your MONGODB_URI.")
        return

    while True:
        print("""
===== UNIVERSITY STUDENT MANAGEMENT SYSTEM =====
1. Add student
2. Add course
3. Enroll student in course
4. View all students
5. View all courses
6. View a student's enrollments (Aggregation + $lookup)
7. Student count by department (Aggregation)
8. Delete student
0. Exit
""")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_student()
        elif choice == "2":
            add_course()
        elif choice == "3":
            enroll_student()
        elif choice == "4":
            list_students()
        elif choice == "5":
            list_courses()
        elif choice == "6":
            student_enrollments()
        elif choice == "7":
            department_report()
        elif choice == "8":
            delete_student()
        elif choice == "0":
            print("Program closed.")
            break
        else:
            print("Invalid option. Try again.")

if __name__ == "__main__":
    menu()
