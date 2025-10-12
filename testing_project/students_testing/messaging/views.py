from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from messaging.models import Message
from messaging.forms import MessageForm
from django.db.models import Q
from django.http import JsonResponse

@login_required
def inbox(request):
    # Количество непрочитанных личных сообщений
    unread_count = Message.objects.filter(recipient_id=request.user, is_read=False).count()

    # Только личные входящие сообщения (исключая отправленные самим пользователем)
    incoming_messages = Message.objects.filter(
        recipient_id=request.user
    ).exclude(sender_id=request.user).order_by('-time_mess')

    # Последние 3 личных входящих сообщения (для отображения на главной или в виджете)
    last_sent_messages = incoming_messages[:4]

    # Определяем базовый шаблон по роли пользователя
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'  # Резервный шаблон

    return render(request, 'messaging/inbox.html', {
        'base_template': base_template,
        'unread_count': unread_count,
        'profile_type': profile_type,
        'last_sent_messages': last_sent_messages,
        'incoming_messages': incoming_messages,
    })



@login_required
def compose_message(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender_id = request.user
            message.save()
            form.save_m2m()
            return redirect('messaging:inbox')
    else:
        form = MessageForm()

    # шаблон выбирается в зависимости от роли
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'

    return render(request, 'messaging/compose.html', {
        'form': form,
        'profile_type': profile_type,
        'base_template': base_template
    })

@login_required
def all_incoming_messages(request):
    # Только непрочитанные личные сообщения, отправленные не самим пользователем
    incoming_messages = Message.objects.filter(
        recipient_id=request.user,
        is_read=False
    ).exclude(sender_id=request.user).order_by('-time_mess')

    # Количество непрочитанных сообщений (можно просто взять из запроса выше)
    unread_count = incoming_messages.count()

    # Определяем базовый шаблон по роли пользователя
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'

    return render(request, 'messaging/all_incoming_messages.html', {
        'unread_count': unread_count,
        'incoming_messages': incoming_messages,
        'base_template': base_template,
        'profile_type': profile_type
    })


@login_required
def message_detail(request, pk):
    # Получаем сообщение по id
    message = get_object_or_404(Message, pk=pk)

    if message.recipient_id is not None and not message.is_read and message.recipient_id != request.user:
        message.is_read = True
        message.save()

        
    # шаблон выбирается в зависимости от роли
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'

    
    return render(request, 'messaging/message_detail.html', {
        'message': message,
        'base_template': base_template,
        'profile_type': profile_type,
    })

@login_required
def mark_as_read_and_remove(request, pk):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            message = Message.objects.get(pk=pk, recipient_id=request.user.id)
            message.is_read = True
            message.save()
            return JsonResponse({'status': 'success'})
        except Message.DoesNotExist:
            return JsonResponse({'status': 'error'}, status=404)
    return JsonResponse({'status': 'invalid request'}, status=400)


@login_required
def common_messages(request):
    role_filters = Q()

    # Добавляем фильтры строго по роли пользователя
    if hasattr(request.user, 'student_profile'):
        role_filters |= Q(send_to_group_id=request.user.student_profile.group)
        role_filters |= Q(send_to_student=True)

    if hasattr(request.user, 'teacher_profile'):
        role_filters |= Q(send_to_teacher=True)

    if hasattr(request.user, 'admin_profile'):
        role_filters |= Q(send_to_admin=True)

    # Фильтр для сообщений для всех
    role_filters |= Q(send_to_all=True)

    # Итоговый фильтр: только НЕ личные сообщения (recipient_id = null), подходящие по роли
    messages = Message.objects.filter(
        role_filters,
        recipient_id__isnull=True,
        is_read=False
    ).exclude(sender_id=request.user).order_by('-time_mess')


    # Определяем шаблон по роли
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'

    return render(request, 'messaging/all_incoming_messages.html', {
        'incoming_messages': messages,
        'base_template': base_template,
        'profile_type': profile_type
    })


def sent_messages(request):
    sent = Message.objects.filter(sender_id=request.user).order_by('-time_mess')

    # Определяем шаблон по роли
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'

    return render(request, 'messaging/all_incoming_messages.html', {
        'incoming_messages': sent,
        'base_template': base_template,
        'profile_type': profile_type
    })

def all_messages(request):
    # Общие фильтры для массовых рассылок
    common_filters = Q()

    # Фильтры для сообщений, которые были отправлены или адресованы конкретному пользователю
    if hasattr(request.user, 'student_profile'):
        # Для студента фильтруем только на сообщения, которые ему отправлены или на группу, в которой он состоит
        common_filters |= Q(recipient_id=request.user) | Q(send_to_student=True) | Q(send_to_group_id=request.user.student_profile.group) | Q(send_to_all=True)
    
    if hasattr(request.user, 'teacher_profile'):
        # Для преподавателя фильтруем только на сообщения, которые ему отправлены или предназначены для преподавателей
        common_filters |= Q(recipient_id=request.user) | Q(send_to_teacher=True) | Q(send_to_all=True)
    
    if hasattr(request.user, 'admin_profile'):
        # Для администратора фильтруем только на сообщения, которые ему отправлены или предназначены для администраторов
        common_filters |= Q(recipient_id=request.user) | Q(send_to_admin=True) | Q(send_to_all=True)

    # Также добавляем фильтрацию для сообщений, которые сам пользователь отправил
    common_filters |= Q(sender_id=request.user)

    # Получаем все сообщения, отправленные или адресованные пользователю, с учетом фильтров
    all_messages = Message.objects.filter(common_filters).order_by('-time_mess')

    # Определяем базовый шаблон и тип профиля в зависимости от роли пользователя
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    elif hasattr(request.user, 'student_profile'):
        base_template = 'student_profile/base_student_profile.html'
        profile_type = 'student'
    else:
        base_template = 'base_template.html'

    return render(request, 'messaging/all_incoming_messages.html', {
        'incoming_messages': all_messages,
        'base_template': base_template,
        'profile_type': profile_type
    })
