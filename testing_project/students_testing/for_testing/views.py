from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Test, TestQuestion, GroupInfo, GroupDiscipline, TestResult, StudentAnswer, TestResultsQuestion
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import models, connection
from django.contrib.auth import get_user_model
from itertools import chain
from django.template.loader import render_to_string
import csv

@login_required
def test_render(request):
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

    return render(request, 'for_testing/test_question_create.html',{
        'base_template': base_template,
        'profile_type': profile_type
    })

def test_render_34(request):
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
    return render(request, 'for_testing/test_create.html',{
        'base_template': base_template,
        'profile_type': profile_type
    })

@login_required
def create_test_details(request):
    groups = GroupInfo.objects.all()
    group_disciplines = GroupDiscipline.objects.all()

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

    return render(request, 'for_testing/test_create.html', {
        'groups': groups,
        'group_disciplines': group_disciplines,
        'base_template': base_template,
        'profile_type': profile_type
    })

@login_required
def save_test(request):
    if request.method == 'POST':
        try:
            # Extract test details from the form
            title = request.POST.get('title')
            description = request.POST.get('description', '')
            attempts = int(request.POST.get('attempts', 1))
            time_limit = request.POST.get('time_limit')
            status = request.POST.get('status', 'draft')
            group_id = request.POST.get('group') or None
            gr_disc_id = request.POST.get('gr_disc') or None
            variant = request.POST.get('variant', '')
            deadline = request.POST.get('deadline') or None
            is_demo = request.POST.get('is_demo') == 'on'
            difficulty = request.POST.get('difficulty', 'medium')
            questions_json = request.POST.get('questions')

            # Parse questions
            questions = json.loads(questions_json)

            # Create the Test instance
            test = Test.objects.create(
                title=title,
                creator=request.user,
                attempts=attempts,
                time_limit=int(time_limit) if time_limit else None,
                total_questions=len(questions),
                description=description,
                status=status,
                group_id=group_id if group_id else None,
                gr_disc_id=gr_disc_id if gr_disc_id else None,
                variant=variant,
                deadline=deadline if deadline else None,
                is_demo=is_demo,
                difficulty=difficulty,
            )

            # Create TestQuestion instances
            for q in questions:
                TestQuestion.objects.create(
                    test=test,
                    question_text=q['question_text'],
                    type=q['type'],
                    options=q['options'],
                    correct_answer=q['correct_answer'],
                    point=q['point'],
                    is_mandatory=q['is_mandatory'],
                )

            messages.success(request, "Тест успешно сохранён!")
            return redirect('some_success_url')  # Replace with your desired redirect URL
        except Exception as e:
            messages.error(request, f"Ошибка при сохранении теста: {str(e)}")
            return redirect('for_testing:create_test_details')
    return redirect('for_testing:create_test')


@login_required
def select_test(request):
    users = User.objects.all()
    selected_user_id = request.GET.get('user_id')
    search_query = request.GET.get('search', '')

    # Определение типа пользователя и фильтрация тестов в зависимости от роли
    if hasattr(request.user, 'teacher_profile'):
        # Преподаватели видят только свои тесты
        base_tests = Test.objects.filter(status='published', creator=request.user)
        profile_type = 'teacher'
        base_template = 'teacher_profile/base_teacher_profile.html'
    elif hasattr(request.user, 'admin_profile'):
        # Администраторы видят все тесты
        base_tests = Test.objects.filter(status='published')
        profile_type = 'admin'
        base_template = 'main_app/base_admin_profile.html'
    elif hasattr(request.user, 'student_profile'):
        # Студенты видят только тесты, назначенные их группе
        student_group = request.user.student_profile.group
        if student_group:
            # Тесты, назначенные напрямую группе студента
            group_tests = Test.objects.filter(status='published', group=student_group)
            # Тесты, назначенные через дисциплину группы (gr_disc)
            group_discipline_tests = Test.objects.filter(
                status='published', 
                gr_disc__group=student_group
            )
            # Объединяем два QuerySet без дубликатов
            base_tests = group_tests.union(group_discipline_tests)
        else:
            # Если у студента нет группы, показываем только демо-тесты
            base_tests = Test.objects.filter(status='published', is_demo=True)
        
        profile_type = 'student'
        base_template = 'student_profile/base_student_profile.html'
    else:
        base_tests = Test.objects.filter(status='published', is_demo=True)
        base_template = 'base_template.html'
        profile_type = 'student'

    # Применяем фильтр по пользователю только если он указан и пользователь - администратор
    if selected_user_id and hasattr(request.user, 'admin_profile'):
        tests = base_tests.filter(creator_id=selected_user_id)
    else:
        tests = base_tests

    # Дальнейшая фильтрация по поисковому запросу, если он указан
    if search_query:
        tests = tests.filter(title__icontains=search_query)

    # Сортировка тестов по дате создания (от новых к старым)
    tests = tests.order_by('-created_at')

    return render(request, 'for_testing/select_test.html', {
        'tests': tests,
        'users': users,
        'selected_user_id': selected_user_id,
        'search_query': search_query,
        'base_template': base_template,
        'profile_type': profile_type
    })

@login_required
def delete_test(request, test_id):
    try:
        test = Test.objects.get(id=test_id)
        test.delete()
        messages.success(request, 'Тест успешно удален.')
    except Test.DoesNotExist:
        messages.error(request, 'Тест не найден.')
    return redirect('for_testing:select_test')

@login_required
def answer_test(request, test_id):
    test = get_object_or_404(Test, id=test_id, status='published')
    questions = test.questions.all()

    # Проверяем количество попыток пользователя
    attempt_count = TestResult.objects.filter(test=test, student=request.user).count()
    if attempt_count >= test.attempts:
        messages.warning(request, 'Вы уже прошли этот тест максимальное количество раз.')
        return redirect('for_testing:test_results', test_id=test.id)
    
    # Проверяем, существует ли уже начатый тест в процессе выполнения
    in_progress_test = TestResult.objects.filter(
        test=test, 
        student=request.user, 
        status='in_progress'
    ).first()
    
    if not in_progress_test:
        # Если нет теста в процессе, создадим новый с временем начала
        current_attempt = attempt_count + 1
        in_progress_test = TestResult.objects.create(
            test=test,
            student=request.user,
            status='in_progress',
            max_points=sum(float(q.point) for q in questions),
            attempt_number=current_attempt,
            started_at=timezone.now()
        )

    # Получаем сохраненные ответы только из текущей сессии (без связанных TestResultsQuestion)
    saved_answers = {}
    student_answers = StudentAnswer.objects.filter(
        test=test,
        student=request.user
    ).filter(question_results__isnull=True)  # Только ответы, которые еще не были отправлены
    
    for answer in student_answers:
        saved_answers[str(answer.question.id)] = answer.answer

    # Сериализуем вопросы в JSON
    questions_data = []
    for question in questions:
        options = question.options
        correct_answer = question.correct_answer
        # Если options/correct_answer строка, парсим в объект
        if isinstance(options, str):
            try:
                options = json.loads(options)
            except Exception:
                options = {}
        if isinstance(correct_answer, str):
            try:
                correct_answer = json.loads(correct_answer)
            except Exception:
                correct_answer = {}
        questions_data.append({
            'id': question.id,
            'question_text': question.question_text,
            'type': question.type,
            'options': options,
            'correct_answer': correct_answer,
            'point': float(question.point),  # Преобразуем Decimal в float
            'is_mandatory': question.is_mandatory,
        })
    questions_json = json.dumps(questions_data, cls=DjangoJSONEncoder)
    saved_answers_json = json.dumps(saved_answers, cls=DjangoJSONEncoder)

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

    return render(request, 'for_testing/answer_test.html', {
        'test': test,
        'questions': questions,
        'questions_json': questions_json,
        'saved_answers_json': saved_answers_json,
        'base_template': base_template,
        'profile_type': profile_type,
        'test_start_time': in_progress_test.started_at.strftime('%d.%m.%Y %H:%M:%S') if in_progress_test and in_progress_test.started_at else None,
        'test_result_id': in_progress_test.id if in_progress_test else None
    })

