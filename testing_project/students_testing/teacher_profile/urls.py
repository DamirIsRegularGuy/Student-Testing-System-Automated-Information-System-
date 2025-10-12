from django.urls import path, include
from . import views

app_name = 'teacher_profile'

urlpatterns = [
    path('', views.teacher_dashboard, name='teacher_dashboard'),
    path('groups/', views.GroupListView.as_view() , name='group_list'),
    path('group-detail/<int:pk>/', views.GroupDetailView.as_view(), name='group_detail'),
    path('group-student/<int:pk>/', views.GroupStudentList, name='group_student_list'),
    path('user-detail/<int:pk>/', views.UserDetailView.as_view(), name='user_detail'),
    
    # Archive related URLs
    path('archive/', views.test_archive, name='test_archive'),
    path('archive/test/<int:pk>/', views.test_detail, name='test_detail'),
    path('archive/test/<int:pk>/update-status/', views.update_test_status, name='update_test_status'),
    path('archive/test/<int:test_pk>/assign-group/', views.assign_test_to_group, name='assign_test_to_group'),
    path('results-overview/', views.test_results_overview, name='test_results_overview'),
    path('help/', views.teacher_help, name='teacher_help'),
    path('test-analytics/', views.teacher_test_analytics, name='teacher_test_analytics'),
]
