from django.contrib import admin
from .models import GroupInfo

@admin.register(GroupInfo)
class GroupInfoAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'faculty', 'direction', 'course', 'curator', 'year_of_admission')
    list_filter = ('faculty', 'course', 'year_of_admission', 'curator')
    search_fields = ('name', 'code', 'direction', 'curator__user__last_name')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'code', 'faculty', 'direction')
        }),
        ('Учебные данные', {
            'fields': ('course', 'year_of_admission', 'curator')
        }),
    )
    
    prepopulated_fields = {'code': ('name', 'year_of_admission')}
    
    autocomplete_fields = ['curator'] 
    
    actions = ['increment_course']
    
    def increment_course(self, request, queryset):
        """Действие для перевода групп на следующий курс"""
        for group in queryset:
            group.course += 1
            group.save()
    increment_course.short_description = "Перевести выбранные группы на следующий курс"