@login_required
def submit_answers(request, test_id):
    if request.method == 'POST':
        test = get_object_or_404(Test, id=test_id)
        questions = test.questions.all()
        
        try:
            # Получаем данные из JSON-запроса
            data = json.loads(request.body)
            student_answers = data.get('answers', {})
            
            # Проверяем, есть ли уже результат для этого теста и пользователя
            max_points_sum = sum(float(q.point) for q in questions)
            
            # Определяем номер текущей попытки
            attempt_count = TestResult.objects.filter(
                test=test,
                student=request.user
            ).count()
            
            # Проверяем, есть ли уже начатый тест в процессе
            in_progress_test = TestResult.objects.filter(
                test=test,
                student=request.user,
                status='in_progress'
            ).first()
            
            if in_progress_test:
                # Используем существующий тест в процессе
                test_result = in_progress_test
                current_attempt = test_result.attempt_number
            else:
                # Создаем новый результат теста для текущей попытки
                current_attempt = attempt_count + 1
                if current_attempt > test.attempts:
                    return JsonResponse({'error': 'Превышено максимальное количество попыток'}, status=400)
                
                test_result = TestResult.objects.create(
                    test=test,
                    student=request.user,
                    status='in_progress',
                    max_points=max_points_sum,
                    attempt_number=current_attempt,
                    started_at=timezone.now()  # Устанавливаем время начала теста
                )
            
            if current_attempt > test.attempts:
                return JsonResponse({'error': 'Превышено максимальное количество попыток'}, status=400)
            
            # Удаляем все существующие результаты по вопросам для текущей попытки
            TestResultsQuestion.objects.filter(
                test=test,
                student=request.user,
                attempt_number=current_attempt
            ).delete()
            
            # Удаляем все существующие ответы студента для текущей попытки
            StudentAnswer.objects.filter(
                test=test,
                student=request.user,
                attempt_number=current_attempt
            ).delete()
            
            # Обрабатываем ответы
            total_points = 0.0
            
            for question in questions:
                question_id = str(question.id)
                student_answer = student_answers.get(question_id, None)
                
                # Создаем новый ответ студента для текущей попытки
                if student_answer is not None:
                    # Создаем новый ответ
                    answer_obj = StudentAnswer.objects.create(
                        test=test,
                        question=question,
                        student=request.user,
                        answer=student_answer,
                        attempt_number=current_attempt
                    )
                    
                    # Проверяем правильность ответа
                    is_correct = check_answer(question, student_answer)
                    correctness = 'correct' if is_correct else 'incorrect'
                    points_earned = float(question.point) if is_correct else 0.0
                    
                    # Создаем результат по вопросу для текущей попытки
                    TestResultsQuestion.objects.create(
                        test=test,
                        question=question,
                        student=request.user,
                        student_answer=answer_obj,
                        is_correct=correctness,
                        points_earned=points_earned,
                        checked_at=timezone.now(),
                        attempt_number=current_attempt
                    )
                    
                    total_points += points_earned
            
            # Обновляем общий результат теста
            max_points = float(test_result.max_points)
            percentage = (total_points / max_points) * 100.0 if max_points > 0 else 0.0
            status = 'passed' if percentage >= 60.0 else 'failed'  # Можно настроить порог прохождения
            
            test_result.total_points = total_points
            test_result.percentage = percentage
            test_result.status = status
            test_result.completed_at = timezone.now()
            test_result.save()
            
            return JsonResponse({
                'score': float(total_points),
                'max_score': float(max_points),
                'percentage': float(percentage),
                'status': status,
                'test_result_id': test_result.id
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Неверный формат ответов'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Ошибка при обработке ответов: {str(e)}'}, status=500)
            
    return JsonResponse({'error': 'Недопустимый запрос'}, status=400)

@login_required
def save_answer(request, test_id, question_id):
    """Сохраняет отдельный ответ на вопрос без завершения теста."""
    if request.method == 'POST':
        try:
            # Получаем тест и вопрос
            test = get_object_or_404(Test, id=test_id)
            question = get_object_or_404(TestQuestion, id=question_id, test=test)
            
            # Получаем данные ответа
            data = json.loads(request.body)
            answer = data.get('answer')
            
            if answer is not None:
                # Проверяем, есть ли уже начатый тест в процессе
                in_progress_test = TestResult.objects.filter(
                    test=test,
                    student=request.user,
                    status='in_progress'
                ).first()
                
                # Определяем текущий номер попытки
                attempt_count = TestResult.objects.filter(test=test, student=request.user).count()
                
                if in_progress_test:
                    # Используем номер попытки существующего теста
                    current_attempt = in_progress_test.attempt_number
                else:
                    # Создаем новый тест в процессе
                    current_attempt = attempt_count + 1
                    TestResult.objects.create(
                        test=test,
                        student=request.user,
                        status='in_progress',
                        max_points=sum(float(q.point) for q in test.questions.all()),
                        attempt_number=current_attempt,
                        started_at=timezone.now()
                    )
                
                # Удаляем все текущие ответы пользователя на этот вопрос для этой попытки (неотправленные)
                StudentAnswer.objects.filter(
                    test=test,
                    question=question,
                    student=request.user,
                    attempt_number=current_attempt
                ).filter(question_results__isnull=True).delete()
                
                # Создаем новый ответ
                StudentAnswer.objects.create(
                    test=test,
                    question=question,
                    student=request.user,
                    answer=answer,
                    attempt_number=current_attempt
                )
                
                return JsonResponse({'status': 'success', 'message': 'Ответ сохранен'})
            else:
                return JsonResponse({'error': 'Ответ не предоставлен'}, status=400)
                
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Неверный формат ответа'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Ошибка при сохранении ответа: {str(e)}'}, status=500)
            
    return JsonResponse({'error': 'Недопустимый запрос'}, status=400)

@login_required
def get_test_status(request, test_id):
    """Возвращает текущий статус прохождения теста пользователем."""
    test = get_object_or_404(Test, id=test_id)
    
    try:
        # Проверяем существующие результаты
        test_result = TestResult.objects.filter(
            test=test,
            student=request.user
        ).order_by('-attempt_number').first()
        
        # Получаем сохраненные ответы только из текущей сессии
        saved_answers = {}
        student_answers = StudentAnswer.objects.filter(
            test=test,
            student=request.user
        ).filter(question_results__isnull=True)  # Только ответы, которые еще не были отправлены
        
        for answer in student_answers:
            saved_answers[str(answer.question.id)] = answer.answer
        
        attempt_count = TestResult.objects.filter(
            test=test,
            student=request.user
        ).count()
        
        # Проверяем, исчерпаны ли попытки
        if attempt_count >= test.attempts:
            return JsonResponse({
                'status': 'attempts_exhausted',
                'attempt': attempt_count,
                'max_attempts': test.attempts,
                'saved_answers': saved_answers
            })
        
        if test_result and test_result.status != 'in_progress':
            next_attempt = attempt_count + 1
            return JsonResponse({
                'status': 'ready_for_next_attempt',
                'attempt': next_attempt,
                'max_attempts': test.attempts,
                'saved_answers': saved_answers
            })
        elif test_result and test_result.status == 'in_progress':
            return JsonResponse({
                'status': 'in_progress',
                'attempt': test_result.attempt_number,
                'max_attempts': test.attempts,
                'saved_answers': saved_answers
            })
        else:
            return JsonResponse({
                'status': 'not_started',
                'attempt': 1,
                'max_attempts': test.attempts,
                'saved_answers': saved_answers
            })
            
    except Exception as e:
        return JsonResponse({'error': f'Ошибка при получении статуса теста: {str(e)}'}, status=500)

