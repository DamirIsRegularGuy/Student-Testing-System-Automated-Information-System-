from django.shortcuts import render, redirect, get_object_or_404
from teacher_profile.models import TeacherProfile
from student_profile.models import StudentProfile
from django.views.generic import ListView, DetailView
from group_info.models import GroupInfo
from django.db.models import Count, Avg, F, Q, Case, When, FloatField
from group_info.forms import GroupUpdateForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from for_testing.models import Test, TestResult, TestQuestion, StudentAnswer
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.http import JsonResponse
from django.contrib import messages
from django.db.models.functions import TruncMonth

@login_required
def teacher_dashboard(request):
    user = request.user
    
    # Получаем тесты, созданные преподавателем
    tests = Test.objects.filter(creator=user)
    tests_count = tests.count()
    published_tests = tests.filter(status='published').count()
    
    # Получаем только студентов для статистики результатов
    student_users = User.objects.filter(student_profile__isnull=False)
    
    # Статистика попыток и уникальных студентов
    test_attempts = TestResult.objects.filter(
        test__creator=user,
        student__in=student_users
    ).count()
    
    students_count = User.objects.filter(
        test_results__test__creator=user,
        student_profile__isnull=False
    ).distinct().count()
    
    # Недавно созданные тесты
    recent_tests = tests.order_by('-created_at')[:5]
    
    # Статистика прохождения тестов
    test_stats = []
    for test in tests.filter(status='published'):
        # Получаем результаты для этого теста
        results = TestResult.objects.filter(
            test=test,
            student__in=student_users,
            status__in=['completed', 'passed', 'failed']
        )
        
        students_count_for_test = results.values('student').distinct().count()
        
        if students_count_for_test > 0:
            avg_score = results.aggregate(avg=Avg('percentage'))['avg'] or 0
            passed_count = results.filter(status='passed').count()
            total_count = results.count()
            pass_rate = (passed_count / total_count * 100) if total_count > 0 else 0
            
            test_stats.append({
                'id': test.id,
                'title': test.title,
                'students_count': students_count_for_test,
                'avg_score': avg_score,
                'pass_rate': pass_rate
            })
    
    # Сортируем по количеству студентов (от большего к меньшему)
    test_stats.sort(key=lambda x: x['students_count'], reverse=True)
    test_stats = test_stats[:5]  # Только 5 самых популярных тестов
    
    # Получаем группы, закрепленные за преподавателем
    groups = []
    if hasattr(user, 'teacher_profile'):
        groups_queryset = GroupInfo.objects.filter(
            curator=user.teacher_profile
        )
        
        for group in groups_queryset:
            groups.append({
                'id': group.id,
                'name': group.name,
                'students_count': group.students.count(),
                'course': group.course,
                'faculty': group.faculty,
            })
    
    context = {
        'user': user,
        'user_profile': user.teacher_profile if hasattr(user, 'teacher_profile') else None,
        'tests_count': tests_count,
        'published_tests': published_tests,
        'test_attempts': test_attempts,
        'students_count': students_count,
        'recent_tests': recent_tests,
        'test_stats': test_stats,
        'groups': groups
    }
    
    return render(request, 'teacher_profile/teacher_home.html', context)

class GroupListView(ListView):
    model = GroupInfo
    template_name = 'teacher_profile/group_list.html'
    context_object_name = 'groups'

    def get_queryset(self):
        teacher = self.request.user.teacher_profile
        return GroupInfo.objects.filter(curator=teacher).annotate(student_count=Count('students'))

class GroupDetailView(DetailView):
    model = GroupInfo
    template_name = 'teacher_profile/group_detail.html'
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


def GroupStudentList(request, pk=None):
    groups = GroupInfo.objects.all()
    selected_group = get_object_or_404(GroupInfo, id=pk)
    students = StudentProfile.objects.filter(group=selected_group)

    context = {
        'users': students,
        'selected_group': selected_group,
    }
    return render(request, 'teacher_profile/students_by_group.html', context)

class UserDetailView(DetailView):
    model = User
    template_name = 'teacher_profile/user_detail.html'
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
        
        if hasattr(user, 'student_profile'):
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

