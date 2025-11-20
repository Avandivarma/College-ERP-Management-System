from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.db import transaction

from apps.accounts.models import User, Student, Faculty,HOD
from apps.academics.models import Subject, Faculty as AcademicFaculty, FacultySubject,Syllabus, LectureSchedule
from apps.attendance.models import Attendance
from apps.exams.models import IAMarks
from django.utils import timezone
import datetime



# -----------------------------------------------------------
# PUBLIC LANDING
# -----------------------------------------------------------

def dashboard_view(request):
    return render(request, 'dashboard.html')


# -----------------------------------------------------------
# STUDENT LOGIN (REG NO ONLY)
# -----------------------------------------------------------
def student_login_view(request):
    if request.method == 'POST':
        reg_no = request.POST.get('registration_number')

        try:
            user = User.objects.get(registration_number=reg_no, role='STUDENT')
            login(request, user)
            return redirect('student_dashboard')
        except User.DoesNotExist:
            messages.error(request, "Invalid Registration Number.")

    return render(request, 'accounts/student_login.html')


# -----------------------------------------------------------
# ROLE-LOGIN (EMAIL + PASSWORD)
# -----------------------------------------------------------
def role_login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)

        if user:
            login(request, user)

            if user.role == 'STUDENT':
                return redirect('student_dashboard')
            if user.role == 'FACULTY':
                return redirect('faculty_dashboard')
            if user.role == 'HOD':
                return redirect('hod_dashboard')
            if user.role == 'PRINCIPAL':
                return redirect('principal_dashboard')
            if user.role == 'MANAGEMENT':
                return redirect('management_dashboard')

            messages.error(request, "Invalid role.")
        else:
            messages.error(request, "Invalid email or password.")

    return render(request, 'accounts/role_login.html')


# -----------------------------------------------------------
# STUDENT DASHBOARD
# -----------------------------------------------------------
@login_required
def student_dashboard_view(request):
    if request.user.role != 'STUDENT':
        return redirect('role_login')

    student = request.user.student_profile

    # -----------------------------
    # OVERALL ATTENDANCE (unchanged)
    # -----------------------------
    all_records = Attendance.objects.filter(student=student).order_by('-attendance_date')

    total_sessions = 0
    present = 0

    for record in all_records:
        for status in record.sessions.values():
            total_sessions += 1
            if status == "Present":
                present += 1

    overall_percentage = round((present / total_sessions * 100), 2) if total_sessions else 0

    # -----------------------------
    # SINGLE-DATE FILTER
    # -----------------------------
    selected_date = request.GET.get("date")

    if selected_date:
        filtered_records = Attendance.objects.filter(
            student=student,
            attendance_date=selected_date
        )
    else:
        filtered_records = []  # show nothing until a date is chosen

    # IA marks (unchanged)
    ia_marks = IAMarks.objects.filter(student=student)

    return render(request, "accounts/student_dashboard.html", {
        "student": student,
        "attendance_percentage": overall_percentage,
        "attendance_records": filtered_records,
        "selected_date": selected_date,
        "ia_marks": ia_marks,

    })