@login_required
def test_results(request, test_id):
    """Отображает результаты теста."""
    test = get_object_or_404(Test, id=test_id)
    
    # Получаем все результаты теста для пользователя
    test_results = TestResult.objects.filter(
        test=test,
        student=request.user,
        status__in=['completed', 'passed', 'failed']  # Только завершенные тесты
    ).order_by('-attempt_number')
    
    if not test_results.exists():
        messages.warning(request, 'Результаты теста недоступны или тест не завершен.')
        return redirect('for_testing:select_test')
    
    # Определяем, какую попытку показывать
    attempt_number = request.GET.get('attempt')
    if attempt_number:
        try:
            attempt_number = int(attempt_number)
            result = test_results.filter(attempt_number=attempt_number).first()
            if not result:
                result = test_results.first()  # Если не найдена, берем последнюю
        except ValueError:
            result = test_results.first()  # Если неверный формат, берем последнюю
    else:
        result = test_results.first()  # По умолчанию последняя попытка
    
    # Получаем результаты по вопросам для выбранной попытки
    question_results = TestResultsQuestion.objects.filter(
        test=test,
        student=request.user,
        attempt_number=result.attempt_number
    ).select_related('question', 'student_answer')
    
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
    
    return render(request, 'for_testing/test_results.html', {
        'test': test,
        'result': result,
        'test_results': test_results,  # Все попытки для выбора
        'question_results': question_results,
        'base_template': base_template,
        'profile_type': profile_type
    })

def check_answer(question, student_answer):
    if student_answer is None:
        print(f"DEBUG: Question {question.id}, student_answer is None")
        return False

    correct_answer = question.correct_answer
    question_type = question.type

    print(f"DEBUG: Question ID: {question.id}, Type: {question_type}")
    print(f"DEBUG: Student answer (type: {type(student_answer)}): {student_answer}")
    print(f"DEBUG: Correct answer (type: {type(correct_answer)}): {correct_answer}")

    if question_type in ['single', 'img_select', 'media']:
        result = str(student_answer) == str(correct_answer)
        print(f"DEBUG: single comparison: {str(student_answer)} == {str(correct_answer)} -> {result}")
        return result
    elif question_type == 'multiple':
        student_sorted = sorted(student_answer)
        correct_sorted = sorted(correct_answer)
        result = student_sorted == correct_sorted
        print(f"DEBUG: multiple comparison: {student_sorted} == {correct_sorted} -> {result}")
        return result
    elif question_type == 'boolean':
        # Convert to same type if needed
        if isinstance(student_answer, str):
            if student_answer.lower() == 'true':
                student_answer = True
            elif student_answer.lower() == 'false':
                student_answer = False
        result = student_answer == correct_answer
        print(f"DEBUG: boolean comparison: {student_answer} == {correct_answer} -> {result}")
        return result
    elif question_type == 'short':
        student_clean = student_answer.strip().lower()
        correct_clean = correct_answer.strip().lower()
        result = student_clean == correct_clean
        print(f"DEBUG: short comparison: '{student_clean}' == '{correct_clean}' -> {result}")
        return result
    elif question_type == 'long':
        keywords = correct_answer if isinstance(correct_answer, list) else [correct_answer]
        student_lower = student_answer.lower()
        result = all(kw.lower() in student_lower for kw in keywords)
        print(f"DEBUG: long comparison: keywords in student_answer -> {result}")
        return result
    elif question_type == 'numeric':
        if isinstance(correct_answer, (int, float)):
            try:
                student_num = float(student_answer)
                correct_num = float(correct_answer)
                result = student_num == correct_num
                print(f"DEBUG: numeric comparison: {student_num} == {correct_num} -> {result}")
                return result
            except (ValueError, TypeError):
                print("DEBUG: numeric conversion error")
                return False
        return student_answer.strip() == correct_answer.strip()
    elif question_type == 'range':
        try:
            student_val = float(student_answer)
            min_val = float(correct_answer.get('min', 0))
            max_val = float(correct_answer.get('max', 0))
            result = student_val >= min_val and student_val <= max_val
            print(f"DEBUG: range comparison: {min_val} <= {student_val} <= {max_val} -> {result}")
            return result
        except (ValueError, TypeError, AttributeError):
            print("DEBUG: range conversion error")
            return False
    elif question_type in ['matching', 'blank', 'img_match']:
        try:
            # Проверьте, содержит ли student_answer все необходимые ключи
            if not isinstance(student_answer, dict) or not isinstance(correct_answer, dict):
                print("DEBUG: matching/blank - answer types not dict")
                return False
            
            # Проверьте, содержит ли student_answer все необходимые ключи
            missing_keys = [key for key in correct_answer if key not in student_answer]
            if missing_keys:
                print(f"DEBUG: matching/blank - missing keys: {missing_keys}")
                return False
            
            # Для типа blank, нужно различать dropdown и formula
            if question_type == 'blank':
                # Проверяем формат правильного ответа, чтобы определить тип blank
                is_dropdown = False
                
                # Если у вопроса есть options с gaps и values, значит это dropdown
                if hasattr(question, 'options') and question.options:
                    if isinstance(question.options, dict):
                        is_dropdown = 'gaps' in question.options and 'values' in question.options
                    elif isinstance(question.options, str):
                        try:
                            options = json.loads(question.options)
                            is_dropdown = isinstance(options, dict) and 'gaps' in options and 'values' in options
                        except:
                            pass
                
                # Различная проверка для dropdown и formula
                matches = {}
                for key in correct_answer:
                    student_val = student_answer.get(key, '')
                    correct_val = correct_answer[key]
                    
                    if is_dropdown:
                        # Для dropdown просто сравниваем значения (IDs)
                        matches[key] = (student_val == correct_val)
                    else:
                        # Для formula более гибкое сравнение (математические выражения)
                        # Убираем пробелы и приводим к нижнему регистру для сравнения
                        student_formula = student_val.strip().lower().replace(' ', '')
                        correct_formula = str(correct_val).strip().lower().replace(' ', '')
                        matches[key] = (student_formula == correct_formula)
                        
                        # Дополнительно можно добавить проверку математической эквивалентности
                        # через sympy или другую библиотеку
            else:
                # Проверка для других типов (matching, img_match)
                matches = {}
                for key in correct_answer:
                    student_val = student_answer.get(key)
                    correct_val = correct_answer[key]
                    matches[key] = (student_val == correct_val)
            
            result = all(matches.values())
            print(f"DEBUG: matching/blank comparison: {matches} -> {result}")
            return result
        except Exception as e:
            print(f"DEBUG: matching/blank error: {str(e)}")
            return False
    elif question_type == 'ordering':
        try:
            # Преобразуем в список, если это строка с разделителями
            if isinstance(student_answer, str):
                student_order = student_answer.split(',')
            else:
                student_order = student_answer
                
            # Преобразуем correct_answer также, если необходимо
            if isinstance(correct_answer, str):
                correct_order = correct_answer.split(',')
            else:
                correct_order = correct_answer
                
            result = student_order == correct_order
            print(f"DEBUG: ordering comparison: {student_order} == {correct_order} -> {result}")
            return result
        except Exception as e:
            print(f"DEBUG: ordering error: {str(e)}")
            return False
    elif question_type == 'dragdrop':
        try:
            # Теперь correct_answer = {zone_id: element_id}, student_answer = {element_id: zone_id}
            if not isinstance(student_answer, dict) or not isinstance(correct_answer, dict):
                print("DEBUG: dragdrop - answer types not dict")
                return False

            matches = {}
            # Для каждой зоны из correct_answer ищем, какой элемент пользователь поместил в эту зону
            for zone_id, correct_element in correct_answer.items():
                # Найти элемент, который пользователь поместил в эту зону
                found = False
                for student_element, student_zone in student_answer.items():
                    if student_zone == zone_id:
                        found = True
                        matches[zone_id] = (student_element == correct_element)
                        break
                if not found:
                    matches[zone_id] = False
            result = all(matches.values())
            print(f"DEBUG: dragdrop (zone->element) comparison: {matches} -> {result}")
            return result
        except Exception as e:
            print(f"DEBUG: dragdrop error: {str(e)}")
            return False
    
    print("DEBUG: No matching question type, defaulting to False")
    return False


