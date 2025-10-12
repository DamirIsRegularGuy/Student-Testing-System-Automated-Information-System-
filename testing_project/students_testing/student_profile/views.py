from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from for_testing.models import Test, TestResult
from django.db.models import Avg, Count, Max
from django.utils import timezone
from datetime import timedelta

@login_required
def student_dashboard(request):
    user = request.user
    
    # Получаем статистику
    test_results = TestResult.objects.filter(student=user)
    
    tests_completed = test_results.count()
    tests_passed = test_results.filter(status='passed').count()
    
    # Средний балл
    avg_score = test_results.aggregate(avg=Avg('percentage'))['avg'] or 0
    avg_score = round(avg_score, 1)
    
    # Среднее время прохождения
    time_data = []
    for result in test_results:
        if result.completed_at and result.started_at:
            duration = (result.completed_at - result.started_at).total_seconds()
            if duration > 1 and duration < 24 * 3600:  # от 1 сек до 24 часов
                time_data.append(duration)
    
    avg_time = "Нет данных"
    if time_data:
        avg_time_seconds = sum(time_data) / len(time_data)
        minutes, seconds = divmod(int(avg_time_seconds), 60)
        hours, minutes = divmod(minutes, 60)
        if hours > 0:
            avg_time = f"{hours} ч {minutes} мин"
        else:
            avg_time = f"{minutes} мин {seconds} сек"
    
    # Последние 5 пройденных тестов
    recent_tests = test_results.filter(
        status__in=['passed', 'failed']
    ).select_related('test').order_by('-completed_at')[:5]
    
    # Доступные тесты (опубликованные и подходящие по группе)
    available_tests = Test.objects.filter(
        status='published'
    ).order_by('-created_at')
    
    if hasattr(user, 'student_profile') and user.student_profile.group:
        group_tests = available_tests.filter(group=user.student_profile.group)
        general_tests = available_tests.filter(group__isnull=True)
        available_tests = (group_tests | general_tests).distinct()[:5]
    else:
        available_tests = available_tests.filter(group__isnull=True)[:5]
    
    # Уведомления (заглушка, можно заменить на реальные)
    notifications = [
        {
            'title': 'Доступен новый тест по математике',
            'date': timezone.now() - timedelta(hours=2)
        },
        {
            'title': 'Результаты проверены',
            'date': timezone.now() - timedelta(days=1)
        }
    ]
    
    # Ближайшие дедлайны
    now = timezone.now()
    deadlines = []
    
    for test in available_tests:
        if test.deadline and test.deadline > now:
            days_left = (test.deadline - now).days
            deadlines.append({
                'test': test,
                'deadline': test.deadline,
                'days_left': days_left
            })
    
    deadlines.sort(key=lambda x: x['deadline'])
    deadlines = deadlines[:3]  # Только 3 ближайших дедлайна
    
    context = {
        'user': user,
        'user_profile': user.student_profile if hasattr(user, 'student_profile') else None,
        'tests_completed': tests_completed,
        'tests_passed': tests_passed,
        'avg_score': avg_score,
        'avg_time': avg_time,
        'recent_tests': recent_tests,
        'available_tests': available_tests,
        'notifications': notifications,
        'deadlines': deadlines
    }
    
    return render(request, 'student_profile/student_home.html', context)

@login_required
def student_test_results(request):
    user = request.user
    
    # Получаем все результаты тестов студента
    test_results = TestResult.objects.filter(
        student=user
    ).select_related('test').order_by('-completed_at')
    
    # Статистика
    tests_completed = test_results.count()
    tests_passed = test_results.filter(status='passed').count()
    tests_failed = test_results.filter(status='failed').count()
    
    # Средний балл
    avg_score = test_results.aggregate(avg=Avg('percentage'))['avg'] or 0
    avg_score = round(avg_score, 1)
    
    # Лучший и худший результаты
    best_result = test_results.order_by('-percentage').first() if test_results.exists() else None
    worst_result = test_results.order_by('percentage').first() if test_results.exists() else None
    
    # Статистика по последним месяцам
    monthly_stats = []
    now = timezone.now()
    for i in range(6):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
        month_results = test_results.filter(
            completed_at__gte=month_start, 
            completed_at__lt=month_end,
            status__in=['completed', 'passed', 'failed']  # Только завершенные тесты
        )
        
        if month_results.exists():
            month_avg = month_results.aggregate(avg=Avg('percentage'))['avg'] or 0
            month_max = month_results.aggregate(max_score=Max('percentage'))['max_score'] or 0
            month_count = month_results.count()
            
            monthly_stats.append({
                'month': month_start.strftime('%b'),
                'avg': round(month_avg, 1),
                'max': round(month_max, 1),
                'count': month_count
            })
    
    monthly_stats.reverse()
    
    context = {
        'user': user,
        'test_results': test_results,
        'tests_completed': tests_completed,
        'tests_passed': tests_passed,
        'tests_failed': tests_failed,
        'pass_rate': round(tests_passed / tests_completed * 100, 1) if tests_completed > 0 else 0,
        'avg_score': avg_score,
        'best_result': best_result,
        'worst_result': worst_result,
        'monthly_stats': monthly_stats
    }
    
    return render(request, 'student_profile/student_test_results.html', context)

@login_required
def student_help(request):
    """
    Страница с инструкциями и руководством для студентов.
    """
    context = {
        'user': request.user
    }
    return render(request, 'student_profile/student_help.html', context)
