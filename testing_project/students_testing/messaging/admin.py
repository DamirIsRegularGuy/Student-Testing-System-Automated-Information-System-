from django.contrib import admin
from django.contrib.auth.models import User
from .models import Message

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender_id', 'recipient_id', 'message_type', 'time_mess', 'is_read', 'content_preview')
    list_filter = ('message_type', 'is_read', 'send_to_teacher', 'send_to_student', 'send_to_admin', 'send_to_all')
    search_fields = ('content', 'sender_id__username', 'recipient_id__username')
    readonly_fields = ('time_mess',)
    fieldsets = (
        (None, {
            'fields': ('sender_id', 'recipient_id', 'content', 'message_type')
        }),
        ('Массовая рассылка', {
            'fields': ('send_to_teacher', 'send_to_student', 'send_to_admin', 'send_to_all', 'send_to_group_id')
        }),
        ('Служебная информация', {
            'fields': ('time_mess', 'is_read')
        }),
    )

    def content_preview(self, obj):
        """Краткий просмотр содержимого сообщения"""
        return obj.content[:50] + ('...' if len(obj.content) > 50 else '')
    content_preview.short_description = 'Содержимое (превью)'

    def save_model(self, request, obj, form, change):
        """Перехват сохранения для массовой рассылки"""
        if not change:  # Только при создании нового сообщения
            if obj.send_to_all:
                recipients = User.objects.all()
            elif obj.send_to_teacher:
                recipients = User.objects.filter(teacher_profile__isnull=False)
            elif obj.send_to_student:
                recipients = User.objects.filter(student_profile__isnull=False)
            elif obj.send_to_admin:
                recipients = User.objects.filter(admin_profile__isnull=False)
            elif obj.send_to_group_id:
                recipients = User.objects.filter(student_profile__group=obj.send_to_group_id)
            else:
                recipients = [obj.recipient_id] if obj.recipient_id else []

            if recipients and not obj.recipient_id:  # Если массовая рассылка
                for recipient in recipients:
                    if recipient != obj.sender_id:  # Не отправляем отправителю
                        Message.objects.create(
                            sender_id=obj.sender_id,
                            recipient_id=recipient,
                            content=obj.content,
                            message_type=obj.message_type
                        )
                return  # Не сохраняем исходную запись, так как создали отдельные сообщения
        super().save_model(request, obj, form, change)