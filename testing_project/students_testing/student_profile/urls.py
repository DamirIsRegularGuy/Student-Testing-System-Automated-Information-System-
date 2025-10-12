from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.student_dashboard, name='student_dashboard'),
    path('test-results/', views.student_test_results, name='student_test_results'),
    path('help/', views.student_help, name='student_help'),
]