@login_required
def render_layout(request):
    base_template, profile_type = get_base_template_and_profile_type(request)
    print(f"render_layout: base_template={base_template}, profile_type={profile_type}")  # Отладка
    return render(request, 'for_testing/layout.html', {
        'base_template': base_template,
        'profile_type': profile_type,
        'page_title': 'Тестовая страница Layout',  # Для проверки
    })

def get_base_template_and_profile_type(request):
    if not request.user.is_authenticated:
        print("User not authenticated")
        return 'base_template.html', 'guest'
    if hasattr(request.user, 'teacher_profile'):
        print("Teacher profile detected")
        return 'teacher_profile/base_teacher_profile.html', 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        print("Admin profile detected")
        return 'main_app/base_admin_profile.html', 'admin'
    elif hasattr(request.user, 'student_profile'):
        print("Student profile detected")
        return 'student_profile/base_student_profile.html', 'student'

@login_required
def test_statistics(request, test_id):
    """Displays comprehensive statistics for a specific test."""
    test = get_object_or_404(Test, id=test_id)
    
    # Форматирование времени
    def format_seconds(sec):
        if sec is None or sec < 1:
            return 'Нет данных'
        m, s = divmod(int(sec), 60)
        h, m = divmod(m, 60)
        if h > 0:
            return f'{h} ч {m} мин {s} сек'
        return f'{m} мин {s} сек'
    
    # Форматирование среднего времени для студента
    def format_avg_time(results):
        times = []
        for res in results:
            if res.completed_at and res.started_at:
                duration = (res.completed_at - res.started_at).total_seconds()
                if duration > 0:
                    times.append(duration)
        if not times:
            return 'Нет данных'
        return format_seconds(sum(times) / len(times))
    
    # Форматирование лучшего времени для студента
    def format_best_time(results):
        best_time = None
        for res in results:
            if res.completed_at and res.started_at:
                duration = (res.completed_at - res.started_at).total_seconds()
                if duration > 0 and (best_time is None or duration < best_time):
                    best_time = duration
        if best_time is None:
            return 'Нет данных'
        return format_seconds(best_time)

    # Добавляем общую функцию для безопасного расчета длительности
    def safe_duration(result):
        if result and result.completed_at and result.started_at:
            duration = (result.completed_at - result.started_at).total_seconds()
            if duration > 0:
                return duration
        return float('inf')  # Возвращаем "бесконечность" для сортировки

    # Получаем все результаты теста для пользователя
    test_results = TestResult.objects.filter(test=test, student=request.user)
    
    # Проверяем, есть ли результаты
    if not test_results.exists():
        messages.warning(request, 'Нет результатов для отображения.')
        return redirect('for_testing:select_test')

    total_attempts = test_results.count()
    total_time = 0
    time_count = 0

    for res in test_results:
        if res.completed_at and res.started_at:
            duration = (res.completed_at - res.started_at).total_seconds()
            if duration > 0:  # Игнорируем нулевые значения
                total_time += duration
                time_count += 1

    avg_time = total_time / time_count if time_count > 0 else 0
    avg_time_formatted = f"{int(avg_time // 60)} мин {int(avg_time % 60)} сек" if avg_time > 0 else "0 мин 0 сек"

    # Подсчет ошибок
    total_answers = TestResultsQuestion.objects.filter(test=test).count()
    total_wrong = TestResultsQuestion.objects.filter(test=test, is_correct='incorrect').count()
    total_partial = TestResultsQuestion.objects.filter(test=test, is_correct='partial').count()

    avg_wrong = (total_wrong / total_answers * 100) if total_answers > 0 else 0
    avg_partial = (total_partial / total_answers * 100) if total_answers > 0 else 0

    # Получение лучшего результата
    best_result = test_results.order_by('-percentage').first()
    best_student = best_result.student.username if best_result else "Нет данных"

    # Получение самого быстрого студента
    # Фильтруем только результаты с установленными временем начала и окончания
    valid_results = [res for res in test_results if res.completed_at and res.started_at]
    fastest_student = min(valid_results, key=safe_duration) if valid_results else None
    fastest_student_name = fastest_student.student.username if fastest_student else "Нет данных"
    fastest_time = safe_duration(fastest_student) if fastest_student and safe_duration(fastest_student) != float('inf') else 0

    
    # Debug print for access control
    print(f"[DEBUG] test_statistics: user={request.user} (id={request.user.id}), is_admin={hasattr(request.user, 'admin_profile')}, is_creator={request.user == test.creator}, test.creator={test.creator} (id={test.creator.id})")
    # Разрешить доступ, если пользователь — админ или он создатель теста
    if not (hasattr(request.user, 'admin_profile') or request.user == test.creator):
        print(f"[DEBUG] ACCESS DENIED for user={request.user} (id={request.user.id}) to test id={test.id}, creator={test.creator} (id={test.creator.id})")
        messages.error(request, 'У вас нет доступа к просмотру статистики этого теста.')
        return redirect('for_testing:select_test')
    
    # Get all results for this test
    all_results = TestResult.objects.filter(
        test=test,
        status__in=['completed', 'passed', 'failed']
    ).select_related('student')
    
    # Фильтруем только результаты студентов
    all_results = all_results.filter(student__student_profile__isnull=False)
    
    # Get unique students who took the test (только студенты)
    students = User.objects.filter(
        test_results__test=test,
        test_results__status__in=['completed', 'passed', 'failed'],
        student_profile__isnull=False
    ).distinct()
    
    # Calculate overall statistics
    total_attempts = all_results.count()
    average_score = all_results.aggregate(avg_score=models.Avg('percentage'))['avg_score'] or 0
    pass_count = all_results.filter(status='passed').count()
    pass_rate = (pass_count / total_attempts * 100) if total_attempts > 0 else 0
    
    # Calculate per-question statistics
    questions = TestQuestion.objects.filter(test=test)
    question_stats = []
    
    for question in questions:
        question_results = TestResultsQuestion.objects.filter(
            test=test,
            question=question
        )
        total_answers = question_results.count()
        correct_answers = question_results.filter(is_correct='correct').count()
        partial_answers = question_results.filter(is_correct='partial').count()
        correctness_rate = ((correct_answers + (partial_answers * 0.5)) / total_answers * 100) if total_answers > 0 else 0
        question_stats.append({
            'question': question,
            'total_answers': total_answers,
            'correct_answers': correct_answers,
            'partial_answers': partial_answers,
            'correctness_rate': correctness_rate
        })
    
    # Calculate per-student statistics
    student_stats = []
    results_list = []
    students_data = []
    first_attempt_scores = []
    last_attempt_scores = []
    first_attempt_passed = 0
    last_attempt_passed = 0
    # Расширенная статистика
    progress_gains = []
    improved_count = 0
    status_histogram = {}
    first_passed_count = 0
    attempts_counts = []
    min_attempts = None
    max_attempts = None
    time_durations = []
    min_time = None
    max_time = None
    total_time = 0
    time_count = 0
    # Для ошибок
    total_wrong = 0
    total_partial = 0
    total_answers = 0
    # Для групп
    group_stats = {}
    # Для вопросов
    question_difficulties = []
    # Для рекордов
    best_user = None
    best_score = -1
    best_attempt = None
    fastest_user = None
    fastest_time = None
    fastest_attempt = None
    for student in students:
        student_results = TestResult.objects.filter(
            test=test,
            student=student,
            status__in=['completed', 'passed', 'failed']
        ).order_by('attempt_number')
        if not student_results.exists():
            continue
        attempts_counts.append(student_results.count())
        if min_attempts is None or student_results.count() < min_attempts:
            min_attempts = student_results.count()
        if max_attempts is None or student_results.count() > max_attempts:
            max_attempts = student_results.count()
        # Динамика прогресса
        if student_results.count() > 1:
            gain = float(student_results.last().percentage) - float(student_results.first().percentage)
            progress_gains.append(gain)
            if gain > 0:
                improved_count += 1
        # Распределение статусов по попыткам
        for res in student_results:
            status_histogram[res.attempt_number] = status_histogram.get(res.attempt_number, 0) + (1 if res.status == 'passed' else 0)
        # Процент сдавших с первой попытки
        if student_results.first().status == 'passed':
            first_passed_count += 1
        # Время прохождения
        for res in student_results:
            if res.completed_at and res.started_at:
                duration = (res.completed_at - res.started_at).total_seconds()
                # Проверяем, что длительность разумная (не менее 1 секунды и не более 24 часов)
                if duration > 1 and duration < 24 * 3600:  # от 1 сек до 24 часов
                    time_durations.append(duration)
                    total_time += duration
                    time_count += 1
                    if min_time is None or duration < min_time:
                        min_time = duration
                        fastest_user = student
                        fastest_attempt = res
                    if max_time is None or duration > max_time:
                        max_time = duration
        # Лучший результат
        for res in student_results:
            if res.percentage > best_score:
                best_score = res.percentage
                best_user = student
                best_attempt = res
        # Ошибки по вопросам
        for res in student_results:
            q_results = TestResultsQuestion.objects.filter(test=test, student=student, attempt_number=res.attempt_number)
            for qr in q_results:
                total_answers += 1
                if qr.is_correct == 'incorrect':
                    total_wrong += 1
                if qr.is_correct == 'partial':
                    total_partial += 1
        # Группы
        if hasattr(student, 'student_profile') and student.student_profile.group:
            group_name = str(student.student_profile.group)
            if group_name not in group_stats:
                group_stats[group_name] = {'count': 0, 'sum': 0}
            group_stats[group_name]['count'] += 1
            group_stats[group_name]['sum'] += float(student_results.last().percentage)
        # --- ДОБАВЛЕНО: сбор статистики по первой и последней попытке ---
        first_attempt = student_results.first()
        last_attempt = student_results.last()
        if first_attempt:
            first_attempt_scores.append(float(first_attempt.percentage))
            if first_attempt.status == 'passed':
                first_attempt_passed += 1
        if last_attempt:
            last_attempt_scores.append(float(last_attempt.percentage))
            if last_attempt.status == 'passed':
                last_attempt_passed += 1
        # --- КОНЕЦ ДОБАВЛЕНИЯ ---
        student_stats.append({
            'student': student,
            'best_result': student_results.order_by('-percentage').first(),
            'latest_result': student_results.order_by('-attempt_number').first(),
            'attempt_count': student_results.count(),
            'avg_time': format_avg_time(student_results),
            'best_time': format_best_time(student_results),
            'latest_answers': TestResultsQuestion.objects.filter(
                test=test,
                student=student,
                attempt_number=student_results.order_by('-attempt_number').first().attempt_number
            ).select_related('question', 'student_answer')
        })
        if student_results.order_by('-percentage').first():
            results_list.append(int(student_results.order_by('-percentage').first().percentage))
        students_data.append({
            'username': student.username,
            'name': f'{student.first_name} {student.last_name}',
            'bestResult': int(student_results.order_by('-percentage').first().percentage) if student_results.order_by('-percentage').first() else None,
            'latestResult': int(student_results.order_by('-attempt_number').first().percentage) if student_results.order_by('-attempt_number').first() else None,
            'attempts': student_results.count(),
            'allAttempts': [
                {
                    'attemptNumber': res.attempt_number,
                    'percentage': float(res.percentage),
                    'status': res.status,
                    'startedAt': res.started_at.strftime('%d.%m.%Y %H:%M:%S') if res.started_at else 'Нет данных',
                    'completedAt': res.completed_at.strftime('%d.%m.%Y %H:%M:%S') if res.completed_at else 'Нет данных',
                    'duration': format_seconds(safe_duration(res)) if safe_duration(res) != float('inf') else 'Нет данных',
                    'durationSeconds': safe_duration(res) if safe_duration(res) != float('inf') else None,
                    'answers': [
                        {
                            'questionText': qr.question.question_text,
                            'questionType': qr.question.get_type_display(),
                            'studentAnswer': qr.student_answer.answer if qr.student_answer else 'Нет ответа',
                            'isCorrect': qr.is_correct,
                            'pointsEarned': str(qr.points_earned),
                            'maxPoints': str(qr.question.point),
                        }
                        for qr in TestResultsQuestion.objects.filter(
                            test=test,
                            student=student,
                            attempt_number=res.attempt_number
                        ).select_related('question', 'student_answer')
                    ],
                } for res in student_results
            ],
        })
    student_stats.sort(key=lambda x: x['best_result'].percentage if x['best_result'] else 0, reverse=True)
    results_json = json.dumps(results_list)
    students_json = json.dumps(students_data, ensure_ascii=False)
    # Статистика по первой и последней попытке
    first_attempt_avg = sum(first_attempt_scores) / len(first_attempt_scores) if first_attempt_scores else 0
    last_attempt_avg = sum(last_attempt_scores) / len(last_attempt_scores) if last_attempt_scores else 0
    first_attempt_passrate = (first_attempt_passed / len(first_attempt_scores) * 100) if first_attempt_scores else 0
    last_attempt_passrate = (last_attempt_passed / len(last_attempt_scores) * 100) if last_attempt_scores else 0
    # Вопросы: сложные/простые
    for q in questions:
        q_results = TestResultsQuestion.objects.filter(test=test, question=q)
        total = q_results.count()
        correct = q_results.filter(is_correct='correct').count()
        percent = (correct / total * 100) if total > 0 else 0
        question_difficulties.append({'question': q, 'percent': percent})
    question_difficulties_sorted = sorted(question_difficulties, key=lambda x: x['percent'])
    hardest_questions = question_difficulties_sorted[:3]
    easiest_questions = question_difficulties_sorted[-3:][::-1]
    # Средние значения
    avg_progress = sum(progress_gains) / len(progress_gains) if progress_gains else 0
    percent_improved = (improved_count / len(progress_gains) * 100) if progress_gains else 0
    avg_attempts = sum(attempts_counts) / len(attempts_counts) if attempts_counts else 0
    percent_first_passed = (first_passed_count / len(students)) * 100 if students else 0
    avg_time = (total_time / time_count) if time_count else None
    avg_wrong = (total_wrong / total_answers) if total_answers else 0
    avg_partial = (total_partial / total_answers) if total_answers else 0
    
    # Отладочная информация о времени
    print(f"DEBUG: min_time={min_time}, max_time={max_time}, avg_time={avg_time}")
    print(f"DEBUG: fastest_user={fastest_user.username if fastest_user else None}, time={format_seconds(min_time)}")
    
    group_stats_out = []
    for g, v in group_stats.items():
        group_stats_out.append({'group': g, 'avg': v['sum']/v['count'] if v['count'] else 0, 'count': v['count']})
    if hasattr(request.user, 'teacher_profile'):
        base_template = 'teacher_profile/base_teacher_profile.html'
        profile_type = 'teacher'
    elif hasattr(request.user, 'admin_profile'):
        base_template = 'main_app/base_admin_profile.html'
        profile_type = 'admin'
    else:
        base_template = 'base_template.html'
        profile_type = 'admin'  # Default to admin for statistics page
    # Проверяем наличие информации о времени
    has_time_data = time_count > 0 and min_time is not None
    
    return render(request, 'for_testing/test_statistics.html', {
        'test': test,
        'total_attempts': total_attempts,
        'average_score': average_score,
        'pass_rate': pass_rate,
        'question_stats': question_stats,
        'student_stats': student_stats,
        'results_json': results_json,
        'students_json': students_json,
        'first_attempt_avg': first_attempt_avg,
        'last_attempt_avg': last_attempt_avg,
        'first_attempt_passrate': first_attempt_passrate,
        'last_attempt_passrate': last_attempt_passrate,
        'avg_progress': avg_progress,
        'percent_improved': percent_improved,
        'status_histogram': status_histogram,
        'percent_first_passed': percent_first_passed,
        'avg_attempts': avg_attempts,
        'min_attempts': min_attempts,
        'max_attempts': max_attempts,
        'group_stats': group_stats_out,
        'avg_time': format_seconds(avg_time),
        'min_time': format_seconds(min_time),
        'max_time': format_seconds(max_time),
        'has_time_data': has_time_data,
        'fastest_user': fastest_user if has_time_data else None,
        'fastest_time': format_seconds(min_time) if min_time else 'Нет данных',
        'fastest_attempt': fastest_attempt,
        'best_user': best_user,
        'best_score': best_score,
        'best_attempt': best_attempt,
        'hardest_questions': hardest_questions,
        'easiest_questions': easiest_questions,
        'avg_wrong': avg_wrong,
        'avg_partial': avg_partial,
        'base_template': base_template,
        'profile_type': profile_type
    })

