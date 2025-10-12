from django.urls import path, include
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('compose/', views.compose_message, name='compose'),
    path('all_incoming/', views.all_incoming_messages, name='all_incoming_messages'),
    path('<int:pk>/', views.message_detail, name='message_detail'),
    path('<int:pk>/mark-read-and-remove/', views.mark_as_read_and_remove, name='mark_read_and_remove'),
    path('common/', views.common_messages, name='common_messages'),
    path('sent/', views.sent_messages, name='sent_messages'),
    path('archive/', views.all_messages, name='all_messages'),
]