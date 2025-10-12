from django.db import models
from django.contrib.auth import get_user_model
from disciplines.models import GroupDiscipline
from group_info.models import GroupInfo
from django.contrib.postgres.fields import JSONField

User = get_user_model()

class Test(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('published', 'Опубликован'),
        ('archived', 'В архиве'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Лёгкий'),
        ('medium', 'Средний'),
        ('hard', 'Сложный'),
    ]

    title = models.CharField(max_length=255)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_tests')
    attempts = models.PositiveIntegerField(default=1)
    time_limit = models.PositiveIntegerField(help_text="Время в минутах", null=True, blank=True)
    total_questions = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Новое поле — связь с группой напрямую
    group = models.ForeignKey(GroupInfo, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Группа")
    
    # Оставляем и старое — связь с дисциплиной в группе
    gr_disc = models.ForeignKey(GroupDiscipline, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Дисциплина группы")

    variant = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deadline = models.DateTimeField(null=True, blank=True)
    is_demo = models.BooleanField(default=False)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')

    def __str__(self):
        return f"{self.title} ({self.creator})"
    

class TestQuestion(models.Model):
    class QuestionType(models.TextChoices):
        SINGLE_CHOICE = 'single', 'Один правильный ответ'
        MULTIPLE_CHOICE = 'multiple', 'Несколько правильных ответов'
        TRUE_FALSE = 'boolean', 'Истина/Ложь'
        SHORT_ANSWER = 'short', 'Краткий ответ'
        LONG_ANSWER = 'long', 'Развернутый ответ'
        NUMERIC = 'numeric', 'Число/Формула'
        RANGE = 'range', 'Диапазон значений'
        MATCHING = 'matching', 'Соответствие'
        ORDERING = 'ordering', 'Упорядочивание'
        FILL_BLANK = 'blank', 'Заполнение пропусков'
        IMAGE_SELECT = 'img_select', 'Выбор на изображении'
        IMAGE_MATCH = 'img_match', 'Сопоставление с изображением'
        DRAG_DROP = 'dragdrop', 'Перетаскивание'
        AUDIO_VIDEO = 'media', 'Аудио/Видео'

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    type = models.CharField(max_length=20, choices=QuestionType.choices)
    options = models.JSONField(default=dict, blank=True)  # зависит от типа
    correct_answer = models.JSONField(default=dict, blank=True)
    point = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    is_mandatory = models.BooleanField(default=True)
    master_quest_id = models.IntegerField(null=True, blank=True)
    accuracy_rate = models.FloatField(default=0.0)
    times_asked = models.PositiveIntegerField(default=0)
    times_correct = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    explanation = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Вопрос #{self.id} — {self.type}"
    
class StudentAnswer(models.Model):
    CORRECTNESS_CHOICES = [
        ('correct', 'Полностью правильно'),
        ('partial', 'Частично правильно'),
        ('review', 'Рассмотреть'),
        ('incorrect', 'Неправильно'),
    ]

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='student_answers')
    question = models.ForeignKey(TestQuestion, on_delete=models.CASCADE, related_name='student_answers')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='student_answers')
    answer = models.JSONField(default=dict, blank=True)  # Ответ студента
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_correct = models.CharField(
        max_length=20,
        choices=CORRECTNESS_CHOICES,
        null=True,
        blank=True,
        verbose_name="Правильность"
    )  # Предварительная правильность ответа
    attempt_number = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('test', 'question', 'student', 'attempt_number')
        verbose_name = 'Ответ студента'
        verbose_name_plural = 'Ответы студентов'

    def __str__(self):
        return f"Ответ {self.student} на вопрос {self.question.id} в тесте {self.test.title}"
    

class TestResultsQuestion(models.Model):
    CORRECTNESS_CHOICES = [
        ('correct', 'Полностью правильно'),
        ('partial', 'Частично правильно'),
        ('review', 'Рассмотреть'),
        ('incorrect', 'Неправильно'),
    ]

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='question_results')
    question = models.ForeignKey(TestQuestion, on_delete=models.CASCADE, related_name='question_results')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='question_results')
    student_answer = models.ForeignKey(StudentAnswer, on_delete=models.CASCADE, related_name='question_results', null=True)
    is_correct = models.CharField(
        max_length=20,
        choices=CORRECTNESS_CHOICES,
        default='incorrect',
        verbose_name="Правильность"
    )
    points_earned = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    checked_at = models.DateTimeField(auto_now_add=True)
    attempt_number = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('test', 'question', 'student', 'attempt_number')
        verbose_name = 'Результат вопроса'
        verbose_name_plural = 'Результаты вопросов'

    def __str__(self):
        return f"Результат {self.student} на вопрос {self.question.id} в тесте {self.test.title}"
    
class TestResult(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'В процессе'),
        ('completed', 'Завершено'),
        ('failed', 'Не пройден'),
        ('passed', 'Пройден'),
    ]

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='results')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_results')
    total_points = models.DecimalField(max_digits=7, decimal_places=2, default=0.0)
    max_points = models.DecimalField(max_digits=7, decimal_places=2, default=0.0)
    percentage = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    attempt_number = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('test', 'student', 'attempt_number')
        verbose_name = 'Результат теста'
        verbose_name_plural = 'Результаты тестов'

    def __str__(self):
        return f"Результат {self.student} по тесту {self.test.title} (попытка {self.attempt_number})"