@login_required
def student_test_statistics(request, test_id):
    """Отображает статистику теста для студента."""
    test = get_object_or_404(Test, id=test_id)
    student = request.user
    student_results = TestResult.objects.filter(
        test=test,
        student=student,
        status__in=['completed', 'passed', 'failed']
    ).order_by('attempt_number')
    total_attempts = student_results.count()
    best_result = student_results.order_by('-percentage').first() if total_attempts else None
    latest_result = student_results.order_by('-attempt_number').first() if total_attempts else None
    attempts_data = []
    time_data = []
    improvement = 0
    if total_attempts:
        for result in student_results:
            question_results = TestResultsQuestion.objects.filter(
                test=test,
                student=student,
                attempt_number=result.attempt_number
            ).select_related('question')
            correct_count = question_results.filter(is_correct='correct').count()
            partial_count = question_results.filter(is_correct='partial').count()
            incorrect_count = question_results.filter(is_correct='incorrect').count()
            
            # Общее количество отвеченных вопросов
            answered_count = correct_count + partial_count + incorrect_count
            
            # Количество вопросов, на которые студент не ответил
            unanswered_count = test.total_questions - answered_count
            
            attempts_data.append({
                'attempt_number': result.attempt_number,
                'percentage': float(result.percentage),
                'status': result.status,
                'completed_at': result.completed_at,
                'correct_count': correct_count,
                'partial_count': partial_count,
                'incorrect_count': incorrect_count,
                'unanswered_count': unanswered_count,
                'total_questions': test.total_questions,  # Используем общее количество вопросов в тесте
                'answered_questions': answered_count      # Количество вопросов, на которые дан ответ
            })
            if result.completed_at and result.started_at:
                duration = (result.completed_at - result.started_at).total_seconds()
                time_data.append({
                    'attempt_number': result.attempt_number,
                    'duration': duration,
                    'duration_minutes': duration / 60
                })
        if total_attempts > 1:
            improvement = float(latest_result.percentage) - float(student_results.first().percentage)
    
    # Статистика по вопросам для студента
    question_stats = []
    for question in test.questions.all():
        question_results = TestResultsQuestion.objects.filter(
            test=test,
            student=student,
            question=question
        )
        total_answers = question_results.count()
        correct_answers = question_results.filter(is_correct='correct').count()
        
        # Если студент ни разу не отвечал на этот вопрос, ставим correctness_rate = 0
        correctness_rate = (correct_answers / total_answers * 100) if total_answers > 0 else 0
        
        question_stats.append({
            'question': question,
            'total_attempts': total_answers,
            'correct_answers': correct_answers,
            'correctness_rate': correctness_rate
        })
    
    question_stats.sort(key=lambda x: x['correctness_rate'])
    
    # Обновляем JSON с учетом общего количества вопросов
    attempts_json = json.dumps([{
        'attempt': a['attempt_number'],
        'percentage': a['percentage'],
        'correct': a['correct_count'],
        'partial': a['partial_count'],
        'incorrect': a['incorrect_count'],
        'unanswered': a['unanswered_count'],
        'total_questions': a['total_questions']
    } for a in attempts_data]) if attempts_data else '[]'
    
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
    return render(request, 'for_testing/student_test_statistics.html', {
        'test': test,
        'student': student,
        'total_attempts': total_attempts,
        'best_result': best_result,
        'latest_result': latest_result,
        'attempts_data': attempts_data,
        'attempts_json': attempts_json,
        'question_stats': question_stats,
        'improvement': improvement,
        'time_data': time_data,
        'base_template': base_template,
        'profile_type': profile_type
    })