# -----------------------------------------------------------
# OTHER ROLE DASHBOARDS
# -----------------------------------------------------------
@login_required
def faculty_dashboard_view(request):
    if request.user.role != "FACULTY":
        return redirect("role_login")

    faculty = request.user.faculty_profile

    # Subject assignments (keep as is)
    assignments = FacultySubject.objects.filter(faculty=faculty)

    # Lecture schedules (keep as is)
    today = timezone.localdate()
    schedules = LectureSchedule.objects.filter(faculty=faculty).order_by('-date')[:20]

    # Syllabus list (keep as is)
    syllabus_list = Syllabus.objects.filter(subject__in=[a.subject for a in assignments])

    # NEW: Fetch students by faculty department
    students = Student.objects.filter(department=faculty.department)
    sections = students.values_list("section", flat=True).distinct()

    if request.method == "POST":
        action = request.POST.get("action")

        # ----------------------------------------------------------------------
        # 1️⃣ MARK ATTENDANCE — ONE STUDENT, ONE PERIOD, NO SUBJECT
        # ----------------------------------------------------------------------
        if action == "mark_attendance":
            student_id = request.POST.get("student_id")
            period = request.POST.get("period")
            status = request.POST.get("status")
            date = request.POST.get("date") or today

            if not (student_id and period and status):
                messages.error(request, "Please select student, period and status.")
                return redirect("faculty_dashboard")

            try:
                student = Student.objects.get(id=student_id)
            except Student.DoesNotExist:
                messages.error(request, "Student not found.")
                return redirect("faculty_dashboard")

            # Create or update attendance WITHOUT subject
            record, created = Attendance.objects.get_or_create(
                student=student,
                subject=None,  # 👈 VERY IMPORTANT
                attendance_date=date,
                defaults={"sessions": {}}
            )

            # Update only the selected period
            sessions = record.sessions or {}
            sessions[period] = status
            record.sessions = sessions
            record.save()

            messages.success(
                request,
                f"Attendance for {student.user.username} ({period}) saved."
            )
            return redirect("faculty_dashboard")



        # ======================================================
        # 2) NEW — ENTER IA MARKS (Student-based)
        # ======================================================
        elif action == "enter_ia":
            student_id = request.POST.get("student_id")
            subject_id = request.POST.get("subject_id")

            student = Student.objects.get(id=student_id)
            subject = Subject.objects.get(subjectId=subject_id)

            ia1 = request.POST.get("ia1") or 0
            ia2 = request.POST.get("ia2") or 0
            ia3 = request.POST.get("ia3") or 0

            IAMarks.objects.update_or_create(
                student=student,
                subject=subject,
                defaults={"ia1": ia1, "ia2": ia2, "ia3": ia3}
    )

            messages.success(request, "IA Marks saved successfully!")
            return redirect("faculty_dashboard")

        # ======================================================
        # 3) UPDATE SYLLABUS (KEEP SAME)
        # ======================================================
        elif action == "update_syllabus":
            subject = Subject.objects.get(subjectId=request.POST['subject_id'])
            Syllabus.objects.update_or_create(
                subject=subject,
                defaults={
                    'total_units': request.POST['total_units'],
                    'completed_units': request.POST['completed_units']
                }
            )
            messages.success(request, "Syllabus updated successfully!")
            return redirect("faculty_dashboard")

        # ======================================================
        # 4) ADD LECTURE SCHEDULE (KEEP SAME)
        # ======================================================
        elif action == "add_schedule":
            subject = Subject.objects.get(subjectId=request.POST['subject_id'])

            LectureSchedule.objects.create(
                faculty=faculty,
                subject=subject,
                section=request.POST['section'],
                date=request.POST['date'],
                start_time=request.POST['start_time'],
                end_time=request.POST['end_time'],
            )

            messages.success(request, "Lecture schedule added successfully!")
            return redirect("faculty_dashboard")

    # SEND DATA TO TEMPLATE
    context = {
        "assignments": assignments,
        "today": today,
        "schedules": schedules,
        "syllabus_list": syllabus_list,
        "students": students,
        "subjects": Subject.objects.filter(department=faculty.department),
        "sections": sections,
    }

    return render(request, "accounts/faculty_dashboard.html", context)



@login_required
def hod_dashboard_view(request):
    if request.user.role != "HOD":
        return redirect("role_login")

    # HOD profile
    hod = request.user.hod_profile
    department = hod.department   # HOD department filter

    # All faculty under HOD's department
    faculty_list = Faculty.objects.filter(department=department).select_related("user")

    # All students under same department
    student_list = Student.objects.filter(department=department).select_related("user")

    # All subjects in HOD’s department
    subjects = Subject.objects.filter(department=department)

    # Syllabus details per subject
    syllabus_list = Syllabus.objects.filter(subject__in=subjects).select_related("subject")

    # IA reports
    ia_reports = IAMarks.objects.filter(
        student__in=student_list
    ).select_related("student", "subject")

    context = {
        "hod": hod,
        "department": department,
        "faculty_list": faculty_list,
        "student_list": student_list,
        "subjects": subjects,
        "syllabus_list": syllabus_list,
        "ia_reports": ia_reports,
    }
    return render(request, "accounts/hod_dashboard.html", context)


