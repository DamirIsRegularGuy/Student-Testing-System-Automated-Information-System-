from django.urls import path, include
from . import views

app_name = 'for_testing'

urlpatterns = [
    path('', views.render_layout, name='render_layout'),
    path('test_cr', views.test_render, name='test_create'),
    path('create-test-details/', views.create_test_details, name='create_test_details'),
    path('save-test/', views.save_test, name='save_test'),
    path('select_test/', views.select_test, name='select_test'),
    path('answer_test/<int:test_id>/', views.answer_test, name='answer_test'),
    path('submit_answers/<int:test_id>/', views.submit_answers, name='submit_answers'),
    path('delete_test/<int:test_id>/', views.delete_test, name='delete_test'),
    path('test_results/<int:test_id>/', views.test_results, name='test_results'),
    path('test_statistics/<int:test_id>/', views.test_statistics, name='test_statistics'),
    path('student_test_statistics/<int:test_id>/', views.student_test_statistics, name='student_test_statistics'),
    path('save_answer/<int:test_id>/<int:question_id>/', views.save_answer, name='save_answer'),
    path('get_test_status/<int:test_id>/', views.get_test_status, name='get_test_status'),
    path('profile/', views.profile, name='profile'),
    path('edit_test/<int:test_id>/', views.edit_test, name='edit_test'),
    path('open-questions/', views.open_questions_tests, name='open_questions_tests'),
    path('open-questions/<int:test_id>/', views.open_questions_students, name='open_questions_students'),
    path('open-questions/<int:test_id>/<int:student_id>/', views.open_questions_attempts, name='open_questions_attempts'),
    path('open-questions/<int:test_id>/<int:student_id>/<int:attempt>/', views.open_questions_review, name='open_questions_review'),
]
