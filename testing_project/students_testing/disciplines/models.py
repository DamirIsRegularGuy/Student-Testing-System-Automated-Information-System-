from django.db import models
from teacher_profile.models import TeacherProfile
from group_info.models import GroupInfo
from django.contrib.auth import get_user_model

User = get_user_model()


class Discipline(models.Model):
    name = models.CharField(max_length=255)
    semestr = models.PositiveIntegerField()
    hours = models.PositiveIntegerField()
    type = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    credits = models.DecimalField(max_digits=4, decimal_places=2)
    is_elective = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class GroupDiscipline(models.Model):
    group = models.ForeignKey(GroupInfo, on_delete=models.CASCADE)
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE)
    teacher = models.ForeignKey(TeacherProfile, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    academic_year = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.group} — {self.discipline} ({self.academic_year})"