@login_required
def principal_dashboard_view(request):
    if request.user.role != "PRINCIPAL":
        return redirect("role_login")

    from apps.accounts.models import Student, Faculty
    from apps.attendance.models import Attendance
    from apps.exams.models import IAMarks
    from apps.academics.models import Subject

    # All Faculty & Students
    students = Student.objects.select_related("user").all()
    faculty_list = Faculty.objects.select_related("user").all()

    # Attendance Summary (per student)
    attendance_summary = []
    for stu in students:
        records = Attendance.objects.filter(student=stu)
        total = 0
        present = 0

        for rec in records:
            for p, status in rec.sessions.items():
                total += 1
                if status == "Present":
                    present += 1

        percent = round((present / total) * 100, 2) if total else 0

        attendance_summary.append({
            "student": stu,
            "percent": percent
        })

    # IA Performance
    ia_reports = IAMarks.objects.select_related("student", "subject").all()

    context = {
        "students": students,
        "faculty_list": faculty_list,
        "attendance_summary": attendance_summary,
        "ia_reports": ia_reports,
    }

    return render(request, "accounts/principal_dashboard.html", context)



# -----------------------------------------------------------
# LOGOUT
# -----------------------------------------------------------
def logout_view(request):
    logout(request)
    return redirect('dashboard')


# -----------------------------------------------------------
# MANAGEMENT CHECK
# -----------------------------------------------------------
def is_management(user):
    return user.is_authenticated and user.role == 'MANAGEMENT'