@login_required
def test_archive(request):
    """
    View for displaying all tests created by the teacher with their status
    and allowing to manage them (archive/activate/etc.)
    """
    user = request.user
    tests = Test.objects.filter(creator=user).order_by('-created_at')
    
    # Filter by status if requested
    status_filter = request.GET.get('status')
    if status_filter and status_filter in dict(Test.STATUS_CHOICES):
        tests = tests.filter(status=status_filter)
    
    # Search by title if requested
    search_query = request.GET.get('search')
    if search_query:
        tests = tests.filter(title__icontains=search_query)
    
    # Get all groups to use in the assign form
    groups = GroupInfo.objects.all()
    
    context = {
        'tests': tests,
        'status_choices': Test.STATUS_CHOICES,
        'groups': groups,
    }
    
    return render(request, 'teacher_profile/test_archive.html', context)

@login_required
def test_detail(request, pk):
    """
    View detailed information about a test including questions and correct answers
    """
    test = get_object_or_404(Test, pk=pk, creator=request.user)
    questions = TestQuestion.objects.filter(test=test)
    
    # Get group assignment information
    assigned_group = test.group
    
    # Get all available groups for assignment
    available_groups = GroupInfo.objects.all()
    
    # Get test statistics
    test_results = TestResult.objects.filter(test=test)
    total_attempts = test_results.count()
    completed_attempts = test_results.filter(status__in=['completed', 'passed', 'failed']).count()
    avg_score = test_results.filter(status__in=['completed', 'passed', 'failed']).aggregate(avg=Avg('percentage'))['avg'] or 0
    
    context = {
        'test': test,
        'questions': questions,
        'assigned_group': assigned_group,
        'available_groups': available_groups,
        'total_attempts': total_attempts,
        'completed_attempts': completed_attempts,
        'avg_score': avg_score,
    }
    
    return render(request, 'teacher_profile/test_detail.html', context)

@login_required
def update_test_status(request, pk):
    """
    AJAX endpoint to update a test's status (archived/published)
    """
    if request.method == 'POST':
        test = get_object_or_404(Test, pk=pk, creator=request.user)
        new_status = request.POST.get('status')
        
        if new_status in dict(Test.STATUS_CHOICES):
            test.status = new_status
            test.save()
            return JsonResponse({'status': 'success', 'new_status': new_status})
        
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def assign_test_to_group(request, test_pk):
    """
    Endpoint to assign a test to a group
    """
    if request.method == 'POST':
        test = get_object_or_404(Test, pk=test_pk, creator=request.user)
        group_id = request.POST.get('group_id')
        
        try:
            group = GroupInfo.objects.get(pk=group_id)
            test.group = group
            test.save()
            messages.success(request, f'Тест "{test.title}" назначен группе {group.name}')
        except GroupInfo.DoesNotExist:
            messages.error(request, 'Группа не найдена')
        
        return redirect('teacher_profile:test_detail', pk=test_pk)
    
    return redirect('teacher_profile:test_archive')

@login_required
def test_results_overview(request):
    user = request.user
    tests = Test.objects.filter(creator=user)
    test_stats = []
    
    # Для суммарной статистики
    total_attempts = 0
    total_score_sum = 0
    total_score_count = 0
    total_pass_rate_sum = 0
    total_pass_rate_count = 0
    
    for test in tests:
        results = TestResult.objects.filter(test=test)
        attempts = results.count()
        avg_score = results.aggregate(avg=Avg('percentage'))['avg'] or 0
        passed_count = results.filter(status='passed').count()
        pass_rate = (passed_count / attempts * 100) if attempts > 0 else 0
        unique_students = results.values('student').distinct().count()
        
        # Увеличиваем счетчики для общей статистики
        total_attempts += attempts
        
        if attempts > 0:
            total_score_sum += avg_score
            total_score_count += 1
            total_pass_rate_sum += pass_rate
            total_pass_rate_count += 1
        
        test_stats.append({
            'id': test.id,
            'title': test.title,
            'created_at': test.created_at,
            'status': test.get_status_display(),
            'status_code': test.status,
            'attempts': attempts,
            'unique_students': unique_students,
            'avg_score': avg_score,
            'pass_rate': pass_rate,
            'total_questions': test.total_questions,
            'difficulty': test.get_difficulty_display(),
            'group': test.group.name if test.group else None,
        })
    
    # Вычисляем средние значения
    avg_overall_score = total_score_sum / total_score_count if total_score_count > 0 else 0
    avg_pass_rate = total_pass_rate_sum / total_pass_rate_count if total_pass_rate_count > 0 else 0
    
    context = {
        'test_stats': test_stats,
        'tests_count': len(test_stats),
        'total_attempts': total_attempts,
        'avg_overall_score': avg_overall_score,
        'avg_pass_rate': avg_pass_rate,
    }
    return render(request, 'teacher_profile/test_results_overview.html', context)

