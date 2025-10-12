from django.db import models
from django.contrib.auth.models import User

class TeacherProfile(models.Model):
    """Модель профиля преподавателя."""
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        verbose_name='Пользователь',
        help_text='Связанная учетная запись пользователя в системе'
    )
    
    teacher_id = models.IntegerField(
        unique=True,
        verbose_name='ID преподавателя',
        help_text='Уникальный идентификационный номер преподавателя'
    )
    
    department = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Кафедра',
        help_text='Кафедра, к которой прикреплен преподаватель'
    )
    
    position = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Должность',
        help_text='Должность преподавателя (доцент, профессор и т.д.)'
    )
    
    degree = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Ученая степень',
        help_text='Ученая степень (кандидат наук, доктор наук и т.д.)'
    )
    
    birth_dt = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата рождения',
        help_text='Дата рождения преподавателя в формате ДД.ММ.ГГГГ'
    )
    
    foto_url = models.URLField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Фотография',
        help_text='Ссылка на фотографию преподавателя'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания',
        help_text='Дата и время создания профиля'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления',
        help_text='Дата и время последнего обновления профиля'
    )

    def __str__(self):
        return f"{self.user.get_full_name()} (ID: {self.teacher_id})"

    class Meta:
        verbose_name = 'Профиль преподавателя'
        verbose_name_plural = 'Профили преподавателей'
        ordering = ['department', 'user__last_name']  # Сортировка по кафедре и фамилии
        indexes = [
            models.Index(fields=['teacher_id']),
            models.Index(fields=['department']),
            models.Index(fields=['position']),
        ]
