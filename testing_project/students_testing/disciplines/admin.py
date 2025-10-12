from django.contrib import admin
from .models import Discipline, GroupDiscipline

@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'semestr', 'hours', 'type', 'credits', 'is_elective', 'created_by', 'created_at')
    list_filter = ('semestr', 'type', 'is_elective')
    search_fields = ('name', 'description')


@admin.register(GroupDiscipline)
class GroupDisciplineAdmin(admin.ModelAdmin):
    list_display = ('id', 'group', 'discipline', 'teacher', 'academic_year', 'is_active', 'created_at')
    list_filter = ('academic_year', 'is_active')
    search_fields = ('group__name', 'discipline__name', 'teacher__user__last_name')
