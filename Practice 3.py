import sys
from copy import deepcopy
import qrcode
import time
import cv2
from pyzbar.pyzbar import decode
import winsound
import datetime
import random
import json

enrolled_students = {}
today_attendance = {}
date = datetime.date.today()
data_enrolled_students = "enrolled_students.json"
data_attendance_taken = f"{date}.json"

def load_students_to_memory():
    global today_attendance
    today_attendance = deepcopy(enrolled_students)
    print("> Student data loaded successfully")

def write_enrolled_students():
    with open(data_enrolled_students, "w") as json_file:
        json.dump(enrolled_students, json_file, indent=4)
        print("> File created successfully")

def write_current_attendance():
    try:
        with open(data_attendance_taken, "x") as json_file:
            json.dump(today_attendance, json_file, indent=4)
            print("> Attendance saved successfully")
    except FileExistsError:
        print("> Attendance for today already taken")

def startup():
    global enrolled_students
    while True:
        try:
            with open(data_enrolled_students, "r") as json_file:
                enrolled_students = json.load(json_file)
                print("> File loaded successfully")
                load_students_to_memory()
                break
        except FileNotFoundError:
            write_enrolled_students()
        except json.decoder.JSONDecodeError:
            print("> Decode error: file might be corrupted. Creating empty file")
            write_enrolled_students()

def get_user_input(prompt):
    user_input = input(f"{prompt}")

    if user_input.isdecimal():
        user_input = int(user_input)

    return user_input

def generate_qr(student_id):
    student_id = str(student_id)
    filename = f"{student_id}_{enrolled_students[student_id]["name"]}"
    img = qrcode.make(student_id)
    img.save(f"{filename}.jpg")
    print(f"> Student QR Code Generated: {student_id} - {enrolled_students[student_id]["name"]}")

def read_qr():
    print("> Press 'X' or close the window to exit")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open video stream.")
        return

    cap.set(cv2.CAP_PROP_EXPOSURE, 0)

    window_title = 'Nigga Management System - Reader'
    cv2.namedWindow(window_title, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_title, cv2.WND_PROP_TOPMOST, 1)

    while True:
        ret, frame = cap.read()

        if not ret:
            print("Error: Failed to grab frame.")
            break

        frame = cv2.flip(frame, 1)
        decoded_objects = decode(frame)

        for obj in decoded_objects:
            student_id = str(obj.data.decode('utf-8'))
            if validate_student(student_id):
                if today_attendance[student_id]["attendance"]:
                    print("> Student already added")
                else:
                    today_attendance[str(student_id)]["attendance"] = True
                    print(f"> {student_id}: {today_attendance[str(student_id)]["name"]} added")
            else:
                print("> Student not found")

            winsound.Beep(1000, 300)
            time.sleep(1)

        cv2.imshow(window_title, frame)
        if cv2.waitKey(1) & 0xFF == ord('x'):
            break
        if cv2.getWindowProperty(window_title, cv2.WND_PROP_VISIBLE) < 1:
            break

    cap.release()
    cv2.destroyAllWindows()

def add_student():
    print("> WARNING: adding or removing students will destroy previous attendance records. Proceed with caution")
    while True:
        while True:
            student_id = str(generate_id())
            if validate_student(student_id):
                continue
            else:
                break
        try:
            name = get_user_input("Enter student name: ").title()
            section = get_user_input("Enter student section: ").upper()

            print("> Is this information correct?")
            print(f"{student_id}: {name} - {section}")

            while True:
                match get_user_input("Press Y to continue or N to edit: ").upper():
                    case "Y":
                        enrolled_students[student_id] = {
                            "name": name,
                            "section": section,
                            "attendance": False
                        }
                        print(f"> Student {student_id} - {name} added successfully")
                        generate_qr(student_id)
                        load_students_to_memory()
                        input("Press enter to continue")
                        return
                    case "N":
                        break
                    case _:
                        print("> Please enter a valid option")
        except AttributeError:
            print("> Name & Section cannot numerical values")

def remove_students():
    print("> WARNING: adding or removing students will destroy previous attendance records. Proceed with caution")
    while True:
        try:
            student_id = str(get_user_input("Enter 6 digit student ID: "))
            if validate_student_id_len(student_id):
                if validate_student(student_id):
                    del enrolled_students[student_id]
                    print("> Student deleted successfully.")
                    load_students_to_memory()
                    input("> Press enter to continue")
                    break
                else:
                    print("> Student does not exist")
            else:
                print("> Student ID should be 6 digits")
        except ValueError:
            print("Please enter a numerical value")

def validate_student_id_len(student_id):
    if len(str(student_id)) == 6:
        return True
    else:
        return False

def validate_student(student_id):
    if student_id in enrolled_students:
        return True
    else:
        return False

def view_attendance_current():
    print("------------------------------")
    print(date)
    total_students = 0
    present_students = 0
    for student_id, details in today_attendance.items():
        if details["attendance"]:
            status = "Present"
            present_students += 1
        else:
            status = "Absent"
        total_students += 1
        print(f"{student_id}: {details["name"]} - {details["section"]} | {status}")

    print(f"{present_students}/{total_students} students present")

def view_attendance_menu():
    while True:
        print("------------------------------")
        print("1. View current attendance \n2. Exit")
        # TODO: Fix menu sorting
        match get_user_input("Enter your choice: "):
            case 1:
                view_attendance_current()
            case 2:
                break
            case 3:
                view_attendance_recent()
            case _:
                print("Please enter a valid option")

#TODO: make recent view
def view_attendance_recent():
    pass

def generate_id():
    ran_gen_id = random.randint(100000, 999999)
    return str(ran_gen_id)

startup()

def main():
    while True:
        print("------------------------------")
        print("1. Take Attendance \n2. View Attendance \n3. Add Student \n4. Remove Student \n5. Exit")

        match get_user_input("Enter your choice: "):
            case 1:
                read_qr()
            case 2:
                view_attendance_menu()
            case 3:
                add_student()
            case 4:
                remove_students()
            case 5:
                write_enrolled_students()
                write_current_attendance()
                sys.exit()
            case _:
                print("Please enter a valid option")

if __name__ == '__main__':
    main()