# -----------------------------------------------------------
# MANAGEMENT CONTROL PANEL (ADD + EDIT + DELETE)
# -----------------------------------------------------------
@user_passes_test(is_management)
def management_control_panel(request):
    faculty_list = AcademicFaculty.objects.all()
    subjects = Subject.objects.all()
    students = Student.objects.select_related('user')
    faculty_subject=FacultySubject.objects.all()
    hod_list= HOD.objects.select_related("user")


    # --------------------------
    # ADD OPERATIONS
    # --------------------------

    # ADD FACULTY
    if request.method == 'POST' and 'add_faculty' in request.POST:
        name = request.POST['faculty_name']
        email = request.POST['faculty_email']
        password = request.POST['faculty_password']

        department = request.POST['faculty_department']
        designation = request.POST['faculty_designation']
        employee_id = request.POST['faculty_employee_id']

        user = User.objects.create_user(
            username=name,
            email=email,
            password=password,
            role='FACULTY',
            is_active=True,
            is_staff=True
        )

        Faculty.objects.create(
            user=user,
            department=department,
            designation=designation,
            employee_id=employee_id
        )

        messages.success(request, f"Faculty {name} added successfully.")
        return redirect('management_control_panel')

    # ADD STUDENT
    if request.method == 'POST' and 'add_student' in request.POST:
        name = request.POST['student_name']
        reg_no = request.POST['student_regno']
        department = request.POST['student_department']
        section = request.POST['student_section']
        semester = request.POST['student_semester']
        year = request.POST['student_year']

        user = User.objects.create_user(
            username=name,
            email=f"{reg_no}@college.com",
            password=reg_no,
            role='STUDENT',
            registration_number=reg_no,
            is_active=True
        )

        Student.objects.create(
            user=user,
            department=department,
            section=section,
            semester=semester,
            year_of_joining=year
        )

        messages.success(request, f"Student {name} added successfully.")
        return redirect('management_control_panel')

    # ADD SUBJECT

    if request.method == 'POST' and 'add_subject' in request.POST:
        Subject.objects.create(
            subjectName=request.POST['subject_name'],
            subjectCode=request.POST['subject_code'],
            department=request.POST['subject_department'],
            semester=request.POST['subject_semester'],
            maxMarks=request.POST['subject_max_marks'],
            value=3
        )
        messages.success(request, "Subject added successfully.")
        return redirect('management_control_panel')
    

    # -------------------------------
    # ASSIGN FACULTY TO SUBJECT
    # -------------------------------
    if request.method == 'POST' and 'assign_subject' in request.POST:
        faculty_id = request.POST.get('faculty_id')
        subject_id = request.POST.get('subject_id')
        section = request.POST.get('section')
        subject_type = request.POST.get('subject_type')

        faculty = AcademicFaculty.objects.get(id=faculty_id)
        subject = Subject.objects.get(subjectId=subject_id)

        FacultySubject.objects.create(
            faculty=faculty,
            subject=subject,
            section=section,
            subject_type=subject_type
        )

        messages.success(request, "Faculty assigned to subject successfully.")
        return redirect('management_control_panel')
    
    # ADD HOD

    if request.method == 'POST' and 'add_hod' in request.POST:
        name = request.POST['hod_name']
        email = request.POST['hod_email']
        password = request.POST['hod_password']
        department = request.POST['hod_department']
        office_room = request.POST['hod_office_room']

        user = User.objects.create_user(
            username=name,
            email=email,
            password=password,
            role='HOD',
            is_active=True,
            is_staff=True
        )

        HOD.objects.create(
            user=user,
            department=department,
            office_room=office_room
        )

        messages.success(request, f"HOD {name} added successfully.")
        return redirect('management_control_panel')


    # --------------------------
    # EDIT OPERATIONS
    # --------------------------
    if request.method == 'POST' and 'edit_type' in request.POST:
        edit_type = request.POST['edit_type']
        edit_id = request.POST['edit_id']

        # Edit faculty
        if edit_type == 'faculty':
            faculty = Faculty.objects.get(id=edit_id)
            faculty.user.username = request.POST['edit_name']
            faculty.department = request.POST['edit_department']
            faculty.designation = request.POST['edit_designation']
            faculty.employee_id = request.POST['edit_employee_id']
            faculty.user.save()
            faculty.save()
            messages.success(request, "Faculty updated successfully.")
            return redirect('management_control_panel')

        # Edit subject
        if edit_type == 'subject':
            subject = Subject.objects.get(subjectId=edit_id)
            subject.subjectName = request.POST['edit_name']
            subject.subjectCode = request.POST['edit_code']
            subject.department = request.POST['edit_department']
            subject.semester = request.POST['edit_semester']
            subject.maxMarks = request.POST['edit_max_marks']
            subject.save()
            messages.success(request, "Subject updated successfully.")
            return redirect('management_control_panel')

        # Edit student
        if edit_type == 'student':
            student = Student.objects.get(id=edit_id)
            student.user.username = request.POST['edit_name']
            student.user.registration_number = request.POST['edit_regno']
            student.department = request.POST['edit_department']
            student.section = request.POST['edit_section']
            student.semester = request.POST['edit_semester']
            student.year_of_joining = request.POST['edit_year']
            student.user.save()
            student.save()
            messages.success(request, "Student updated successfully.")
            return redirect('management_control_panel')
        
        # Edit faculty–subject assignment
        if edit_type == 'faculty_subject':
            fs = FacultySubject.objects.get(id=edit_id)
            fs.section = request.POST.get('edit_section')
            fs.subject_type = request.POST.get('edit_type_value')
            fs.save()
            messages.success(request, "Assignment updated successfully.")
            return redirect('management_control_panel')
        

        # EDIT HOD
        if edit_type == 'hod':
            hod = HOD.objects.get(id=edit_id)
            hod.user.username = request.POST['edit_name']
            hod.user.email = request.POST['edit_email']
            hod.department = request.POST['edit_department']
            hod.office_room = request.POST['edit_office_room']
            hod.user.save()
            hod.save()
            messages.success(request, "HOD updated successfully.")
            return redirect('management_control_panel')



    # --------------------------
    # DELETE OPERATIONS
    # --------------------------
    if request.method == 'GET' and 'delete' in request.GET:
        model = request.GET['model']
        obj_id = request.GET['id']

        try:
            if model == 'student':
                obj = Student.objects.get(id=obj_id)
                obj.user.delete()

            elif model == 'faculty':
                obj = Faculty.objects.get(id=obj_id)
                obj.user.delete()

            elif model == 'subject':
                obj = Subject.objects.get(subjectId=obj_id)
                obj.delete()
                messages.success(request, "Faculty assignment deleted successfully.")

            
            elif model == 'faculty_subject':
                fs = get_object_or_404(FacultySubject, id=obj_id)
                fs.delete()

            elif model == 'hod':
                obj = HOD.objects.get(id=obj_id)
                obj.user.delete()   
    

            messages.success(request, "Record deleted successfully.")
        except:
            messages.error(request, "Error deleting record.")

        return redirect('management_control_panel')

    context = {
        "faculty_list": faculty_list,
        "subjects": subjects,
        "students": students,
        "faculty_subjects":faculty_subject,
        "hod_list": HOD.objects.select_related("user"),

    }

    return render(request, 'accounts/management_control_panel.html', context)

# -----------------------------------------------------------
# MANAGEMENT DASHBOARD (VIEW ONLY)
# -----------------------------------------------------------
@user_passes_test(is_management)
def management_dashboard_view(request):

    context = {
        "faculty_list": AcademicFaculty.objects.all(),
        "subjects": Subject.objects.all(),
        "students": Student.objects.select_related('user'),
        "faculty_subjects": FacultySubject.objects.select_related("faculty", "subject"),
        "hod_list": HOD.objects.select_related("user"),


    }

    return render(request, "accounts/management_dashboard.html", context)
