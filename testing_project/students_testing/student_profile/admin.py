from django.contrib import admin
from .models import StudentProfile

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    # Поля, которые будут отображаться в списке записей
    list_display = ('user', 'student_id', 'group', 'year', 'created_at')
    
    # Поля, по которым можно фильтровать записи
    list_filter = ('year', 'group', 'created_at')
    
    # Поля, по которым работает поиск
    search_fields = ('user__username', 'student_id', 'group')
    
    # Поля, которые можно редактировать прямо из списка
    list_editable = ('year',)
    
    # Автозаполнение полей при создании записи
    prepopulated_fields = {}
    
    # Группировка полей в форме редактирования
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'student_id', 'group', 'year')
        }),
        ('Дополнительная информация', {
            'fields': ('birth_dt', 'foto_url'),
            'classes': ('collapse',)  # Сворачиваемый блок
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # Запрет на редактирование этих полей (только для чтения)
    readonly_fields = ('created_at', 'updated_at')
    
    # Порядок сортировки по умолчанию
    ordering = ('-created_at',)