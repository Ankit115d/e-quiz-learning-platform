from django.shortcuts import render, redirect, reverse, get_object_or_404
from . import forms, models
from django.db.models import Sum
from django.contrib.auth.models import Group, User
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
from datetime import date, timedelta
from django.db.models import Q
from django.core.mail import send_mail
from teacher import models as TMODEL
from student import models as SMODEL
from teacher import forms as TFORM
from student import forms as SFORM
from django.contrib.auth import logout
from .models import Course, Question, Result, Video
from .forms import VideoForm


# -------------------------------------------
# Logout

def logout_view(request):
    logout(request)
    return redirect('adminlogin')

# -------------------------------------------
# Role check helpers

def is_teacher(user):
    return user.groups.filter(name='TEACHER').exists()

def is_student(user):
    return user.groups.filter(name='STUDENT').exists()

def is_admin(user):
    return user.is_superuser or user.is_staff

# -------------------------------------------
# Home & after login redirection

def home_view(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect('afterlogin')

    videos = Video.objects.all()
    query = request.GET.get('q', '')
    topic = request.GET.get('topic', '')

    if query:
        videos = videos.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    if topic and topic.lower() != 'all':
        videos = videos.filter(title__icontains=topic)

    context = {
        'videos': videos,
        'search_query': query,
        'selected_topic': topic,
    }
    return render(request, 'quiz/index.html', context)


def afterlogin_view(request):
    if is_student(request.user):
        return redirect('student/student-dashboard')
    elif is_teacher(request.user):
        accountapproval = TMODEL.Teacher.objects.filter(user_id=request.user.id, status=True)
        if accountapproval:
            return redirect('teacher/teacher-dashboard')
        else:
            return render(request, 'teacher/teacher_wait_for_approval.html')
    else:
        return redirect('admin-dashboard')

def adminclick_view(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect('afterlogin')
    return HttpResponseRedirect('adminlogin')

# -------------------------------------------
# Admin dashboard

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_dashboard_view(request):
    context = {
        'total_student': SMODEL.Student.objects.count(),
        'total_teacher': TMODEL.Teacher.objects.filter(status=True).count(),
        'total_course': Course.objects.count(),
        'total_question': Question.objects.count(),
    }
    return render(request, 'quiz/admin_dashboard.html', context)

# -------------------------------------------
# Admin teacher management

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_teacher_view(request):
    context = {
        'total_teacher': TMODEL.Teacher.objects.filter(status=True).count(),
        'pending_teacher': TMODEL.Teacher.objects.filter(status=False).count(),
        'salary': TMODEL.Teacher.objects.filter(status=True).aggregate(Sum('salary'))['salary__sum'],
    }
    return render(request, 'quiz/admin_teacher.html', context)

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_teacher_view(request):
    teachers = TMODEL.Teacher.objects.filter(status=True)
    return render(request, 'quiz/admin_view_teacher.html', {'teachers': teachers})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def update_teacher_view(request, pk):
    teacher = get_object_or_404(TMODEL.Teacher, id=pk)
    user = get_object_or_404(User, id=teacher.user_id)
    userForm = TFORM.TeacherUserForm(instance=user)
    teacherForm = TFORM.TeacherForm(instance=teacher)
    if request.method == 'POST':
        userForm = TFORM.TeacherUserForm(request.POST, instance=user)
        teacherForm = TFORM.TeacherForm(request.POST, request.FILES, instance=teacher)
        if userForm.is_valid() and teacherForm.is_valid():
            user = userForm.save()
            user.set_password(user.password)
            user.save()
            teacherForm.save()
            return redirect('admin-view-teacher')
    return render(request, 'quiz/update_teacher.html', {'userForm': userForm, 'teacherForm': teacherForm})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def delete_teacher_view(request, pk):
    teacher = get_object_or_404(TMODEL.Teacher, id=pk)
    user = get_object_or_404(User, id=teacher.user_id)
    user.delete()
    return redirect('admin-view-teacher')

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_pending_teacher_view(request):
    teachers = TMODEL.Teacher.objects.filter(status=False)
    return render(request, 'quiz/admin_view_pending_teacher.html', {'teachers': teachers})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def approve_teacher_view(request, pk):
    teacherSalary = forms.TeacherSalaryForm()
    if request.method == 'POST':
        teacherSalary = forms.TeacherSalaryForm(request.POST)
        if teacherSalary.is_valid():
            teacher = get_object_or_404(TMODEL.Teacher, id=pk)
            teacher.salary = teacherSalary.cleaned_data['salary']
            teacher.status = True
            teacher.save()
            return redirect('admin-view-pending-teacher')
    return render(request, 'quiz/salary_form.html', {'teacherSalary': teacherSalary})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def reject_teacher_view(request, pk):
    teacher = get_object_or_404(TMODEL.Teacher, id=pk)
    user = get_object_or_404(User, id=teacher.user_id)
    user.delete()
    return redirect('admin-view-pending-teacher')

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_teacher_salary_view(request):
    teachers = TMODEL.Teacher.objects.filter(status=True)
    return render(request, 'quiz/admin_view_teacher_salary.html', {'teachers': teachers})

# -------------------------------------------
# Admin student management

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_student_view(request):
    context = {
        'total_student': SMODEL.Student.objects.count()
    }
    return render(request, 'quiz/admin_student.html', context)

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_student_view(request):
    students = SMODEL.Student.objects.all()
    return render(request, 'quiz/admin_view_student.html', {'students': students})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def update_student_view(request, pk):
    student = get_object_or_404(SMODEL.Student, id=pk)
    user = get_object_or_404(User, id=student.user_id)
    userForm = SFORM.StudentUserForm(instance=user)
    studentForm = SFORM.StudentForm(instance=student)
    if request.method == 'POST':
        userForm = SFORM.StudentUserForm(request.POST, instance=user)
        studentForm = SFORM.StudentForm(request.POST, request.FILES, instance=student)
        if userForm.is_valid() and studentForm.is_valid():
            user = userForm.save()
            user.set_password(user.password)
            user.save()
            studentForm.save()
            return redirect('admin-view-student')
    return render(request, 'quiz/update_student.html', {'userForm': userForm, 'studentForm': studentForm})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def delete_student_view(request, pk):
    student = get_object_or_404(SMODEL.Student, id=pk)
    user = get_object_or_404(User, id=student.user_id)
    user.delete()
    return redirect('admin-view-student')

# -------------------------------------------
# Admin course management

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_course_view(request):
    return render(request, 'quiz/admin_course.html')

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_add_course_view(request):
    courseForm = forms.CourseForm()
    if request.method == 'POST':
        courseForm = forms.CourseForm(request.POST)
        if courseForm.is_valid():
            courseForm.save()
            return redirect('admin-view-course')
    return render(request, 'quiz/admin_add_course.html', {'courseForm': courseForm})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_course_view(request):
    courses = Course.objects.all()
    return render(request, 'quiz/admin_view_course.html', {'courses': courses})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def delete_course_view(request, pk):
    course = get_object_or_404(Course, id=pk)
    course.delete()
    return redirect('admin-view-course')

# -------------------------------------------
# Admin question management

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_question_view(request):
    return render(request, 'quiz/admin_question.html')

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_add_question_view(request):
    questionForm = forms.QuestionForm()
    if request.method == 'POST':
        questionForm = forms.QuestionForm(request.POST)
        if questionForm.is_valid():
            question = questionForm.save(commit=False)
            course = Course.objects.get(id=request.POST.get('courseID'))
            question.course = course
            question.save()
            return redirect('admin-view-question')
    return render(request, 'quiz/admin_add_question.html', {'questionForm': questionForm})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_question_view(request):
    courses = Course.objects.all()
    return render(request, 'quiz/admin_view_question.html', {'courses': courses})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def view_question_view(request, pk):
    questions = Question.objects.filter(course_id=pk)
    return render(request, 'quiz/view_question.html', {'questions': questions})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def delete_question_view(request, pk):
    question = get_object_or_404(Question, id=pk)
    question.delete()
    return redirect('admin-view-question')

# -------------------------------------------
# Admin result views

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_student_marks_view(request):
    students = SMODEL.Student.objects.all()
    return render(request, 'quiz/admin_view_student_marks.html', {'students': students})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_marks_view(request, pk):
    courses = Course.objects.all()
    response = render(request, 'quiz/admin_view_marks.html', {'courses': courses})
    response.set_cookie('student_id', str(pk))
    return response

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_check_marks_view(request, pk):
    course = Course.objects.get(id=pk)
    student_id = request.COOKIES.get('student_id')
    student = SMODEL.Student.objects.get(id=student_id)
    results = Result.objects.filter(exam=course, student=student)
    return render(request, 'quiz/admin_check_marks.html', {'results': results})

# -------------------------------------------
# Admin video management

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_video_view(request):
    form = VideoForm()
    if request.method == 'POST':
        form = VideoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin-video')
    videos = Video.objects.all()
    return render(request, 'quiz/admin_add_video.html', {'form': form, 'videos': videos})

@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def delete_video_view(request, pk):
    video = get_object_or_404(Video, id=pk)
    video.delete()
    return redirect('admin-video')

# -------------------------------------------
# Contact and About

def aboutus_view(request):
    return render(request, 'quiz/aboutus.html')

def contactus_view(request):
    sub = forms.ContactusForm()
    if request.method == 'POST':
        sub = forms.ContactusForm(request.POST)
        if sub.is_valid():
            email = sub.cleaned_data['Email']
            name = sub.cleaned_data['Name']
            message = sub.cleaned_data['Message']
            send_mail(
                f"{name} || {email}",
                message,
                settings.EMAIL_HOST_USER,
                settings.EMAIL_RECEIVING_USER,
                fail_silently=False
            )
            return render(request, 'quiz/contactussuccess.html')
    return render(request, 'quiz/contactus.html', {'form': sub})
