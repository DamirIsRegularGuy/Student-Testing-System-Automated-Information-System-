from django import forms
from django.contrib.auth.models import User
from group_info.models import GroupInfo
from .models import Message

class MessageForm(forms.ModelForm):
    recipient_id = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label="Получатель",
        required=False,  # Необязательно при массовой рассылке
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    send_to_group_id = forms.ModelChoiceField(
        queryset=GroupInfo.objects.all(),
        label="Отправить группе",
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Message
        fields = [
            'recipient_id', 'content', 'message_type',
            'send_to_teacher', 'send_to_student', 'send_to_admin',
            'send_to_all', 'send_to_group_id'
        ]
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Введите сообщение...',
                'class': 'form-control'
            }),
            'message_type': forms.Select(attrs={'class': 'form-control'}),
            'send_to_teacher': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'send_to_student': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'send_to_admin': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'send_to_all': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'recipient_id': 'Получатель',
            'content': 'Содержимое',
            'message_type': 'Тип сообщения',
            'send_to_teacher': 'Всем преподавателям',
            'send_to_student': 'Всем студентам',
            'send_to_admin': 'Всем администраторам',
            'send_to_all': 'Всем пользователям',
            'send_to_group_id': 'Отправить группе',
        }

    def clean(self):
        cleaned_data = super().clean()
        recipient_id = cleaned_data.get('recipient_id')
        send_to_teacher = cleaned_data.get('send_to_teacher')
        send_to_student = cleaned_data.get('send_to_student')
        send_to_admin = cleaned_data.get('send_to_admin')
        send_to_all = cleaned_data.get('send_to_all')
        send_to_group_id = cleaned_data.get('send_to_group_id')

        # Проверка: должен быть указан хотя бы один получатель или массовая рассылка
        mass_send_options = [send_to_teacher, send_to_student, send_to_admin, send_to_all, send_to_group_id]
        if not recipient_id and not any(mass_send_options):
            raise forms.ValidationError("Укажите получателя или выберите хотя бы один вариант массовой рассылки.")

        # Проверка: одиночный получатель и массовая рассылка не могут быть выбраны одновременно
        if recipient_id and any(mass_send_options):
            raise forms.ValidationError("Выберите либо одного получателя, либо массовую рассылку, но не оба варианта.")

        return cleaned_data
