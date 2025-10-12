from django.db import models
from django.contrib.auth.models import User
from group_info.models import GroupInfo
from django.core.validators import MinValueValidator, MaxValueValidator

class StudentProfile(models.Model):
    """Модель профиля студента."""
    
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='student_profile',
        verbose_name='Пользователь',
        help_text='Связанная учетная запись пользователя'
    )
    
    student_id = models.IntegerField(
        unique=True,
        verbose_name='ID студента',
        help_text='Уникальный идентификатор студента'
    )
    
    group = models.ForeignKey(
        GroupInfo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='students',
        verbose_name='Группа',
        help_text='Группа, в которой обучается студент'
    )
    
    birth_dt = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата рождения',
        help_text='Дата рождения в формате ДД.ММ.ГГГГ'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления',
        help_text='Время последнего изменения профиля'
    )
    
    foto_url = models.URLField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Фото профиля',
        help_text='Ссылка на фотографию студента'
    )
    
    year = models.PositiveSmallIntegerField(
        verbose_name='Год обучения',
        validators=[MaxValueValidator(10)],
        default=1,
        help_text='Текущий год обучения (от 1 до 10)'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания',
        help_text='Время создания профиля'
    )

    def __str__(self):
        return f"{self.user.username} - {self.student_id}"

    class Meta:
        verbose_name = 'Профиль студента'
        verbose_name_plural = 'Профили студентов'
        ordering = ['-created_at']  # Сортировка по умолчанию
        indexes = [
            models.Index(fields=['student_id']),  # Индекс для быстрого поиска
            models.Index(fields=['group', 'year']),  # Составной индекс
        ]