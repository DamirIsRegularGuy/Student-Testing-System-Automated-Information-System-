from django.urls import reverse

def navigation_urls(request):
    """
    Добавляет URL-адреса для навигации в контекст шаблона
    """
    return {
        'student_dashboard_url': reverse('student_dashboard'),
        'teacher_dashboard_url': reverse('teacher_profile:teacher_dashboard'),
        'test_page_url': reverse('test_page'),
    } 