from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.db.models import Count, Q

from .forms import AttendanceForm, RegisterForm
from .models import Attendance, Student
from .decorators import teacher_required


def index(request):
    context = {
        'welcome': 'Добро пожаловать в систему!',
    }
    return render(request, 'journal/index.html', context)


def about(request):
    return render(request, 'journal/about.html')


def contacts(request):
    return render(request, 'journal/contacts.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Student.objects.create(
                name=user.get_full_name() or user.username,
                group=form.cleaned_data['group'],
                user_profile=user,
            )
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'journal/register.html', {'form': form})


def is_teacher(user):
    return user.is_authenticated and user.is_staff


@teacher_required
def add_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
    else:
        form = AttendanceForm()

    return render(request, 'journal/add_attendance.html', {'form': form})


@login_required
def attendance_list(request):
    attendances = Attendance.objects.select_related('student__group').order_by('-date')
    return render(
        request,
        'journal/attendance_list.html',
        {'attendances': attendances},
    )

@login_required
def profile(request):
    # Если зашел препод, кидаем его на главную (у преподов нет кабинета студента)
    if request.user.is_teacher():
        return redirect('home')
    
    # Берем профиль студента прямо из текущего пользователя (не из URL!)
    student = (
        request.user.student_profile 
        if request.user.is_student() else None
    )
    
    return render(
        request, 
        'journal/profile.html', 
        {'student': student}
    )

@teacher_required
def attendance_stats(request):
    stats = (
        Student.objects.select_related('group')
        .annotate(
            total=Count('attendance'),
            attended=Count('attendance', filter=Q(attendance__present=True)),
            absences=Count('attendance', filter=Q(attendance__present=False)),
        )
        .order_by('-absences', 'name')
    )
    
    # Считаем проценты в Python
    for student in stats:
        student.attendance_percent = (
            student.attended * 100 / student.total 
            if student.total else None
        )
        
    return render(request, 'journal/stats.html', {'stats': stats})