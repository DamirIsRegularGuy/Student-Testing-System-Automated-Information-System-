from django import forms
from django.core.exceptions import ValidationError
import json
from main_app.models import AdminProfile
from django.contrib.auth.models import User
from teacher_profile.models import TeacherProfile
from student_profile.models import StudentProfile
from group_info.models import GroupInfo

class UserCreationForm(forms.Form):
    username = forms.CharField(max_length=150, label="Имя пользователя")
    first_name = forms.CharField(max_length=150, label="Имя")
    last_name = forms.CharField(max_length=150, label="Фамилия")
    email = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль", help_text="Минимум 8 символов")
    is_active = forms.BooleanField(
        initial=True,
        required=False,
        label="Активный аккаунт",
        help_text="Снимите галочку для деактивации пользователя"
    )
    
    USER_TYPES = (
        ('', 'Выберите тип'),
        ('admin', 'Администратор'),
        ('teacher', 'Преподаватель'),
        ('student', 'Студент'),
    )
    user_type = forms.ChoiceField(choices=USER_TYPES, label="Тип пользователя", required=False)

    admin_level = forms.ChoiceField(
        choices=AdminProfile.ADMIN_LEVEL_CHOICES if hasattr(AdminProfile, 'ADMIN_LEVEL_CHOICES') 
               else [('superadmin', 'Superadmin'), ('admin', 'Admin'), ('moderator', 'Moderator')],
        required=False,
        label="Уровень доступа"
    )
    permissions = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
        label="Права доступа (JSON)",
        initial='{}'
    )
    admin_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 2}),
        label="Примечания администратора"
    )

    teacher_id = forms.IntegerField(required=False, label="ID преподавателя")
    department = forms.CharField(max_length=255, required=False, label="Кафедра")
    position = forms.CharField(max_length=255, required=False, label="Должность")
    degree = forms.CharField(max_length=255, required=False, label="Учёная степень")

    student_id = forms.IntegerField(required=False, label="ID студента")
    group = forms.ModelChoiceField(
        queryset=GroupInfo.objects.all(),
        empty_label="Выберите группу",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=False,  # Сделать обязательным полем
        label="Группа"
    )
    year = forms.IntegerField(min_value=1, max_value=10, required=False, label="Год обучения")

    birth_dt = forms.DateField(required=False, label="Дата рождения")
    foto_url = forms.URLField(required=False, label="URL фото")

    def clean_permissions(self):
        permissions = self.cleaned_data.get('permissions', '{}')
        try:
            return json.loads(permissions)
        except json.JSONDecodeError:
            raise ValidationError("Введите валидный JSON")

    def clean(self):
        cleaned_data = super().clean()
        user_type = cleaned_data.get('user_type')

        if not self.instance:  # Только для создания нового пользователя
            if not user_type:
                raise ValidationError("Укажите тип пользователя")
            
            if user_type == 'admin':
                if not cleaned_data.get('admin_level'):
                    raise ValidationError("Укажите уровень доступа для администратора")
            
            elif user_type == 'teacher':
                if not cleaned_data.get('teacher_id'):
                    raise ValidationError("Укажите ID преподавателя")
            
            elif user_type == 'student':
                if not cleaned_data.get('group'):
                    raise ValidationError("Укажите группу для студента")

        return cleaned_data

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop('instance', None)
        super().__init__(*args, **kwargs)
        
        if self.instance:
            self.fields['user_type'].disabled = True


