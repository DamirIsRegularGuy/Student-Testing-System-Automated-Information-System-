from django.db import models
from django.contrib.auth.models import User
from group_info.models import GroupInfo

class Message(models.Model):
    sender_id = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='Отправитель'
    )
    
    # Получатель (может быть NULL для массовой рассылки)
    recipient_id = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages',
        null=True,
        blank=True,
        verbose_name='Получатель'
    )
    
    # Текст сообщения
    content = models.TextField(verbose_name='Содержимое')
    
    # Время отправки
    time_mess = models.DateTimeField(auto_now_add=True, verbose_name='Время отправки')
    
    # Прочитано ли сообщение
    is_read = models.BooleanField(default=False, verbose_name='Прочитано')
    
    # Тип сообщения
    MESSAGE_TYPES = (
        ('important', 'Важное'),
        ('congratulation', 'Поздравление'),
        ('praise', 'Хвалебное письмо'),
        ('warning', 'Предупреждение'),
        ('info', 'Обычное сообщение'),
    )
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPES,
        default='info',
        verbose_name='Тип сообщения'
    )
    
    # Флаги массовой рассылки
    send_to_teacher = models.BooleanField(default=False, verbose_name='Всем преподавателям')
    send_to_student = models.BooleanField(default=False, verbose_name='Всем студентам')
    send_to_admin = models.BooleanField(default=False, verbose_name='Всем администраторам')
    send_to_all = models.BooleanField(default=False, verbose_name='Всем пользователям')
    
    # Отправка конкретной группе
    send_to_group_id = models.ForeignKey(
        GroupInfo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Конкретной группе'
    )

    def __str__(self):
        return f"{self.sender_id.username}: {self.content[:50]} ({self.message_type})"

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['-time_mess']  # Сортировка по убыванию времени
