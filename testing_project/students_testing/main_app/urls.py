from django.urls import path, include
from . import views
from for_testing import views as for_testing_views

urlpatterns = [
    path('test_page/', views.testing_dashboard, name='test_page'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('student_dashboard/', include('student_profile.urls')),
    path('teacher_dashboard/', include('teacher_profile.urls', namespace='teacher_profile')),
    path('users_dashboard/', views.users_dashboard, name='users_dashboard'),
    path('create_user/', views.create_user, name='user_create'),
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('user-detail/<int:pk>/', views.UserDetailView.as_view(), name='user_detail'),
    path('user-update/<int:pk>/', views.UserUpdateView.as_view(), name='user_update'),
    path('user-delete/<int:pk>/', views.UserDeleteView.as_view(), name='user_delete'),
    path('user-reset-password/<int:pk>/', views.user_reset_password, name='user_reset_password'),
    path('groups/', views.GroupListView.as_view() , name='group_list'),
    path('group-detail/<int:pk>/', views.GroupDetailView.as_view(), name='group_detail'),
    path('group-update/<int:pk>/', views.GroupUpdateView.as_view(), name='group_update'),
    path('group-delete/<int:pk>/', views.GroupDeleteView.as_view(), name='group_delete'),
    path('create_group/', views.GroupCreateView.as_view(), name='group_create'),
    path('group-student/<int:pk>/', views.GroupStudentList, name='group_student_list'),
    path('get_month_data/', views.get_month_data, name='get_month_data'),
    path('admin/action-log/', for_testing_views.action_log, name='action_log'),
    path('admin/db-manage/', for_testing_views.db_manage, name='db_manage'),
    path('admin/db-manage/<str:table_name>/', for_testing_views.db_manage, name='db_manage_table'),
    path('admin/analytics/performance/', views.performance_analytics, name='performance_analytics'),
    path('admin/analytics/statistics/', views.statistics_analysis, name='statistics_analysis'),
    path('get_group_stats/<int:year>/<int:month>/', views.get_group_stats, name='get_group_stats'),
    #path('teacher_dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    #path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
]
