from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, UpdateView, DeleteView, CreateView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from .forms import UserCreationForm
from main_app.models import AdminProfile
from teacher_profile.models import TeacherProfile
from student_profile.models import StudentProfile
from group_info.models import GroupInfo
from messaging.models import Message
from group_info.forms import GroupUpdateForm
from main_app.forms import UserUpdateForm
from django.db.models import Q
import json
from django.utils import timezone
from datetime import timedelta, datetime
from django.db.models import Count
from django.http import JsonResponse
from django.db.models.functions import TruncMonth, TruncDay
from django.views.decorators.http import require_GET
from django.db.models import Avg, F, FloatField, Value
from django.db.models.functions import Cast, Greatest


@login_required
def dashboard(request):
    user = request.user

    if hasattr(user, 'admin_profile'):
        return redirect('admin_dashboard')

    elif hasattr(user, 'teacher_profile'):
        return redirect('teacher_profile:teacher_dashboard')

    elif hasattr(user, 'student_profile'):
        return redirect('student_dashboard')

    else:
        return redirect('login')
    

def admin_dashboard(request):
    context = {
        'user': request.user,
        'profile': request.user.admin_profile
    }

    context2 = {
        'user': request.user,
    }
    #return render(request, 'main_app/base_admin_profile.html', context2)
    return redirect('test_page')



def users_dashboard(request):
    return render(request, "main_app/users_dashboard.html")

def test_page(request):
    return render(request, "main_app/test.html")



def create_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
                first_name = form.cleaned_data['first_name'],
                last_name = form.cleaned_data['last_name'],
                email = form.cleaned_data['email'],
                is_active = form.cleaned_data['is_active']
            )

            user_type = form.cleaned_data['user_type']

            if user_type == 'admin':
                AdminProfile.objects.create(
                    user=user,
                    admin_level=form.cleaned_data['admin_level'],
                    permissions=form.cleaned_data.get('permissions', {}),
                    notes=form.cleaned_data.get('admin_notes', '')
                )
            elif user_type == 'teacher':
                TeacherProfile.objects.create(
                    user=user,
                    teacher_id=form.cleaned_data['teacher_id'],
                    department=form.cleaned_data['department'],
                    position=form.cleaned_data['position'],
                    degree=form.cleaned_data['degree'],
                    birth_dt=form.cleaned_data['birth_dt'],
                    foto_url=form.cleaned_data['foto_url']
                )
            elif user_type == 'student':
                group = form.cleaned_data['group']
                StudentProfile.objects.create(
                    user=user,
                    student_id=form.cleaned_data['student_id'],
                    group=group,
                    year=form.cleaned_data['year'],
                    birth_dt=form.cleaned_data['birth_dt'],
                    foto_url=form.cleaned_data['foto_url']
                )
            return redirect('user_list')
        else:
            print(form.errors)
    else:
        form = UserCreationForm()

    return render(request, 'main_app/create_user.html', {'form': form})

class UserListView(ListView):
    model = User
    template_name = 'main_app/user_list.html'
    context_object_name = 'users'


class UserDetailView(DetailView):
    model = User
    template_name = 'main_app/user_detail.html'
    context_object_name = 'user'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        
        initial_data = {
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'is_active': user.is_active,
        }
        
        if hasattr(user, 'admin_profile'):
            admin = user.admin_profile
            initial_data.update({
                'admin_level': admin.admin_level,
                'permissions': admin.permissions,
                'admin_notes': admin.notes,
            })
            context['created_at'] = admin.created_at
            context['updated_at'] = admin.updated_at
        elif hasattr(user, 'teacher_profile'):
            teacher = user.teacher_profile
            initial_data.update({
                'teacher_id': teacher.teacher_id,
                'department': teacher.department,
                'position': teacher.position,
                'degree': teacher.degree,
                'birth_dt': teacher.birth_dt,
                'foto_url': teacher.foto_url,
            })
            context['created_at'] = teacher.created_at
            context['updated_at'] = teacher.updated_at
        elif hasattr(user, 'student_profile'):
            student = user.student_profile
            initial_data.update({
                'student_id': student.student_id,
                'group': student.group,
                'year': student.year,
                'birth_dt': student.birth_dt,
                'foto_url': student.foto_url,
            })
            context['created_at'] = student.created_at
            context['updated_at'] = student.updated_at
        
        context['form'] = UserCreationForm(initial=initial_data)
        return context
    

