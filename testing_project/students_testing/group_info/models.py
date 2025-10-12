from django.db import models
from teacher_profile.models import TeacherProfile

class GroupInfo(models.Model):
    name = models.CharField("Название группы", max_length=255)
    code = models.CharField("Код группы", max_length=50, unique=True)
    faculty = models.CharField("Факультет", max_length=255)
    direction = models.CharField("Направление подготовки", max_length=255)
    course = models.PositiveIntegerField("Курс", default=1)
    year_of_admission = models.PositiveIntegerField("Год набора")
    
    curator = models.ForeignKey(
        TeacherProfile,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True,
        related_name='groups',
        verbose_name="Куратор группы"
    )
    
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        verbose_name = "Группа"
        verbose_name_plural = "Группы"
        ordering = ['-year_of_admission', 'name']