@login_required
def teacher_help(request):
    """
    Страница с инструкциями и руководством для преподавателей.
    """
    context = {
        'user': request.user
    }
    return render(request, 'teacher_profile/teacher_help.html', context)

@login_required
def teacher_test_analytics(request):
    """
    Страница аналитики тестов для преподавателя.
    Показывает статистику по тестам, которые создал данный преподаватель.
    """
    # Проверка, что пользователь - преподаватель
    if not hasattr(request.user, 'teacher_profile'):
        return redirect('dashboard')
    
    from for_testing.models import Test, TestResult
    from django.db.models import Avg, Count, Max, Min, Q, F
    from django.db.models.functions import TruncMonth
    from django.utils import timezone
    from datetime import timedelta, datetime
    
    # Получаем все тесты, созданные преподавателем
    teacher_tests = Test.objects.filter(creator=request.user)
    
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
    
    # Общая статистика по тестам преподавателя
    total_tests = teacher_tests.count()
    active_tests = teacher_tests.filter(status='published').count()
    archived_tests = teacher_tests.filter(status='archived').count()
    
    # Статистика по результатам тестов
    results_filter = Q(test__in=teacher_tests, status__in=['passed', 'failed'])
    if filter_active:
        results_filter &= date_filter
    
    test_results = TestResult.objects.filter(results_filter)
    
    total_attempts = TestResult.objects.filter(test__in=teacher_tests).count()
    total_completed = test_results.count()
    avg_score = test_results.aggregate(avg=Avg('percentage'))['avg'] or 0
    pass_rate = test_results.filter(
        status='passed'
    ).count() / total_completed * 100 if total_completed > 0 else 0
    
    # Статистика по студентам
    from django.contrib.auth.models import User
    
    unique_students = TestResult.objects.filter(
        test__in=teacher_tests
    ).values('student').distinct().count()
    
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
            test__in=teacher_tests,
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
    
    # Получаем топ-5 популярных тестов преподавателя
    test_filter = Q()
    if filter_active:
        test_filter = Q(results__completed_at__gte=start_date, results__completed_at__lte=end_date)
    
    popular_tests = teacher_tests.annotate(
        attempts_count=Count('results', filter=test_filter)
    ).order_by('-attempts_count')[:5]
    
    # Получаем топ-5 сложных тестов преподавателя
    difficult_tests = teacher_tests.annotate(
        completed_count=Count('results', filter=Q(results__status__in=['passed', 'failed']) & test_filter),
        passed_count=Count('results', filter=Q(results__status='passed') & test_filter),
        pass_rate=100.0 * F('passed_count') / Case(
            When(completed_count=0, then=1),
            default='completed_count',
            output_field=FloatField()
        )
    ).filter(
        completed_count__gte=3  # Минимум 3 прохождения для статистической значимости
    ).order_by('pass_rate')[:5]
    
    # Статистика по группам
    from group_info.models import GroupInfo
    
    group_filter = Q()
    if filter_active:
        group_filter = Q(
            students__user__test_results__test__in=teacher_tests,
            students__user__test_results__completed_at__gte=start_date,
            students__user__test_results__completed_at__lte=end_date
        )
    else:
        group_filter = Q(students__user__test_results__test__in=teacher_tests)
    
    groups = GroupInfo.objects.annotate(
        students_count=Count('students', distinct=True),
        avg_score=Avg(
            'students__user__test_results__percentage', 
            filter=Q(students__user__test_results__status__in=['passed', 'failed'], 
                    students__user__test_results__test__in=teacher_tests) & group_filter
        ),
        tests_count=Count(
            'students__user__test_results',
            filter=group_filter,
            distinct=True
        )
    ).filter(tests_count__gt=0).order_by('-avg_score')[:10]
    
    for group in groups:
        group.avg_score = round(group.avg_score or 0, 1)
    
    context = {
        'user': request.user,
        'teacher': request.user.teacher_profile,
        'total_tests': total_tests,
        'active_tests': active_tests,
        'archived_tests': archived_tests,
        'total_attempts': total_attempts,
        'total_completed': total_completed,
        'avg_score': round(avg_score, 1),
        'pass_rate': round(pass_rate, 1),
        'unique_students': unique_students,
        'monthly_stats': monthly_stats,
        'popular_tests': popular_tests,
        'difficult_tests': difficult_tests,
        'groups': groups,
        'filter_active': filter_active,
        'start_date': start_date_str if filter_active else '',
        'end_date': end_date_str if filter_active else ''
    }
    
    return render(request, 'teacher_profile/teacher_test_analytics.html', context)
