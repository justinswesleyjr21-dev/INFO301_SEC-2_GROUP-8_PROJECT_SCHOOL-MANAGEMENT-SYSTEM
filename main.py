# =====================================================================
# INFO 301 SECTION 2 - FINAL PROJECT
# PROJECT TITLE: SCHOOL MANAGEMENT SYSTEM (CONSOLE APPLICATION)
# SUBMISSION DEADLINE: MAY 29, 2026
# =====================================================================

import json
import os
from datetime import datetime

DATA_FILE = "school_data.json"

class SchoolManagementSystem:

    def __init__(self):
        # Initialize internal JSON data storage tracking structures
        self.data = {
            "students": [],      # ID, Name, Grade, Date of Birth, Gender, Phone
            "teachers": [],      # ID, Name, Qualification, Subject, Phone, Grade
            "subjects": [],      # Code, Name, Grade
            "grades": [],        # Explicit master list of valid system grades
            "enrollments": [],   # Student_ID, Grade, Semester
            "scores": []         # Student_ID, Teacher_ID, Subject, Semester, Score
        }
        self.load_data()

    # =================================================================
    # REQUIREMENT 8: DATA PERSISTENCE ENGINE (JSON)
    # =================================================================
    def load_data(self):
        """Loads saved data from the JSON file into the system memory cache."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as file:
                    loaded = json.load(file)
                    for key in self.data.keys():
                        if key in loaded:
                            self.data[key] = loaded[key]
                print(f"[SYSTEM] Data successfully loaded from '{DATA_FILE}'.")
            except Exception:
                print("[SYSTEM WARNING] Data file format corrupted. Starting with an empty database.")
        else:
            print(f"[SYSTEM] '{DATA_FILE}' not found. Initializing empty runtime cache.")

    def save_data(self):
        """Saves current memory tracking data down to the disk storage file."""
        try:
            with open(DATA_FILE, "w") as file:
                json.dump(self.data, file, indent=4)
            return True
        except IOError:
            print("[SYSTEM ERROR] Failed to write changes to file.")
            return False

    # =================================================================
    # REQUIREMENT 9: INPUT VALIDATION ENGINE
    # =================================================================
    def get_validated_input(self, prompt):
        """Prevents blank inputs for mandatory text fields."""
        while True:
            user_input = input(prompt).strip()
            if user_input:
                return user_input
            print("[Validation Error] Input field cannot be left empty.")

    def get_numeric_id(self, prompt):
        """Ensures that user identification codes are strictly numeric."""
        while True:
            id_val = self.get_validated_input(prompt)
            if id_val.isdigit():
                return id_val
            print("[Validation Error] Identification keys must be entirely numeric digits.")

    def get_validated_date(self, prompt):
        """Ensures chronological date input matches proper YYYY-MM-DD formatting."""
        while True:
            date_str = self.get_validated_input(prompt)
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
                return date_str
            except ValueError:
                print("[Validation Error] Please write the date using format: YYYY-MM-DD")

    def get_validated_score(self, prompt):
        """Traps grade score values to confirm they are numerical floats between 0 and 100."""
        while True:
            try:
                val = float(self.get_validated_input(prompt))
                if 0 <= val <= 100:
                    return val
                print("[Validation Error] Score value must be between 0 and 100.")
            except ValueError:
                print("[Validation Error] Invalid number format entered.")

    # =================================================================
    # REQUIREMENT 1: STUDENT MANAGEMENT MODULE
    # =================================================================
    def student_menu(self):
        while True:
            print("\n-------------------------------")
            print("   STUDENT DIRECTORY SUBMENU   ")
            print("-------------------------------")
            print("1. Add New Student Record")
            print("2. View All Registered Students")
            print("3. Update Student Information")
            print("4. Delete a Student Profile")
            print("5. Search Student by ID")
            print("0. Return to Main Menu")
            
            choice = input("Select an option: ").strip()
            if choice == "1": self.add_student()
            elif choice == "2": self.view_students()
            elif choice == "3": self.update_student()
            elif choice == "4": self.delete_student()
            elif choice == "5": self.search_student()
            elif choice == "0": break
            else: print("[Invalid Selection] Please choose a valid submenu option.")

    def add_student(self):
        print("\n--- Add New Student Record ---")
        sid = self.get_numeric_id("Enter Student ID (Numeric Only): ")
        
        if any(s['id'] == sid for s in self.data["students"]):
            print(f"[Error] Primary Key conflict: Student ID '{sid}' already exists.")
            return
            
        name = self.get_validated_input("Enter Full Name: ")
        grade = self.get_validated_input("Enter Grade Level (e.g., Grade 10): ")
        dob = self.get_validated_date("Enter Date of Birth (YYYY-MM-DD): ")
        gender = self.get_validated_input("Enter Gender: ")
        phone = self.get_validated_input("Enter Phone Number: ")

        self.data["students"].append({
            "id": sid, "name": name, "grade": grade, "dob": dob, "gender": gender, "phone": phone
        })
        self.save_data()
        print(f"[Success] Student profile created for '{name}'.")

    def view_students(self):
        print("\n========================= REGISTERED STUDENTS =========================")
        if not self.data["students"]:
            print("No active student records found in memory database.")
            return
        for s in self.data["students"]:
            print(f"ID: {s['id']:<8} | Name: {s['name']:<20} | Class: {s['grade']:<10} | DOB: {s['dob']} | Sex: {s['gender']:<6} | Ph: {s['phone']}")

    def update_student(self):
        print("\n--- Update Student Information ---")
        sid = self.get_numeric_id("Enter Student ID to update: ")
        for s in self.data["students"]:
            if s['id'] == sid:
                print(f"Modifying record for {s['name']}. Leave blank to preserve current data.")
                name = input(f"New Name [{s['name']}]: ").strip()
                grade = input(f"New Grade [{s['grade']}]: ").strip()
                dob = input(f"New DOB [{s['dob']}]: ").strip()
                gender = input(f"New Gender [{s['gender']}]: ").strip()
                phone = input(f"New Phone [{s['phone']}]: ").strip()

                if name: s['name'] = name
                if grade: s['grade'] = grade
                if dob:
                    try:
                        datetime.strptime(dob, "%Y-%m-%d")
                        s['dob'] = dob
                    except ValueError:
                        print("[Warning] Bad date format. Restoring default field.")
                if gender: s['gender'] = gender
                if phone: s['phone'] = phone
                
                self.save_data()
                print("[Success] Record updated successfully.")
                return
        print("[Error] Student ID matching that descriptor not found.")

    def delete_student(self):
        print("\n--- Delete Student Profile ---")
        sid = self.get_numeric_id("Enter Student ID to remove: ")
        for s in self.data["students"]:
            if s['id'] == sid:
                self.data["students"].remove(s)
                # Cascading relational cleanups across dataset arrays to prevent broken links
                self.data["enrollments"] = [e for e in self.data["enrollments"] if e['student_id'] != sid]
                self.data["scores"] = [sc for sc in self.data["scores"] if sc['student_id'] != sid]
                self.save_data()
                print("[Success] Target profile and cascading data layers removed completely.")
                return
        print("[Error] Student ID not found.")

    def search_student(self):
        print("\n--- Search Student Record ---")
        sid = self.get_numeric_id("Enter Student ID: ")
        for s in self.data["students"]:
            if s['id'] == sid:
                print(f"\n[FOUND RECORD]\nID: {s['id']}\nName: {s['name']}\nClass: {s['grade']}\nDOB: {s['dob']}\nGender: {s['gender']}\nPhone: {s['phone']}")
                return
        print("[Error] No student profile tracking that ID key.")

    # =================================================================
    # REQUIREMENT 2: TEACHER MANAGEMENT MODULE
    # =================================================================
    def teacher_menu(self):
        while True:
            print("\n-------------------------------")
            print("   TEACHER REGISTRY SUBMENU    ")
            print("-------------------------------")
            print("1. Add New Teacher Record")
            print("2. Assign Teacher to Grade Level")
            print("3. View and Update Teacher Registers")
            print("4. Delete a Teacher Profile")
            print("0. Return to Main Menu")
            
            choice = input("Select an option: ").strip()
            if choice == "1": self.add_teacher()
            elif choice == "2": self.assign_teacher_grade()
            elif choice == "3": self.view_update_teacher()
            elif choice == "4": self.delete_teacher()
            elif choice == "0": break
            else: print("[Invalid Selection] Please choose a valid submenu option.")

    def add_teacher(self):
        print("\n--- Register Faculty Profile ---")
        tid = self.get_numeric_id("Enter Teacher ID (Numeric Only): ")
        if any(t['id'] == tid for t in self.data["teachers"]):
            print("[Error] Teacher ID entry already exists on system records.")
            return
        name = self.get_validated_input("Enter Full Name: ")
        qual = self.get_validated_input("Enter Qualification: ")
        subject = self.get_validated_input("Enter Teaching Subject: ")
        phone = self.get_validated_input("Enter Phone Number: ")

        self.data["teachers"].append({
            "id": tid, "name": name, "qualification": qual, "subject": subject, "phone": phone, "grade": "Unassigned"
        })
        self.save_data()
        print(f"[Success] Teacher record saved for '{name}'.")

    def assign_teacher_grade(self):
        print("\n--- Assign Instructor to Grade Track ---")
        tid = self.get_numeric_id("Enter Teacher ID: ")
        for t in self.data["teachers"]:
            if t['id'] == tid:
                grade = self.get_validated_input("Enter Class Grade Target: ")
                t['grade'] = grade
                self.save_data()
                print(f"[Success] Teacher '{t['name']}' assigned to manage '{grade}'.")
                return
        print("[Error] Teacher record matching that key not found.")

    def view_update_teacher(self):
        print("\n========================= FACULTY DIRECTORY =========================")
        if not self.data["teachers"]:
            print("No teacher records found in database cache.")
            return
        for t in self.data["teachers"]:
            print(f"ID: {t['id']:<6} | Name: {t['name']:<18} | Qual: {t['qualification']:<15} | Subject: {t['subject']:<12} | Ph: {t['phone']:<11} | Class: {t['grade']}")
        
        print("\nDo you want to edit a teacher's record? (y/n)")
        if input("> ").strip().lower() == 'y':
            tid = self.get_numeric_id("Enter Teacher ID: ")
            for t in self.data["teachers"]:
                if t['id'] == tid:
                    name = input(f"New Name [{t['name']}]: ").strip()
                    qual = input(f"New Qual [{t['qualification']}]: ").strip()
                    subj = input(f"New Subject [{t['subject']}]: ").strip()
                    phone = input(f"New Phone [{t['phone']}]: ").strip()

                    if name: t['name'] = name
                    if qual: t['qualification'] = qual
                    if subj: t['subject'] = subj
                    if phone: t['phone'] = phone
                    
                    self.save_data()
                    print("[Success] Teacher file updated.")
                    return
            print("[Error] Teacher profile not found.")

    def delete_teacher(self):
        print("\n--- Drop Instructor Profile ---")
        tid = self.get_numeric_id("Enter Teacher ID: ")
        for t in self.data["teachers"]:
            if t['id'] == tid:
                self.data["teachers"].remove(t)
                self.save_data()
                print("[Success] Teacher deleted from system index.")
                return
        print("[Error] Teacher not found.")

    # =================================================================
    # REQUIREMENTS 3 & 4: ACADEMICS OPERATIONS (SUBJECTS & GRADES)
    # =================================================================
    def academics_menu(self):
        while True:
            print("\n-------------------------------")
            print("    ACADEMIC CORES SUBMENU     ")
            print("-------------------------------")
            print("1. Add New Course Subject")
            print("2. View All Course Subjects")
            print("3. Bind Subject to Grade Level")
            print("4. Add New Grade Structure Layer")
            print("5. View All System Configuration Grades")
            print("6. Update Grade Tier Label")
            print("7. Delete a Grade Level")
            print("0. Return to Main Menu")
            
            choice = input("Select an option: ").strip()
            if choice == "1": self.add_subject()
            elif choice == "2": self.view_subjects()
            elif choice == "3": self.assign_subject_grade()
            elif choice == "4": self.add_grade()
            elif choice == "5": self.view_grades()
            elif choice == "6": self.update_grade()
            elif choice == "7": self.delete_grade()
            elif choice == "0": break
            else: print("[Invalid Selection] Please choose a valid submenu option.")

    def add_subject(self):
        code = self.get_validated_input("Enter Unique Subject Code (e.g., SUB001): ")
        if any(sub['code'] == code for sub in self.data["subjects"]):
            print("[Error] Subject code already assigned to another track.")
            return
        name = self.get_validated_input("Enter Subject Title: ")
        self.data["subjects"].append({"code": code, "name": name, "grade": "Unassigned"})
        self.save_data()
        print(f"[Success] Subject object framework saved for '{name}'.")

    # FIX HERE: This is the updated loop that resolves your exact KeyError!
    def view_subjects(self):
        print("\n========================= COURSE SUBJECT MATRIX =========================")
        if not self.data["subjects"]:
            print("No mapped subject entries detected.")
            return
        for s in self.data["subjects"]:
            grd = s["grade"] if "grade" in s and s["grade"] else "Unassigned"
            print(f"Code: {s['code']:<10} | Course Title: {s['name']:<25} | Class Level: {grd}")

    # FIX HERE: This is the modified code block to replace your exact highlighted lines!
    def assign_subject_grade(self):
        code = self.get_validated_input("Enter Target Subject Code: ")
        for s in self.data["subjects"]:
            if s['code'] == code:
                grade = self.get_validated_input("Enter Grade Class Level to bind: ")
                s['grade'] = grade
                self.save_data()
                print(f"[Success] '{s['name']}' successfully bound to '{grade}'.")
                return
        print("[Error] Target subject matching code key not found.")

    def add_grade(self):
        grade = self.get_validated_input("Enter structural tier title (e.g., Grade 10): ")
        if grade in self.data["grades"]:
            print("[Error] Structural layer label already tracked in system configurations.")
            return
        self.data["grades"].append(grade)
        self.save_data()
        print(f"[Success] Academic grade framework layer registered for '{grade}'.")

    def view_grades(self):
        print("\n====================== VALID SYSTEM GRADES ======================")
        if not self.data["grades"]:
            print("Zero grade layers mapped in system files.")
            return
        for g in self.data["grades"]:
            print(f" -> {g}")

    def update_grade(self):
        old_grade = self.get_validated_input("Enter precise Grade title target to change: ")
        if old_grade in self.data["grades"]:
            new_grade = self.get_validated_input("Enter new Grade descriptor label: ")
            idx = self.data["grades"].index(old_grade)
            self.data["grades"][idx] = new_grade
            self.save_data()
            print("[Success] Global structure configuration adapted cleanly.")
            return
        print("[Error] Target label match failed.")

    def delete_grade(self):
        grade = self.get_validated_input("Enter Grade label to drop: ")
        if grade in self.data["grades"]:
            self.data["grades"].remove(grade)
            self.save_data()
            print(f"[Success] Class framework structural layer deleted.")
            return
        print("[Error] Target label match failed.")

    # =================================================================
    # REQUIREMENTS 5 & 6: REGISTRATION & PERFORMANCES (ENROLLMENT & MARKS)
    # =================================================================
    def enrollment_score_menu(self):
        while True:
            print("\n-------------------------------")
            print("   REGISTRATION & EVALUATION   ")
            print("-------------------------------")
            print("1. Enroll Student Into Class Grade Level")
            print("2. Check Student Enrollment History")
            print("3. Post Academic Evaluation Performance Marks")
            print("4. Render Global Grade Book Database Log")
            print("5. Filter Grade Books by Student ID")
            print("6. Filter Grade Books by Instructor Teacher ID")
            print("0. Return to Main Menu")
            
            choice = input("Select an option: ").strip()
            if choice == "1": self.enroll_student()
            elif choice == "2": self.view_enrollment_history()
            elif choice == "3": self.post_score()
            elif choice == "4": self.view_all_scores()
            elif choice == "5": self.view_student_scores()
            elif choice == "6": self.view_teacher_scores()
            elif choice == "0": break
            else: print("[Invalid Selection] Please choose a valid submenu option.")

    def enroll_student(self):
        sid = self.get_numeric_id("Enter Student ID: ")
        if not any(s['id'] == sid for s in self.data["students"]):
            print("[Error] Matriculation blocked: Target student row profile not tracked.")
            return
        grade = self.get_validated_input("Enter Target Grade Level Alignment: ")
        semester = self.get_validated_input("Enter Academic Semester Block (e.g., First Semester): ")

        if any(e['student_id'] == sid and e['grade'] == grade and e['semester'] == semester for e in self.data["enrollments"]):
            print("[Validation Error] Duplicate enrollment record detected. Entry blocked.")
            return

        self.data["enrollments"].append({"student_id": sid, "semester": semester, "grade": grade})
        self.save_data()
        print("[Success] Matriculation framework matrix registered successfully.")

    def view_enrollment_history(self):
        sid = self.get_numeric_id("Enter Student ID: ")
        print(f"\n--- Matriculation Path Indicators for ID: {sid} ---")
        matches = [e for e in self.data["enrollments"] if e['student_id'] == sid]
        if not matches:
            print("No chronological enrollment data logs matched to that query profile.")
            return
        for m in matches:
            print(f"Bound Level: {m['grade']:<15} | Evaluation Block Term: {m['semester']}")

    def post_score(self):
        sid = self.get_numeric_id("Enter Student ID: ")
        if not any(s['id'] == sid for s in self.data["students"]):
            print("[Error] Score posting blocked: Student does not exist.")
            return
            
        tid = self.get_numeric_id("Enter Evaluator Teacher ID: ")
        if not any(t['id'] == tid for t in self.data["teachers"]):
            print("[Error] Score posting blocked: Teacher does not exist.")
            return

        subject = self.get_validated_input("Enter Subject Course Title String: ")
        semester = self.get_validated_input("Enter Target Academic Term: ")
        score_val = self.get_validated_score("Enter Numerical Score (0-100): ")

        self.data["scores"].append({
            "student_id": sid, "teacher_id": tid, "subject": subject, "semester": semester, "score": score_val
        })
        self.save_data()
        print("[Success] Academic score logged smoothly into systemic indexes.")

    def view_all_scores(self):
        print("\n========================= HISTORICAL GRADEBOOK LOGS =========================")
        if not self.data["scores"]:
            print("No testing evaluation entries found in data file records.")
            return
        for s in self.data["scores"]:
            print(f"Student: {s['student_id']:<8} | Instructor: {s['teacher_id']:<6} | Subject: {s['subject']:<15} | Term: {s['semester']:<15} | Score: {s['score']}%")

    def view_student_scores(self):
        sid = self.get_numeric_id("Enter Target Student ID: ")
        print(f"\n========================= PERFORMANCE RECORDS FOR {sid} =========================")
        matches = [s for s in self.data["scores"] if s['student_id'] == sid]
        if not matches:
            print("No recorded performance metrics mapped to that profile index placeholder.")
            return
        for m in matches:
            print(f"Subject Track: {m['subject']:<15} | Evaluation Term: {m['semester']:<15} | Score: {m['score']}% (Checked by: {m['teacher_id']})")

    def view_teacher_scores(self):
        tid = self.get_numeric_id("Enter Instructor Faculty Teacher ID: ")
        teacher = next((t for t in self.data["teachers"] if t['id'] == tid), None)
        t_name = teacher['name'] if teacher else "Unknown Faculty"
        
        print(f"\n========================= MARKS DEPLOYED BY INSTRUCTOR: {t_name} ({tid}) =========================")
        matches = [s for s in self.data["scores"] if s['teacher_id'] == tid]
        if not matches:
            print("No logged evaluation metrics under that specific faculty key.")
            return
        for m in matches:
            print(f"Target Student ID: {m['student_id']:<8} | Subject: {m['subject']:<15} | Assigned Mark: {m['score']}%")

    # =================================================================
    # REQUIREMENT 7: ANALYTICS REPORTS ENGINE MODULE
    # =================================================================
    def reports_menu(self):
        while True:
            print("\n-------------------------------")
            print("   REPORTS & METRICS SUBMENU   ")
            print("-------------------------------")
            print("1. Build Class Grade Roster Ledger Summary")
            print("2. Compile Student Report Card")
            print("3. Check Infrastructure Core Count Aggregations")
            print("0. Return to Main Menu")
            
            choice = input("Select an option: ").strip()
            if choice == "1": self.report_students_by_grade()
            elif choice == "2": self.report_card()
            elif choice == "3": self.system_metrics()
            elif choice == "0": break
            else: print("[Invalid Selection] Please choose a valid submenu option.")

    def report_students_by_grade(self):
        target_grade = self.get_validated_input("Enter target Class Grade Level string: ")
        print(f"\n==================== STUDENT LEDGER ROSTER FOR: {target_grade} ====================")
        found = False
        for s in self.data["students"]:
            if s['grade'].lower() == target_grade.lower():
                print(f"ID Ref: {s['id']:<8} | Name String: {s['name']:<20} | Contact Mobile: {s['phone']}")
                found = True
        if not found:
            print("Zero structural student entries matching that category.")

    def report_card(self):
        sid = self.get_numeric_id("Enter Student ID to generate report: ")
        student_profile = next((s for s in self.data["students"] if s['id'] == sid), None)
        if not student_profile:
            print("[Error] Core student record mismatch. Search target matches 0 spaces.")
            return
        
        print("\n" + "*"*65)
        print(f"                 ACADEMIC REPORT CARD DIRECTORY              ")
        print("*"*65)
        print(f" Student Name : {student_profile['name']:<25} ID Code Ref: {student_profile['id']}")
        print(f" Class Track  : {student_profile['grade']:<25} Date of Birth: {student_profile['dob']}")
        print("-"*65)
        print(f" {'COURSE SUBJECT':<20} | {'EVALUATION TERM':<20} | {'SCORE':<7}")
        print("-"*65)
        
        student_scores = [s for s in self.data["scores"] if s['student_id'] == sid]
        if not student_scores:
            print("     --- No curriculum score matrices recorded on current cache ---")
        else:
            total = 0
            for s in student_scores:
                print(f" {s['subject']:<20} | {s['semester']:<20} | {s['score']:>5}%")
                total += s['score']
            avg = total / len(student_scores)
            print("-"*65)
            print(f" Cumulative Functional Mean Average Performance Metric: {avg:.2f}%")
        print("*"*65)

    def system_metrics(self):
        print("\n==================== APPLICATION ARCHITECTURE ARCHIVE SUMMARY ====================")
        print(f" Total Registered Students Metric : {len(self.data['students'])}")
        print(f" Total Registered Faculty Staff   : {len(self.data['teachers'])}")
        print(f" Total Available Subject Modules  : {len(self.data['subjects'])}")

    # =================================================================
    # SYSTEM CONTROLLER EXECUTIVE ENGINE
    # =================================================================
    def main_menu(self):
        while True:
            print("\n" + "="*55)
            print("        SCHOOL MANAGEMENT SYSTEMS PLATFORM MAIN MENU       ")
            print("=======================================================")
            print("1. Student Management Submenu")
            print("2. Teacher Management Submenu")
            print("3. Subjects & Academic Grades Submenu")
            print("4. Matriculation Enrollments & Assessment Submenu")
            print("5. Reporting Summaries & System Aggregations Submenu")
            print("0. Save Structural Cache Changes and Shutdown System")
            print("="*55)

            choice = input("Select a target platform execution route: ").strip()

            if choice == "1": self.student_menu()
            elif choice == "2": self.teacher_menu()
            elif choice == "3": self.academics_menu()
            elif choice == "4": self.enrollment_score_menu()
            elif choice == "5": self.reports_menu()
            elif choice == "0":
                print("\nFlushing dynamic system arrays to storage file layout structures...")
                self.save_data()
                print("Persistent operational loops decoupled safely. Lifecycle execution terminated.")
                break
            else:
                print("[Invalid Parameter] Execution pathway unrecognized. Please pick a numerical index.")

if __name__ == "__main__":
    system = SchoolManagementSystem()
    system.main_menu()