class UserUpdateView(UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'main_app/user_detail.html'
    context_object_name = 'user'

    def form_valid(self, form):
        # Форма сама сохранит данные через метод save()
        return super().form_valid(form)

    def form_invalid(self, form):
        print(form.errors)  # Отладка ошибок формы
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse_lazy('user_list')


class UserDeleteView(DeleteView):
    model = User
    template_name = 'main_app/user_confirm_delete.html'
    success_url = reverse_lazy('user_list')


def user_reset_password(request, pk):
    user = User.objects.get(pk=pk)
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        user.set_password(new_password)
        user.save()
        return redirect('user_list')
    return render(request, 'main_app/user_reset_password.html', {'user': user})

class GroupListView(ListView):
    model = GroupInfo
    template_name = 'main_app/group_list.html'
    context_object_name = 'groups'

class GroupDetailView(DetailView):
    model = GroupInfo
    template_name = 'main_app/group_detail.html'
    context_object_name = 'group'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.get_object()
        
        initial_data = {
            'id': group.id,
            'name': group.name,
            'code': group.code,
            'faculty': group.faculty,
            'direction': group.direction,
            'course': group.course,
            'year_of_admission': group.year_of_admission,
            'curator_id': group.curator_id,
            'created_at': group.created_at,
        }
        
        context['form'] = GroupUpdateForm(initial=initial_data, instance=group)
        return context
    
class GroupUpdateView(UpdateView):
    model = GroupInfo
    form_class = GroupUpdateForm
    template_name = 'main_app/group_detail.html'
    context_object_name = 'group'

    def form_valid(self, form):
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('group_list')
    
class GroupDeleteView(DeleteView):
    model = GroupInfo
    template_name = 'main_app/group_confirm_delete.html'
    context_object_name = 'group'
    success_url = reverse_lazy('group_list')

class GroupCreateView(CreateView):
    model = GroupInfo
    form_class = GroupUpdateForm
    template_name = 'main_app/group_detail.html'
    success_url = reverse_lazy('group_list')

def GroupStudentList(request, pk=None):
    groups = GroupInfo.objects.all()
    selected_group = get_object_or_404(GroupInfo, id=pk)
    students = StudentProfile.objects.filter(group=selected_group)

    context = {
        'users': students,
        'selected_group': selected_group,
    }
    return render(request, 'main_app/students_by_group.html', context)


def testing_dashboard(request):
    # Основные метрики
    total_users = User.objects.count()
    total_students = StudentProfile.objects.count()
    total_teachers = TeacherProfile.objects.count()
    total_admins = AdminProfile.objects.count()
    total_groups = GroupInfo.objects.count()

    # Данные для кругового графика (преподаватели и студенты)
    chart_data_pie = {
        'labels': ['Преподаватели', 'Студенты'],
        'values': [total_teachers, total_students]
    }

    # Данные для столбчатого графика (администраторы, преподаватели, студенты)
    chart_data_bar = {
        'labels': ['Администраторы', 'Преподаватели', 'Студенты'],
        'values': [total_admins, total_teachers, total_students]
    }

    # Данные для кольцевого графика (группы по количеству студентов)
    group_distribution = (
        GroupInfo.objects.annotate(student_count=Count('students'))
        .values('name', 'student_count')
        .order_by('-student_count')[:5]
    )
    chart_data_doughnut = {
        'labels': [entry['name'] for entry in group_distribution],
        'values': [entry['student_count'] for entry in group_distribution]
    }

    # Данные для гистограммы по факультетам
    faculty_distribution = (
        GroupInfo.objects.values('faculty')
        .annotate(student_count=Count('students'))
        .order_by('-student_count')
    )
    chart_data_faculty = {
        'labels': [entry['faculty'] for entry in faculty_distribution if entry['faculty']],
        'values': [entry['student_count'] for entry in faculty_distribution if entry['faculty']]
    }

    # Список месяцев за последний год для выпадающего списка
    one_year_ago = timezone.now() - timedelta(days=365)
    
    # Собираем месяцы из всех моделей
    months = set()
    for model in [StudentProfile, TeacherProfile, AdminProfile]:
        model_months = (
            model.objects.filter(created_at__gte=one_year_ago)
            .annotate(month=TruncMonth('created_at'))
            .values('month')
            .distinct()
        )
        for entry in model_months:
            months.add(entry['month'])
    
    # Если месяцы не найдены, добавляем текущий месяц по умолчанию
    if not months:
        months.add(timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0))
    
    # Формируем month_list
    month_list = sorted(
        [
            {
                'value': month.strftime('%Y-%m'),
                'label': month.strftime('%B %Y')
            }
            for month in months
        ],
        key=lambda x: datetime.strptime(x['value'], '%Y-%m'),
        reverse=True
    )

    # Данные по дням для текущего месяца (по умолчанию)
    current_month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    student_growth_day = (
        StudentProfile.objects.filter(created_at__gte=current_month_start)
        .annotate(day=TruncDay('created_at'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    teacher_growth_day = (
        TeacherProfile.objects.filter(created_at__gte=current_month_start)
        .annotate(day=TruncDay('created_at'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    admin_growth_day = (
        AdminProfile.objects.filter(created_at__gte=current_month_start)
        .annotate(day=TruncDay('created_at'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )

    days = set(
        [entry['day'].strftime('%d %b') for entry in student_growth_day] +
        [entry['day'].strftime('%d %b') for entry in teacher_growth_day] +
        [entry['day'].strftime('%d %b') for entry in admin_growth_day]
    )
    days = sorted(days, key=lambda x: datetime.strptime(x, '%d %b').day)

    student_counts_day = {entry['day'].strftime('%d %b'): entry['count'] for entry in student_growth_day}
    teacher_counts_day = {entry['day'].strftime('%d %b'): entry['count'] for entry in teacher_growth_day}
    admin_counts_day = {entry['day'].strftime('%d %b'): entry['count'] for entry in admin_growth_day}

    chart_data_line_day = {
        'labels': days,
        'datasets': [
            {
                'label': 'Студенты',
                'data': [student_counts_day.get(day, 0) for day in days],
                'borderColor': '#3498DB',
                'backgroundColor': 'rgba(52, 152, 219, 0.2)',
                'fill': True
            },
            {
                'label': 'Преподаватели',
                'data': [teacher_counts_day.get(day, 0) for day in days],
                'borderColor': '#F39C12',
                'backgroundColor': 'rgba(243, 156, 18, 0.2)',
                'fill': True
            },
            {
                'label': 'Администраторы',
                'data': [admin_counts_day.get(day, 0) for day in days],
                'borderColor': '#E74C3C',
                'backgroundColor': 'rgba(231, 76, 60, 0.2)',
                'fill': True
            }
        ]
    }

    # Последние действия (заглушка на основе last_login)
    recent_activities = [
        {'user': user.username, 'action': 'Вход в систему', 'timestamp': user.last_login}
        for user in User.objects.filter(last_login__isnull=False).order_by('-last_login')[:5]
    ]

    context = {
        'total_users': total_users,
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_admins': total_admins,
        'total_groups': total_groups,
        'chart_data_pie_json': json.dumps(chart_data_pie, ensure_ascii=False),
        'chart_data_bar_json': json.dumps(chart_data_bar, ensure_ascii=False),
        'chart_data_line_day_json': json.dumps(chart_data_line_day, ensure_ascii=False),
        'chart_data_doughnut_json': json.dumps(chart_data_doughnut, ensure_ascii=False),
        'chart_data_faculty_json': json.dumps(chart_data_faculty, ensure_ascii=False),
        'month_list': month_list,
        'recent_activities': recent_activities,
    }

    return render(request, 'main_app/test.html', context)

@require_GET
def get_month_data(request):
    month_str = request.GET.get('month')  # Ожидаем формат YYYY-MM
    try:
        year, month = map(int, month_str.split('-'))
        month_start = timezone.datetime(year, month, 1, tzinfo=timezone.get_current_timezone())
        month_end = (month_start + timedelta(days=31)).replace(day=1) - timedelta(seconds=1)

        # Данные по дням выбранного месяца
        student_growth_day = (
            StudentProfile.objects.filter(created_at__gte=month_start, created_at__lte=month_end)
            .annotate(day=TruncDay('created_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )
        teacher_growth_day = (
            TeacherProfile.objects.filter(created_at__gte=month_start, created_at__lte=month_end)
            .annotate(day=TruncDay('created_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )
        admin_growth_day = (
            AdminProfile.objects.filter(created_at__gte=month_start, created_at__lte=month_end)
            .annotate(day=TruncDay('created_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
        )

        days = set(
            [entry['day'].strftime('%d %b') for entry in student_growth_day] +
            [entry['day'].strftime('%d %b') for entry in teacher_growth_day] +
            [entry['day'].strftime('%d %b') for entry in admin_growth_day]
        )
        days = sorted(days, key=lambda x: datetime.strptime(x, '%d %b').day)

        student_counts_day = {entry['day'].strftime('%d %b'): entry['count'] for entry in student_growth_day}
        teacher_counts_day = {entry['day'].strftime('%d %b'): entry['count'] for entry in teacher_growth_day}
        admin_counts_day = {entry['day'].strftime('%d %b'): entry['count'] for entry in admin_growth_day}

        chart_data_line_day = {
            'labels': days,
            'datasets': [
                {
                    'label': 'Студенты',
                    'data': [student_counts_day.get(day, 0) for day in days],
                    'borderColor': '#3498DB',
                    'backgroundColor': 'rgba(52, 152, 219, 0.2)',
                    'fill': True
                },
                {
                    'label': 'Преподаватели',
                    'data': [teacher_counts_day.get(day, 0) for day in days],
                    'borderColor': '#F39C12',
                    'backgroundColor': 'rgba(243, 156, 18, 0.2)',
                    'fill': True
                },
                {
                    'label': 'Администраторы',
                    'data': [admin_counts_day.get(day, 0) for day in days],
                    'borderColor': '#E74C3C',
                    'backgroundColor': 'rgba(231, 76, 60, 0.2)',
                    'fill': True
                }
            ]
        }

        return JsonResponse(chart_data_line_day)
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Неверный формат месяца'}, status=400)

@login_required
def performance_analytics(request):
    """
    Страница аналитики успеваемости для администратора.
    Содержит обобщенную статистику по всем тестам и группам.
    """
    # Проверка, что пользователь - администратор
    if not hasattr(request.user, 'admin_profile'):
        return redirect('dashboard')
    
    from for_testing.models import Test, TestResult
    from django.db.models import Avg, Count, Max, Min, Q
    from django.db.models.functions import TruncMonth
    from django.utils import timezone
    from datetime import timedelta, datetime
    
    # Обработка параметров фильтрации по дате
    start_date_str = request.GET.get('start')
    end_date_str = request.GET.get('end')
    
    date_filter = Q()
    filter_active = False
    
    if start_date_str and end_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').replace(tzinfo=timezone.get_current_timezone())
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').replace(hour=23, minute=59, second=59, tzinfo=timezone.get_current_timezone())
            
            # Проверяем, что даты валидны
            if start_date <= end_date:
                date_filter = Q(completed_at__gte=start_date, completed_at__lte=end_date)
                filter_active = True
        except (ValueError, TypeError):
            # Если ошибка парсинга дат, игнорируем фильтр
            pass
    
    # Общая статистика по тестам
    total_tests = Test.objects.count()
    active_tests = Test.objects.filter(status='published').count()
    archived_tests = Test.objects.filter(status='archived').count()
    
    # Статистика по результатам
    results_filter = Q(status__in=['passed', 'failed'])
    if filter_active:
        results_filter &= date_filter
    
    test_results = TestResult.objects.filter(results_filter)
    
    total_attempts = TestResult.objects.count()
    total_completed = test_results.count()
    avg_score = test_results.aggregate(avg=Avg('percentage'))['avg'] or 0
    pass_rate = test_results.filter(
        status='passed'
    ).count() / total_completed * 100 if total_completed > 0 else 0
    
    # Статистика по пользователям
    from django.contrib.auth.models import User
    from student_profile.models import StudentProfile
    from teacher_profile.models import TeacherProfile
    
    total_students = StudentProfile.objects.count()
    total_teachers = TeacherProfile.objects.count()
    active_students = User.objects.filter(
        is_active=True, 
        student_profile__isnull=False
    ).count()
    
    # Статистика по месяцам
    now = timezone.now()
    start_month = now.replace(day=1) - timedelta(days=30*5)  # 6 месяцев назад
    if filter_active and start_date < start_month:
        start_month = start_date.replace(day=1)
    
    monthly_stats = []
    
    for i in range(6):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(seconds=1)
        
        month_filter = Q(
            completed_at__gte=month_start,
            completed_at__lt=month_end,
            status__in=['passed', 'failed']
        )
        
        if filter_active:
            month_filter &= date_filter
        
        month_results = TestResult.objects.filter(month_filter)
        
        month_avg = month_results.aggregate(avg=Avg('percentage'))['avg'] or 0
        month_count = month_results.count()
        month_pass_rate = month_results.filter(
            status='passed'
        ).count() / month_count * 100 if month_count > 0 else 0
        
        monthly_stats.append({
            'month': month_start.strftime('%b'),
            'avg': round(month_avg, 1),
            'count': month_count,
            'pass_rate': round(month_pass_rate, 1)
        })
    
    monthly_stats.reverse()
    
    # Получаем топ-5 тестов по количеству прохождений
    test_filter = Q()
    if filter_active:
        test_filter = Q(results__completed_at__gte=start_date, results__completed_at__lte=end_date)
    
    popular_tests = Test.objects.annotate(
        attempts_count=Count('results', filter=test_filter)
    ).order_by('-attempts_count')[:5]
    
    # Получаем топ-5 сложных тестов (с низким процентом прохождения)
    difficult_tests = Test.objects.annotate(
        completed_count=Count('results', filter=Q(results__status__in=['passed', 'failed']) & test_filter),
        passed_count=Count('results', filter=Q(results__status='passed') & test_filter),
        pass_rate=100.0 * F('passed_count') / Greatest(F('completed_count'), Value(1))
    ).filter(
        completed_count__gte=5  # Минимум 5 прохождений для статистической значимости
    ).order_by('pass_rate')[:5]
    
    # Статистика по группам
    from group_info.models import GroupInfo
    
    group_filter = Q()
    if filter_active:
        group_filter = Q(
            students__user__test_results__completed_at__gte=start_date,
            students__user__test_results__completed_at__lte=end_date
        )
    
    groups = GroupInfo.objects.annotate(
        students_count=Count('students'),
        avg_score=Avg(
            'students__user__test_results__percentage', 
            filter=Q(students__user__test_results__status__in=['passed', 'failed']) & group_filter
        ),
        tests_count=Count(
            'students__user__test_results',
            filter=group_filter,
            distinct=True
        )
    ).order_by('-students_count')[:10]
    
    for group in groups:
        group.avg_score = round(group.avg_score or 0, 1)
    
    context = {
        'user': request.user,
        'total_tests': total_tests,
        'active_tests': active_tests,
        'archived_tests': archived_tests,
        'total_attempts': total_attempts,
        'total_completed': total_completed,
        'avg_score': round(avg_score, 1),
        'pass_rate': round(pass_rate, 1),
        'total_students': total_students,
        'total_teachers': total_teachers,
        'active_students': active_students,
        'monthly_stats': monthly_stats,
        'popular_tests': popular_tests,
        'difficult_tests': difficult_tests,
        'groups': groups,
        'filter_active': filter_active,
        'start_date': start_date_str if filter_active else '',
        'end_date': end_date_str if filter_active else ''
    }
    
    return render(request, 'main_app/performance_analytics.html', context)

@require_GET
def get_group_stats(request, year, month):
    """
    Получает статистику по группам за указанный месяц и год.
    Возвращает JSON с данными для графиков по группам.
    """
    try:
        from for_testing.models import TestResult
        from django.db.models import Avg, Count, Q

        month_start = timezone.datetime(year, month, 1, tzinfo=timezone.get_current_timezone())
        month_end = (month_start + timedelta(days=31)).replace(day=1) - timedelta(seconds=1)

        # Статистика по группам за выбранный месяц
        group_stats = GroupInfo.objects.annotate(
            students_count=Count('students'),
            tests_count=Count(
                'students__user__test_results',
                filter=Q(
                    students__user__test_results__completed_at__gte=month_start,
                    students__user__test_results__completed_at__lte=month_end,
                    students__user__test_results__status__in=['passed', 'failed']
                ),
                distinct=True
            ),
            avg_score=Avg(
                'students__user__test_results__percentage',
                filter=Q(
                    students__user__test_results__completed_at__gte=month_start,
                    students__user__test_results__completed_at__lte=month_end,
                    students__user__test_results__status__in=['passed', 'failed']
                )
            )
        ).order_by('-students_count')[:10]
        
        data = {
            'labels': [group.name for group in group_stats],
            'students_data': [group.students_count for group in group_stats],
            'tests_data': [group.tests_count or 0 for group in group_stats],
            'avg_scores': [round(group.avg_score or 0, 1) for group in group_stats]
        }
        
        return JsonResponse(data)
    except Exception as e:
        print(str(e))
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def statistics_analysis(request):
    """
    Страница анализа статистики для администратора.
    Содержит расширенную аналитику по системе тестирования.
    """
    # Проверка, что пользователь - администратор
    if not hasattr(request.user, 'admin_profile'):
        return redirect('dashboard')
    
    from for_testing.models import Test, TestResult, TestQuestion, TestResultsQuestion
    from django.db.models import Avg, Count, Max, Min, Q, F, Case, When, Value, IntegerField, Sum, FloatField
    from django.db.models.functions import TruncMonth, TruncWeek, TruncDay, ExtractHour
    from django.db.models.expressions import Window
    from django.db.models.functions import Rank
    from django.utils import timezone
    from datetime import timedelta, datetime
    
    # Текущая дата для анализа
    now = timezone.now()
    start_date = now - timedelta(days=90)  # Анализ за последние 90 дней
    last_30_days = now - timedelta(days=30) # Для активных пользователей за 30 дней
    
    # Общая статистика системы
    total_tests = Test.objects.count()
    total_questions = Test.objects.aggregate(sum=Sum('total_questions'))['sum'] or 0
    total_results = TestResult.objects.count()
    completed_results = TestResult.objects.filter(status__in=['passed', 'failed']).count()
    
    # Расчет процента завершенных тестов и активных пользователей
    completed_percentage = round((completed_results / total_results) * 100, 1) if total_results > 0 else 0
    
    # Активные пользователи (те, кто начал тест в последние 30 дней)
    active_users = TestResult.objects.filter(
        started_at__gte=last_30_days
    ).values('student').distinct().count()
    
    # Анализ посещаемости и активности (по дням недели)
    weekday_names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
    weekday_data = []
    
    for i in range(7):
        weekday_stats = TestResult.objects.filter(
            started_at__gte=start_date,
            started_at__week_day=i+1  # Django использует 1-7 для дней недели (1=воскресенье)
        ).aggregate(
            count=Count('id'),
            avg_score=Avg('percentage', filter=Q(status__in=['passed', 'failed']))
        )
        
        weekday_idx = i
        if i == 0:  # Воскресенье в Django = 1, но мы выводим его в конце
            weekday_idx = 6
        else:
            weekday_idx = i - 1
            
        weekday_data.append({
            'day': weekday_names[weekday_idx],
            'count': weekday_stats['count'],
            'avg_score': round(weekday_stats['avg_score'] or 0, 1)
        })
    
    print("Weekday data:", weekday_data)  # Отладка
    
    # Активность по часам суток
    hourly_data = []
    for hour in range(24):
        hour_stats = TestResult.objects.filter(
            started_at__gte=start_date,
            started_at__hour=hour
        ).aggregate(
            count=Count('id')
        )
        
        hourly_data.append({
            'hour': f"{hour}:00",
            'count': hour_stats['count']
        })
    
    print("Hourly data (first 5 hours):", hourly_data[:5])  # Отладка
    
    # Статистика прогресса (динамика результатов по неделям)
    weekly_data = []
    for i in range(13):  # 13 недель ~ 90 дней
        week_start = now - timedelta(days=now.weekday(), weeks=i)
        week_end = week_start + timedelta(days=6)
        
        week_results = TestResult.objects.filter(
            completed_at__gte=week_start,
            completed_at__lte=week_end,
            status__in=['passed', 'failed']
        )
        count = week_results.count()
        
        if count > 0:
            passed_count = week_results.filter(status='passed').count()
            avg_score = week_results.aggregate(avg=Avg('percentage'))['avg'] or 0
            pass_rate = (passed_count * 100.0) / count if count > 0 else 0
        else:
            avg_score = 0
            pass_rate = 0
        
        weekly_data.append({
            'week': f"{week_start.strftime('%d.%m')} - {week_end.strftime('%d.%m')}",
            'count': count,
            'avg_score': round(avg_score, 1),
            'pass_rate': round(pass_rate, 1)
        })
    
    weekly_data.reverse()  # От старых к новым
    print("Weekly data (first 3 weeks):", weekly_data[:3])  # Отладка
    
    # Топ категорий тестов (по уровню сложности)
    topic_stats = Test.objects.values('difficulty').annotate(
        count=Count('id'),
        total_attempts=Count('results'),
        avg_score=Avg('results__percentage', filter=Q(results__status__in=['passed', 'failed'])),
        difficulty_rate=100 - Avg(
            Case(
                When(results__status='passed', then=100),
                When(results__status='failed', then=0),
                default=Value(None),
                output_field=FloatField()
            )
        )
    ).exclude(difficulty='').order_by('-count')[:10]
    
    # Выявление наиболее сложных вопросов - используем TestQuestion вместо Question и Answer
    difficult_questions = []
    
    # Анализ сложности вопросов на основе результатов - снижаем порог до 1 ответа для большего охвата
    question_stats = TestResultsQuestion.objects.values('question__id', 'question__question_text', 'question__test__title').annotate(
        incorrect_count=Count('id', filter=Q(is_correct='incorrect')),
        partial_count=Count('id', filter=Q(is_correct='partial')),
        correct_count=Count('id', filter=Q(is_correct='correct')),
        total_count=Count('id')
    ).filter(total_count__gte=1)  # Минимум 1 ответ для анализа
    
    # Расчет процента ошибок для каждого вопроса
    for question in question_stats:
        if question['total_count'] > 0:
            error_rate = (question['incorrect_count'] * 100.0) / question['total_count']
            question['error_rate'] = round(error_rate, 1)
            difficult_questions.append(question)
    
    # Сортировка по убыванию процента ошибок и выбор топ-10
    difficult_questions = sorted(
        difficult_questions, 
        key=lambda x: x['error_rate'], 
        reverse=True
    )[:10]
    
    print(f"Found {len(difficult_questions)} difficult questions")  # Отладка
    
    # Распределение сложности вопросов - реальные данные вместо захардкоженных
    # Определяем сложность на основе процента правильных ответов - снижаем порог до 1 ответа
    all_question_stats = TestResultsQuestion.objects.values('question__id').annotate(
        total_answers=Count('id'),
        correct_answers=Count('id', filter=Q(is_correct='correct')),
    ).filter(total_answers__gte=1)  # Минимум 1 ответ для анализа
    
    # Счетчики для каждой категории сложности
    easy_count = 0
    medium_count = 0
    hard_count = 0
    
    for q in all_question_stats:
        if q['total_answers'] > 0:
            correct_percentage = (q['correct_answers'] * 100.0) / q['total_answers']
            
            if correct_percentage >= 70:
                easy_count += 1
            elif correct_percentage >= 30:
                medium_count += 1
            else:
                hard_count += 1
    
    # Данные для круговой диаграммы сложности вопросов
    difficulty_distribution = [easy_count, medium_count, hard_count]
    
    print(f"Difficulty distribution: Easy={easy_count}, Medium={medium_count}, Hard={hard_count}")  # Отладка
    
    # Если нет данных, добавляем примерные для отображения
    if sum(difficulty_distribution) == 0:
        print("No real data for difficulty distribution, using sample data")
        difficulty_distribution = [5, 8, 3]  # Примерные данные только если нет реальных
    
    context = {
        'user': request.user,
        'total_tests': total_tests,
        'total_questions': total_questions,
        'total_results': total_results,
        'completed_results': completed_results,
        'completed_percentage': completed_percentage,
        'active_users': active_users,
        'weekday_data': weekday_data,
        'hourly_data': hourly_data,
        'weekly_data': weekly_data,
        'topic_stats': topic_stats,
        'difficult_questions': difficult_questions,
        'difficulty_distribution': difficulty_distribution
    }
    
    return render(request, 'main_app/statistics_analysis.html', context)