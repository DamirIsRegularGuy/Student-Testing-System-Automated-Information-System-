from django.contrib import admin
from .models import Test, TestQuestion, StudentAnswer, TestResultsQuestion, TestResult

@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'creator', 'status', 'difficulty', 'created_at', 'deadline', 'is_demo')
    list_filter = ('status', 'difficulty', 'is_demo', 'created_at')
    search_fields = ('title', 'creator__username')

@admin.register(TestQuestion)
class TestQuestionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'test', 'type', 'point', 'is_mandatory', 
        'accuracy_rate', 'times_asked', 'times_correct', 'is_active'
    )
    list_filter = ('type', 'is_mandatory', 'is_active')
    search_fields = ('question_text',)
    readonly_fields = ('accuracy_rate', 'times_asked', 'times_correct')
    fieldsets = (
        (None, {
            'fields': ('test', 'question_text', 'type', 'point', 'is_mandatory', 'is_active')
        }),
        ('Ответы', {
            'fields': ('options', 'correct_answer', 'explanation')
        }),
        ('Статистика', {
            'fields': ('accuracy_rate', 'times_asked', 'times_correct', 'master_quest_id')
        }),
    )

@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    list_display = ('student', 'test', 'question', 'submitted_at', 'is_correct')
    list_filter = ('is_correct', 'submitted_at')
    search_fields = ('student__username', 'test__title', 'question__question_text')
    readonly_fields = ('submitted_at',)

@admin.register(TestResultsQuestion)
class TestResultsQuestionAdmin(admin.ModelAdmin):
    list_display = ('student', 'test', 'question', 'is_correct', 'points_earned', 'checked_at')
    list_filter = ('is_correct', 'checked_at')
    search_fields = ('student__username', 'test__title', 'question__question_text')
    readonly_fields = ('checked_at',)

@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'test', 'attempt_number', 'status', 'total_points', 'percentage', 'started_at', 'completed_at')
    list_filter = ('status', 'started_at', 'completed_at')
    search_fields = ('student__username', 'test__title')
    readonly_fields = ('started_at',)