@login_required
def profile(request):
    """Личный кабинет пользователя."""
    
    # Получение базового шаблона в зависимости от типа пользователя
    base_template, profile_type = get_base_template_and_profile_type(request)
    
    # Получаем объект профиля в зависимости от типа пользователя
    user_profile = None
    if profile_type == 'teacher':
        user_profile = request.user.teacher_profile
    elif profile_type == 'student':
        user_profile = request.user.student_profile
    elif profile_type == 'admin':
        user_profile = request.user.admin_profile
    
    # Получаем данные о завершенных тестах (для студентов)
    test_results = []
    if profile_type == 'student':
        test_results = TestResult.objects.filter(
            student=request.user,
            status__in=['passed', 'failed']
        ).select_related('test').order_by('-completed_at')[:10]  # Последние 10 тестов
    
    # Получаем данные о созданных тестах (для преподавателей)
    created_tests = []
    if profile_type == 'teacher':
        created_tests = Test.objects.filter(
            creator=request.user
        ).order_by('-created_at')[:10]  # Последние 10 созданных тестов
    elif profile_type == 'admin':
        created_tests = Test.objects.filter(
            creator=request.user
        ).order_by('-created_at')[:10]  # Последние 10 созданных тестов
    
    # Получаем статистику пользователя
    stats = {}
    
    if profile_type == 'student':
        # Статистика для студента
        stats['total_tests'] = TestResult.objects.filter(student=request.user).count()
        stats['passed_tests'] = TestResult.objects.filter(
            student=request.user, status='passed'
        ).count()
        avg_score = TestResult.objects.filter(
            student=request.user
        ).aggregate(avg=models.Avg('percentage'))['avg'] or 0
        stats['avg_score'] = round(avg_score, 1)
        
        # Среднее время прохождения тестов
        test_times = []
        for result in TestResult.objects.filter(student=request.user):
            if result.completed_at and result.started_at:
                duration = (result.completed_at - result.started_at).total_seconds()
                if duration > 1 and duration < 24 * 3600:  # от 1 сек до 24 часов
                    test_times.append(duration)
        
        if test_times:
            avg_time = sum(test_times) / len(test_times)
            stats['avg_time'] = format_seconds(avg_time)
        else:
            stats['avg_time'] = "Нет данных"
    
    elif profile_type == 'teacher':
        # Статистика для преподавателя
        teacher_tests = Test.objects.filter(creator=request.user)
        stats['total_tests'] = teacher_tests.count()
        stats['published_tests'] = teacher_tests.filter(status='published').count()
        
        # Получаем только студентов для статистики результатов
        student_users = User.objects.filter(student_profile__isnull=False)
        
        # Подсчитываем только результаты студентов
        stats['total_results'] = TestResult.objects.filter(
            test__creator=request.user,
            student__in=student_users
        ).count()
        
        # Подсчитываем только количество студентов
        stats['students_count'] = User.objects.filter(
            test_results__test__creator=request.user,
            student_profile__isnull=False
        ).distinct().count()
    
    elif profile_type == 'admin':
        # Статистика для администратора
        stats['total_users'] = User.objects.count()
        stats['total_students'] = User.objects.filter(student_profile__isnull=False).count()
        stats['total_teachers'] = User.objects.filter(teacher_profile__isnull=False).count()
        stats['total_tests'] = Test.objects.count()
        
        # Получаем только студентов для статистики результатов
        student_users = User.objects.filter(student_profile__isnull=False)
        stats['total_completed_tests'] = TestResult.objects.filter(
            status__in=['passed', 'failed'],
            student__in=student_users  # Только результаты студентов
        ).count()
        
        # Статистика по собственным тестам администратора
        admin_tests = Test.objects.filter(creator=request.user)
        stats['admin_tests'] = admin_tests.count()
        stats['admin_published_tests'] = admin_tests.filter(status='published').count()
        
        # Подсчет попыток прохождения только студентами
        stats['admin_test_results'] = TestResult.objects.filter(
            test__creator=request.user,
            student__in=student_users  # Только результаты студентов
        ).count()
    
    # Обработка формы обновления профиля
    if request.method == 'POST':
        # Обновление данных пользователя
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        
        if first_name:
            request.user.first_name = first_name
        if last_name:
            request.user.last_name = last_name
        if email:
            request.user.email = email
        
        request.user.save()
        
        # Обновление пароля, если указан новый
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password and confirm_password and new_password == confirm_password:
            request.user.set_password(new_password)
            request.user.save()
            # После смены пароля необходимо перелогиниться
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, request.user)
            messages.success(request, 'Пароль успешно изменен.')
        elif new_password or confirm_password:
            messages.error(request, 'Пароли не совпадают или не указаны.')
        
        # Обновление дополнительных полей профиля, если они существуют
        if user_profile:
            if profile_type == 'student' and 'group' in request.POST:
                try:
                    group_id = request.POST.get('group')
                    group = GroupInfo.objects.get(id=group_id)
                    user_profile.group = group
                    user_profile.save()
                except (ValueError, GroupInfo.DoesNotExist):
                    messages.error(request, 'Указана неверная группа.')
            
            # Для преподавателя могут быть другие поля
            # ...
            
        messages.success(request, 'Профиль успешно обновлен.')
        return redirect('for_testing:profile')
    
    # Получаем список групп для студента
    groups = []
    if profile_type == 'student':
        groups = GroupInfo.objects.all()
    
    return render(request, 'for_testing/profile.html', {
        'base_template': base_template,
        'profile_type': profile_type,
        'user': request.user,
        'user_profile': user_profile,
        'test_results': test_results,
        'created_tests': created_tests,
        'stats': stats,
        'groups': groups
    })

