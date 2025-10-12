from django.contrib import admin
from .models import TeacherProfile

# Регистрируем модель в админке
@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'teacher_id', 'department', 'position', 'degree', 'birth_dt', 'created_at')
    search_fields = ('user__username', 'teacher_id', 'department')
    list_filter = ('department', 'position')