class UserUpdateForm(forms.ModelForm):
    # Поля, общие для всех типов пользователей (как в UserCreationForm)
    username = forms.CharField(max_length=150, label="Имя пользователя")
    first_name = forms.CharField(max_length=150, label="Имя")
    last_name = forms.CharField(max_length=150, label="Фамилия")
    email = forms.EmailField(label="Email")
    # Поле password исключим, так как оно не нужно для редактирования
    is_active = forms.BooleanField(
        initial=True,
        required=False,
        label="Активный аккаунт",
        help_text="Снимите галочку для деактивации пользователя"
    )
    
    USER_TYPES = (
        ('', 'Выберите тип'),  # Оставляем для совместимости, хотя оно будет отключено
        ('admin', 'Администратор'),
        ('teacher', 'Преподаватель'),
        ('student', 'Студент'),
    )
    user_type = forms.ChoiceField(choices=USER_TYPES, label="Тип пользователя", required=False)

    # Поля для администратора
    admin_level = forms.ChoiceField(
        choices=AdminProfile.ADMIN_LEVEL_CHOICES if hasattr(AdminProfile, 'ADMIN_LEVEL_CHOICES') 
               else [('superadmin', 'Superadmin'), ('admin', 'Admin'), ('moderator', 'Moderator')],
        required=False,
        label="Уровень доступа"
    )
    permissions = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
        label="Права доступа (JSON)",
        initial='{}'
    )
    admin_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 2}),
        label="Примечания администратора"
    )

    # Поля для преподавателя
    teacher_id = forms.IntegerField(required=False, label="ID преподавателя")
    department = forms.CharField(max_length=255, required=False, label="Кафедра")
    position = forms.CharField(max_length=255, required=False, label="Должность")
    degree = forms.CharField(max_length=255, required=False, label="Учёная степень")

    # Поля для студента
    student_id = forms.IntegerField(required=False, label="ID студента")
    group = forms.ModelChoiceField(
        queryset=GroupInfo.objects.all(),
        empty_label="Выберите группу",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=False,
        label="Группа"
    )
    year = forms.IntegerField(min_value=1, max_value=10, required=False, label="Год обучения")

    # Общие поля для преподавателя и студента
    birth_dt = forms.DateField(required=False, label="Дата рождения")
    foto_url = forms.URLField(required=False, label="URL фото")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Отключаем изменение типа пользователя
        self.fields['user_type'].disabled = True

        # Заполняем начальные данные из профиля
        if self.instance:
            if hasattr(self.instance, 'admin_profile'):
                admin = self.instance.admin_profile
                self.fields['user_type'].initial = 'admin'
                self.fields['admin_level'].initial = admin.admin_level
                permissions = admin.permissions
                if isinstance(permissions, str):
                    try:
                        permissions = json.loads(permissions)
                    except json.JSONDecodeError:
                        permissions = {}
                self.fields['permissions'].initial = json.dumps(permissions if permissions is not None else {})
                self.fields['admin_notes'].initial = admin.notes
            elif hasattr(self.instance, 'teacher_profile'):
                teacher = self.instance.teacher_profile
                self.fields['user_type'].initial = 'teacher'
                self.fields['teacher_id'].initial = teacher.teacher_id
                self.fields['department'].initial = teacher.department
                self.fields['position'].initial = teacher.position
                self.fields['degree'].initial = teacher.degree
                self.fields['birth_dt'].initial = teacher.birth_dt
                self.fields['foto_url'].initial = teacher.foto_url
            elif hasattr(self.instance, 'student_profile'):
                student = self.instance.student_profile
                self.fields['user_type'].initial = 'student'
                self.fields['student_id'].initial = student.student_id
                self.fields['group'].initial = student.group
                self.fields['year'].initial = student.year
                self.fields['birth_dt'].initial = student.birth_dt
                self.fields['foto_url'].initial = student.foto_url

    def clean_permissions(self):
        permissions = self.cleaned_data.get('permissions', '{}')
        user_type = self.cleaned_data.get('user_type')
        print(f"Cleaning permissions: {permissions}, Type: {type(permissions)}") 
        
        if user_type == 'admin':
            if not permissions:
                return {}
            try:
                return json.loads(permissions)
            except json.JSONDecodeError:
                try:
                    corrected = permissions.replace("True", "true").replace("False", "false").replace("'", '"')
                    return json.loads(corrected)
                except json.JSONDecodeError:
                    raise ValidationError("Введите валидный JSON")
        return None

    def clean(self):
        cleaned_data = super().clean()
        user_type = cleaned_data.get('user_type')

        # Валидация для редактирования (можно убрать обязательность, если не нужно)
        if user_type == 'admin' and not cleaned_data.get('admin_level'):
            raise ValidationError("Укажите уровень доступа для администратора")
        elif user_type == 'teacher' and not cleaned_data.get('teacher_id'):
            raise ValidationError("Укажите ID преподавателя")
        elif user_type == 'student' and not cleaned_data.get('group'):
            raise ValidationError("Укажите группу для студента")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)  # Сохраняем User, но пока не в базе
        if commit:
            user.save()

            # Обновляем профиль в зависимости от типа пользователя
            if self.cleaned_data['user_type'] == 'admin':
                admin, created = AdminProfile.objects.get_or_create(user=user)
                admin.admin_level = self.cleaned_data['admin_level']
                admin.permissions = self.cleaned_data['permissions']
                admin.notes = self.cleaned_data['admin_notes']
                admin.save()
            elif self.cleaned_data['user_type'] == 'teacher':
                teacher, created = TeacherProfile.objects.get_or_create(user=user)
                teacher.teacher_id = self.cleaned_data['teacher_id']
                teacher.department = self.cleaned_data['department']
                teacher.position = self.cleaned_data['position']
                teacher.degree = self.cleaned_data['degree']
                teacher.birth_dt = self.cleaned_data['birth_dt']
                teacher.foto_url = self.cleaned_data['foto_url']
                teacher.save()
            elif self.cleaned_data['user_type'] == 'student':
                student, created = StudentProfile.objects.get_or_create(user=user)
                student.student_id = self.cleaned_data['student_id']
                student.group = self.cleaned_data['group']
                student.year = self.cleaned_data['year']
                student.birth_dt = self.cleaned_data['birth_dt']
                student.foto_url = self.cleaned_data['foto_url']
                student.save()

        return user