# Вспомогательная функция для форматирования времени
def format_seconds(sec):
    if sec is None or sec < 1:
        return 'Нет данных'
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f'{h} ч {m} мин {s} сек'
    return f'{m} мин {s} сек'

@login_required
def edit_test(request, test_id):
    test = get_object_or_404(Test, pk=test_id, creator=request.user)
    questions = list(TestQuestion.objects.filter(test=test).values())
    return render(request, 'for_testing/test_question_edit.html', {
        'test': test,
        'questions': questions,
        'base_template': 'teacher_profile/base_teacher_profile.html',
        'profile_type': 'teacher'
    })

@login_required
def open_questions_tests(request):
    tests = Test.objects.filter(creator=request.user)
    return render(request, 'for_testing/open_questions_tests.html', {'tests': tests})

@login_required
def open_questions_students(request, test_id):
    test = get_object_or_404(Test, pk=test_id, creator=request.user)
    student_ids = TestResult.objects.filter(test=test).values_list('student_id', flat=True).distinct()
    students = get_user_model().objects.filter(id__in=student_ids)
    return render(request, 'for_testing/open_questions_students.html', {'test': test, 'students': students})

@login_required
def open_questions_attempts(request, test_id, student_id):
    test = get_object_or_404(Test, pk=test_id, creator=request.user)
    student = get_user_model().objects.get(pk=student_id)
    attempts = TestResult.objects.filter(test=test, student=student).values_list('attempt_number', flat=True).distinct()
    return render(request, 'for_testing/open_questions_attempts.html', {'test': test, 'student': student, 'attempts': attempts})

