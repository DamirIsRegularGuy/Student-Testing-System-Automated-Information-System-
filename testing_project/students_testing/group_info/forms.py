from django import forms
from django_select2.forms import Select2Widget
from group_info.models import GroupInfo
from teacher_profile.models import TeacherProfile

class GroupUpdateForm(forms.ModelForm):
    class Meta:
        model = GroupInfo
        fields = [
            'name', 'code', 'faculty', 'direction', 
            'course', 'year_of_admission', 'curator'
        ]
        labels = {
            'name': 'Название группы',
            'code': 'Код группы',
            'faculty': 'Факультет',
            'direction': 'Направление подготовки',
            'course': 'Курс',
            'year_of_admission': 'Год набора',
            'curator': 'Куратор группы'
        }
        help_texts = {
            'code': 'Уникальный идентификатор группы (например: IT-2023-01)',
            'course': 'Текущий курс обучения (от 1 до 6)',
            'year_of_admission': 'Год, когда группа была сформирована'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
       # Оптимизация запроса для кураторов
        self.fields['curator'].queryset = TeacherProfile.objects.select_related('user').all()
        self.fields['curator'].label_from_instance = lambda obj: f"{obj.user.get_full_name()}"

        # Если редактируем существующую группу, показываем дату создания
        if self.instance and self.instance.pk:
            self.fields['created_at'] = forms.DateTimeField(
                label='Дата создания',
                required=False,
                disabled=True,
                initial=self.instance.created_at
            )