@login_required
def open_questions_review(request, test_id, student_id, attempt):
    test = get_object_or_404(Test, pk=test_id, creator=request.user)
    student = get_user_model().objects.get(pk=student_id)
    
    # Получаем все вопросы теста
    all_questions = TestQuestion.objects.filter(test=test)
    
    # Получаем существующие результаты
    existing_results = TestResultsQuestion.objects.filter(
        test=test, 
        student=student, 
        attempt_number=attempt
    ).select_related('question', 'student_answer')
    
    # Создаем словарь для быстрого поиска результатов по ID вопроса
    results_by_question_id = {result.question.id: result for result in existing_results}
    
    # Формируем полный список результатов, включая отсутствующие ответы
    results = []
    for question in all_questions:
        # Если есть результат для этого вопроса, используем его
        if question.id in results_by_question_id:
            results.append(results_by_question_id[question.id])
        else:
            # Иначе создаем пустой результат (без сохранения в БД)
            empty_result = TestResultsQuestion(
                test=test,
                question=question,
                student=student,
                student_answer=None,
                attempt_number=attempt,
                is_correct='incorrect',
                points_earned=0
            )
            results.append(empty_result)
    
    if request.method == 'POST':
        for result in existing_results:
            new_points = request.POST.get(f'points_{result.question.id}')
            # Изменяем проверку: если поле не пустое, то обрабатываем
            if new_points is not None and new_points.strip() != '':
                try:
                    # Преобразуем в float только если есть значение
                    points_value = float(new_points)
                    result.points_earned = points_value
                    # --- Обновляем статус is_correct в зависимости от баллов ---
                    max_point = float(result.question.point)
                    if result.points_earned >= max_point:
                        result.is_correct = 'correct'
                    elif result.points_earned <= 0:
                        result.is_correct = 'incorrect'
                    else:
                        result.is_correct = 'partial'
                    result.save()
                except ValueError:
                    # Игнорируем некорректные значения
                    pass
        
        # Обработка пустых результатов - создаем записи, если были заданы оценки
        for question in all_questions:
            if question.id not in results_by_question_id:
                new_points = request.POST.get(f'points_{question.id}')
                # Изменяем проверку: если поле не пустое, и значение > 0, создаем запись
                if new_points is not None and new_points.strip() != '':
                    try:
                        points_value = float(new_points)
                        if points_value > 0:
                            # Создаем новую запись результата
                            new_result = TestResultsQuestion(
                                test=test,
                                question=question,
                                student=student,
                                student_answer=None,
                                attempt_number=attempt,
                                points_earned=points_value
                            )
                            
                            # Устанавливаем статус
                            max_point = float(question.point)
                            if new_result.points_earned >= max_point:
                                new_result.is_correct = 'correct'
                            elif new_result.points_earned <= 0:
                                new_result.is_correct = 'incorrect'
                            else:
                                new_result.is_correct = 'partial'
                            
                            new_result.save()
                    except ValueError:
                        # Игнорируем некорректные значения
                        pass
        
        # --- ДОБАВЛЕНО: пересчёт итоговых баллов и статуса ---
        test_result = TestResult.objects.filter(test=test, student=student, attempt_number=attempt).first()
        if test_result:
            # Получаем обновленные результаты
            updated_results = TestResultsQuestion.objects.filter(
                test=test, student=student, attempt_number=attempt
            )
            total_points = sum(q.points_earned for q in updated_results)
            max_points = float(test_result.max_points or 1)
            percentage = (float(total_points) / max_points) * 100
            status = 'passed' if percentage >= 60 else 'failed'
            test_result.total_points = total_points
            test_result.percentage = percentage
            test_result.status = status
            test_result.save()
        # --- КОНЕЦ ДОБАВЛЕНИЯ ---
        messages.success(request, 'Баллы обновлены!')
        return redirect(request.path)
    
    return render(request, 'for_testing/open_questions_review.html', {
        'test': test, 'student': student, 'attempt': attempt, 'results': results
    })

@login_required
def action_log(request):
    if not hasattr(request.user, 'admin_profile'):
        return redirect('for_testing:profile')

    test_events = [
        {
            'type': 'Тест',
            'name': t.title,
            'user': t.creator,
            'created_at': t.created_at,
            'updated_at': t.updated_at,
            'action': 'Создан' if t.created_at == t.updated_at else 'Изменён'
        }
        for t in Test.objects.all()
    ]
    group_events = [
        {
            'type': 'Группа',
            'name': g.name,
            'user': getattr(g, 'created_by', None),
            'created_at': g.created_at,
            'updated_at': g.updated_at,
            'action': 'Создана' if g.created_at == g.updated_at else 'Изменена'
        }
        for g in GroupInfo.objects.all()
    ]
    user_events = [
        {
            'type': 'Пользователь',
            'name': u.get_full_name() or u.username,
            'user': u,
            'created_at': u.date_joined,
            'updated_at': u.last_login,
            'action': 'Зарегистрирован'
        }
        for u in User.objects.all()
    ]
    result_events = [
        {
            'type': 'Результат теста',
            'name': r.test.title,
            'user': r.student,
            'created_at': r.started_at,
            'updated_at': r.completed_at,
            'action': 'Начат' if r.started_at == r.completed_at else 'Завершён'
        }
        for r in TestResult.objects.all()
    ]
    all_events = list(chain(test_events, group_events, user_events, result_events))
    all_events.sort(key=lambda x: x['updated_at'] or x['created_at'], reverse=True)
    all_events = all_events[:200]
    return render(request, 'main_app/action_log.html', {'events': all_events})

def is_admin(user):
    return hasattr(user, 'admin_profile')

@login_required
@user_passes_test(is_admin)
def db_manage(request, table_name=None):
    with connection.cursor() as cursor:
        cursor.execute("SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname = 'public' ORDER BY tablename;")
        tables = [row[0] for row in cursor.fetchall()]

        columns = []
        table_data = None
        error = None
        sql_query = ''
        selected_table = table_name

        if request.method == 'POST':
            sql_query = request.POST.get('sql_query', '').strip()
            if sql_query.lower().startswith('select'):
                try:
                    cursor.execute(sql_query)
                    columns = [col[0] for col in cursor.description]
                    table_data = cursor.fetchall()
                except Exception as e:
                    error = str(e)
            else:
                error = "Разрешены только SELECT-запросы."
        elif table_name and table_name in tables:
            sql_query = f'SELECT * FROM "{table_name}" LIMIT 50'
            try:
                cursor.execute(sql_query)
                columns = [col[0] for col in cursor.description]
                table_data = cursor.fetchall()
            except Exception as e:
                error = str(e)

    return render(request, 'main_app/db_manage.html', {
        'tables': tables,
        'selected_table': selected_table,
        'columns': columns,
        'table_data': table_data,
        'error': error,
        'sql_query': sql_query,
    })
@login_required
def export_test_statistics_pdf(request, test_id):
    # Получаем те же данные, что и для test_statistics
    response = test_statistics(request, test_id)
    # Получаем context из ответа render (Django 3.2+)
    context = response.context_data if hasattr(response, 'context_data') else response.context_data if hasattr(response, 'context_data') else response.context
    html = render_to_string('for_testing/test_statistics_pdf.html', context)
    pdf_file = weasyprint.HTML(string=html).write_pdf()
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="test_statistics_{test_id}.pdf"'
    return response

@login_required
def export_test_statistics_csv(request, test_id):
    response = test_statistics(request, test_id)
    context = response.context_data if hasattr(response, 'context_data') else response.context

    resp = HttpResponse(content_type='text/csv')
    resp['Content-Disposition'] = f'attachment; filename="test_statistics_{test_id}.csv"'
    writer = csv.writer(resp)

    # Общая статистика
    writer.writerow(['Общие показатели'])
    writer.writerow(['Всего попыток', context['total_attempts']])
    writer.writerow(['Средний балл', f"{context['average_score']:.1f}%"])
    writer.writerow(['Процент успешных', f"{context['pass_rate']:.1f}%"])
    writer.writerow([])

    # Студенты
    writer.writerow(['Студенты'])
    writer.writerow(['ФИО', 'Логин', 'Лучший результат', 'Последний результат', 'Попытки'])
    for stat in context['student_stats']:
        writer.writerow([
            f"{stat['student'].first_name} {stat['student'].last_name}",
            stat['student'].username,
            f"{stat['best_result'].percentage:.1f}%" if stat['best_result'] else '-',
            f"{stat['latest_result'].percentage:.1f}%" if stat['latest_result'] else '-',
            f"{stat['attempt_count']} / {context['test'].attempts}"
        ])
    writer.writerow([])

    # Вопросы
    writer.writerow(['Вопросы'])
    writer.writerow(['№', 'Вопрос', 'Тип', 'Ответов', 'Корректность'])
    for i, stat in enumerate(context['question_stats'], 1):
        writer.writerow([
            i,
            stat['question'].question_text,
            stat['question'].get_type_display(),
            stat['total_answers'],
            f"{stat['correctness_rate']:.1f}%"
        ])

    return resp
