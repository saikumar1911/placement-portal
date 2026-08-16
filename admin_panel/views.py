from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db import models
from django.http import JsonResponse
import json
from django.utils.safestring import mark_safe

from questions.models import Topic, Question
from tests.models import Test, TestQuestion, Attempt
from django.contrib.auth import get_user_model
from accounts.models import StudentProfile

User = get_user_model()


# ============== DASHBOARD ==============
@staff_member_required
def admin_dashboard(request):
    """Custom Admin Dashboard"""
    # Build tests_stats JSON for charts (only tests with completed attempts)
    tests_stats = []
    for test in Test.objects.all():
        attempts = Attempt.objects.filter(test=test, status='COMPLETED')
        total = attempts.count()
        if total > 0:
            avg_score = attempts.aggregate(models.Avg('score_obtained'))['score_obtained__avg'] or 0
            pass_count = attempts.filter(is_passed=True).count()
            tests_stats.append({
                'test_name': test.name,
                'avg_score': round(avg_score, 2),
                'pass_rate': round((pass_count / total) * 100, 2),
                'total_attempts': total,
            })

    context = {
        'total_topics': Topic.objects.count(),
        'total_questions': Question.objects.count(),
        'total_tests': Test.objects.count(),
        'total_students': User.objects.filter(is_student=True).count(),
        'total_attempts': Attempt.objects.count(),
        'recent_tests': Test.objects.order_by('-created_at')[:5],
        'recent_attempts': Attempt.objects.select_related('student', 'test').order_by('-submitted_at')[:5],
        'tests_stats': mark_safe(json.dumps(tests_stats)),
        'has_real_test_stats': len(tests_stats) > 0,
    }
    return render(request, 'admin_panel/admin_dashboard.html', context)


# ============== TOPIC MANAGEMENT ==============
@staff_member_required
def topic_list(request):
    """List topics with search and filter"""
    topics = Topic.objects.all()
    
    # Search by name or description
    search_query = request.GET.get('search', '')
    if search_query:
        topics = topics.filter(
            models.Q(name__icontains=search_query) |
            models.Q(description__icontains=search_query)
        )
    
    # Filter by parent topic
    parent_filter = request.GET.get('parent', '')
    if parent_filter:
        topics = topics.filter(parent_topic__id=parent_filter)
    
    context = {
        'topics': topics,
        'search_query': search_query,
        'parent_filter': parent_filter,
    }
    return render(request, 'admin_panel/topics/topic_list.html', context)


@staff_member_required
def topic_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        parent_topic_id = request.POST.get('parent_topic')
        
        if Topic.objects.filter(name=name).exists():
            messages.error(request, "Topic already exists!")
            return render(request, 'admin_panel/topics/topic_add.html', {'topics': Topic.objects.all()})
        
        parent_topic = None
        if parent_topic_id:
            parent_topic = get_object_or_404(Topic, id=parent_topic_id)
        
        Topic.objects.create(
            name=name,
            description=description,
            parent_topic=parent_topic
        )
        messages.success(request, f"Topic '{name}' created successfully!")
        return redirect('admin_panel:topic_list')
    
    return render(request, 'admin_panel/topics/topic_add.html', {'topics': Topic.objects.all()})


@staff_member_required
def topic_edit(request, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        parent_topic_id = request.POST.get('parent_topic')
        
        if Topic.objects.filter(name=name).exclude(id=topic_id).exists():
            messages.error(request, "Topic with this name already exists!")
            return render(request, 'admin_panel/topics/topic_edit.html', {'topic': topic, 'topics': Topic.objects.all()})
        
        parent_topic = None
        if parent_topic_id:
            parent_topic = get_object_or_404(Topic, id=parent_topic_id)
        
        topic.name = name
        topic.description = description
        topic.parent_topic = parent_topic
        topic.save()
        
        messages.success(request, f"Topic '{name}' updated successfully!")
        return redirect('admin_panel:topic_list')
    
    return render(request, 'admin_panel/topics/topic_edit.html', {'topic': topic, 'topics': Topic.objects.all()})


@staff_member_required
def topic_delete(request, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    name = topic.name
    topic.delete()
    messages.success(request, f"Topic '{name}' deleted successfully!")
    return redirect('admin_panel:topic_list')


# ============== QUESTION MANAGEMENT ==============
@staff_member_required
def question_list(request):
    """List questions with search and filter"""
    questions = Question.objects.select_related('topic').all()
    
    # Search by keyword
    search_query = request.GET.get('search', '')
    if search_query:
        questions = questions.filter(
            models.Q(question_text__icontains=search_query) |
            models.Q(topic__name__icontains=search_query)
        )
    
    # Filter by topic
    topic_filter = request.GET.get('topic', '')
    if topic_filter:
        questions = questions.filter(topic__id=topic_filter)
    
    # Filter by difficulty
    difficulty_filter = request.GET.get('difficulty', '')
    if difficulty_filter:
        questions = questions.filter(difficulty=difficulty_filter)
    
    topics = Topic.objects.all()
    
    context = {
        'questions': questions,
        'topics': topics,
        'search_query': search_query,
        'topic_filter': topic_filter,
        'difficulty_filter': difficulty_filter,
    }
    return render(request, 'admin_panel/questions/question_list.html', context)


@staff_member_required
def question_add(request):
    if request.method == 'POST':
        question_text = request.POST.get('question_text')
        question_type = request.POST.get('question_type')
        topic_id = request.POST.get('topic')
        difficulty = request.POST.get('difficulty')
        
        option_a = request.POST.get('option_a', '')
        option_b = request.POST.get('option_b', '')
        option_c = request.POST.get('option_c', '')
        option_d = request.POST.get('option_d', '')
        correct_answer = request.POST.get('correct_answer', '')
        
        topic = get_object_or_404(Topic, id=topic_id)
        
        question = Question.objects.create(
            question_text=question_text,
            question_type=question_type,
            topic=topic,
            difficulty=difficulty,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            correct_answer=correct_answer,
            created_by=request.user
        )
        
        messages.success(request, "Question created successfully!")
        return redirect('admin_panel:question_list')
    
    topics = Topic.objects.all()
    return render(request, 'admin_panel/questions/question_add.html', {'topics': topics})


@staff_member_required
def question_edit(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    
    if request.method == 'POST':
        question.question_text = request.POST.get('question_text')
        question.question_type = request.POST.get('question_type')
        question.topic_id = request.POST.get('topic')
        question.difficulty = request.POST.get('difficulty')
        question.option_a = request.POST.get('option_a', '')
        question.option_b = request.POST.get('option_b', '')
        question.option_c = request.POST.get('option_c', '')
        question.option_d = request.POST.get('option_d', '')
        question.correct_answer = request.POST.get('correct_answer', '')
        question.save()
        
        messages.success(request, "Question updated successfully!")
        return redirect('admin_panel:question_list')
    
    topics = Topic.objects.all()
    return render(request, 'admin_panel/questions/question_edit.html', {'question': question, 'topics': topics})


@staff_member_required
def question_delete(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    question.delete()
    messages.success(request, "Question deleted successfully!")
    return redirect('admin_panel:question_list')


# ============== ADD QUESTION TO TEST (FROM QUESTIONS PAGE) ==============
@staff_member_required
def add_question_to_test_from_question(request, question_id):
    """Add a question to a test directly from the question list"""
    question = get_object_or_404(Question, id=question_id)
    
    if request.method == 'POST':
        test_id = request.POST.get('test_id')
        marks = request.POST.get('marks', 1)
        
        if not test_id:
            messages.error(request, "Please select a test.")
            return redirect('admin_panel:question_list')
        
        test = get_object_or_404(Test, id=test_id)
        
        if TestQuestion.objects.filter(test=test, question=question).exists():
            messages.warning(request, f"Question already exists in '{test.name}'!")
            return redirect('admin_panel:question_list')
        
        max_order = TestQuestion.objects.filter(test=test).aggregate(models.Max('order'))['order__max'] or 0
        
        TestQuestion.objects.create(
            test=test,
            question=question,
            order=max_order + 1,
            marks=int(marks)
        )
        
        messages.success(request, f"✅ Question added to '{test.name}' successfully!")
        return redirect('admin_panel:question_list')
    
    available_tests = Test.objects.filter(is_active=True)
    existing_test_ids = TestQuestion.objects.filter(question=question).values_list('test_id', flat=True)
    
    if not available_tests.exists():
        messages.warning(request, "⚠️ No tests available. Please create a test first.")
        return redirect('admin_panel:test_add')
    
    context = {
        'question': question,
        'available_tests': available_tests,
        'existing_test_ids': list(existing_test_ids),
    }
    return render(request, 'admin_panel/questions/add_question_to_test.html', context)


# ============== TEST MANAGEMENT ==============
@staff_member_required
def test_list(request):
    """List tests with search and filter"""
    tests = Test.objects.all()
    
    # Search by name
    search_query = request.GET.get('search', '')
    if search_query:
        tests = tests.filter(name__icontains=search_query)
    
    # Filter by type
    type_filter = request.GET.get('test_type', '')
    if type_filter:
        tests = tests.filter(test_type=type_filter)
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        if status_filter == 'published':
            tests = tests.filter(is_published=True)
        elif status_filter == 'draft':
            tests = tests.filter(is_published=False)
    
    # Check if coming from "Add to Test" button
    add_question_id = request.GET.get('add_question')
    add_question = None
    
    if add_question_id:
        try:
            add_question = get_object_or_404(Question, id=add_question_id)
        except:
            add_question = None
    
    context = {
        'tests': tests,
        'add_question_id': add_question_id,
        'add_question': add_question,
        'search_query': search_query,
        'type_filter': type_filter,
        'status_filter': status_filter,
    }
    return render(request, 'admin_panel/tests/test_list.html', context)


@staff_member_required
def test_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        test_type = request.POST.get('test_type')
        time_limit_minutes = request.POST.get('time_limit_minutes')
        passing_score = request.POST.get('passing_score')
        is_published = request.POST.get('is_published') == 'on'
        
        test = Test.objects.create(
            name=name,
            description=description,
            test_type=test_type,
            time_limit_minutes=time_limit_minutes,
            passing_score=passing_score,
            is_published=is_published,
            is_active=True,
            created_by=request.user
        )
        
        question_ids = []
        for key, value in request.POST.items():
            if key.startswith('question_'):
                question_ids.append(int(value))
        
        if question_ids:
            for i, q_id in enumerate(question_ids, 1):
                question = get_object_or_404(Question, id=q_id)
                TestQuestion.objects.create(
                    test=test,
                    question=question,
                    order=i,
                    marks=1
                )
            messages.success(request, f"Test '{name}' created with {len(question_ids)} questions!")
        else:
            messages.warning(request, f"Test '{name}' created but no questions added.")
        
        return redirect('admin_panel:test_list')
    
    questions = Question.objects.select_related('topic').all()
    return render(request, 'admin_panel/tests/test_add.html', {'questions': questions})


@staff_member_required
def test_edit(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    
    if request.method == 'POST':
        test.name = request.POST.get('name')
        test.description = request.POST.get('description')
        test.test_type = request.POST.get('test_type')
        test.time_limit_minutes = request.POST.get('time_limit_minutes')
        test.passing_score = request.POST.get('passing_score')
        test.is_published = request.POST.get('is_published') == 'on'
        test.save()
        
        messages.success(request, f"Test '{test.name}' updated successfully!")
        return redirect('admin_panel:test_list')
    
    return render(request, 'admin_panel/tests/test_edit.html', {'test': test})


@staff_member_required
def test_delete(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    name = test.name
    test.delete()
    messages.success(request, f"Test '{name}' deleted successfully!")
    return redirect('admin_panel:test_list')


@staff_member_required
def test_questions(request, test_id):
    """View and manage questions in a test"""
    try:
        test = get_object_or_404(Test, id=test_id)
    except:
        messages.error(request, "Test not found!")
        return redirect('admin_panel:test_list')
    
    test_questions = TestQuestion.objects.filter(test=test).select_related('question', 'question__topic')
    
    available_questions = Question.objects.exclude(
        id__in=test_questions.values_list('question_id', flat=True)
    ).select_related('topic')
    
    context = {
        'test': test,
        'test_questions': test_questions,
        'available_questions': available_questions,
        'total_questions': test_questions.count(),
    }
    return render(request, 'admin_panel/tests/test_questions.html', context)


@staff_member_required
def add_question_to_test(request, test_id):
    if request.method == 'POST':
        test = get_object_or_404(Test, id=test_id)
        question_id = request.POST.get('question_id')
        marks = request.POST.get('marks', 1)
        
        question = get_object_or_404(Question, id=question_id)
        
        if TestQuestion.objects.filter(test=test, question=question).exists():
            messages.warning(request, "Question already in this test!")
            return redirect('admin_panel:test_questions', test_id=test_id)
        
        max_order = TestQuestion.objects.filter(test=test).aggregate(models.Max('order'))['order__max'] or 0
        
        TestQuestion.objects.create(
            test=test,
            question=question,
            order=max_order + 1,
            marks=int(marks)
        )
        
        messages.success(request, "Question added to test!")
        return redirect('admin_panel:test_questions', test_id=test_id)
    
    return redirect('admin_panel:test_questions', test_id=test_id)


@staff_member_required
def add_question_to_test_from_list(request, test_id, question_id):
    """Add question to test when clicked from the tests list page"""
    test = get_object_or_404(Test, id=test_id)
    question = get_object_or_404(Question, id=question_id)
    
    # Check if question already in test
    if TestQuestion.objects.filter(test=test, question=question).exists():
        messages.warning(request, f"⚠️ Question already exists in '{test.name}'!")
        return redirect('admin_panel:test_list')
    
    # Get next order number
    max_order = TestQuestion.objects.filter(test=test).aggregate(models.Max('order'))['order__max'] or 0
    
    # Add question to test
    TestQuestion.objects.create(
        test=test,
        question=question,
        order=max_order + 1,
        marks=1
    )
    
    messages.success(request, f"✅ Question added to '{test.name}' successfully!")
    return redirect('admin_panel:question_list')


@staff_member_required
def remove_question_from_test(request, test_id, test_question_id):
    test_question = get_object_or_404(TestQuestion, id=test_question_id, test_id=test_id)
    test_question.delete()
    messages.success(request, "Question removed from test!")
    return redirect('admin_panel:test_questions', test_id=test_id)


# ============== STUDENT MANAGEMENT ==============
@staff_member_required
def student_list(request):
    """List students with search and filter"""
    students = User.objects.filter(is_student=True).select_related('student_profile')
    
    # Search by username or roll number
    search_query = request.GET.get('search', '')
    if search_query:
        students = students.filter(
            models.Q(username__icontains=search_query) |
            models.Q(student_profile__roll_number__icontains=search_query) |
            models.Q(student_profile__branch__icontains=search_query)
        )
    
    # Filter by branch
    branch_filter = request.GET.get('branch', '')
    if branch_filter:
        students = students.filter(student_profile__branch=branch_filter)
    
    branches = StudentProfile.objects.exclude(branch__isnull=True).exclude(branch='').values_list('branch', flat=True).distinct()
    
    context = {
        'students': students,
        'branches': branches,
        'search_query': search_query,
        'branch_filter': branch_filter,
    }
    return render(request, 'admin_panel/students/student_list.html', context)


@staff_member_required
def student_detail(request, student_id):
    student = get_object_or_404(User, id=student_id, is_student=True)
    attempts = Attempt.objects.filter(student=student).select_related('test')
    
    total_attempts = attempts.count()
    passed = attempts.filter(is_passed=True).count()
    failed = attempts.filter(is_passed=False).count()
    avg_score = attempts.aggregate(models.Avg('score_obtained'))['score_obtained__avg'] or 0
    
    context = {
        'student': student,
        'attempts': attempts,
        'total_attempts': total_attempts,
        'passed': passed,
        'failed': failed,
        'avg_score': round(avg_score, 2),
    }
    return render(request, 'admin_panel/students/student_detail.html', context)


# ============== REPORTS ==============
@staff_member_required
def reports(request):
    test_performance = []
    for test in Test.objects.all():
        attempts = Attempt.objects.filter(test=test, status='COMPLETED')
        total = attempts.count()
        if total > 0:
            avg_score = attempts.aggregate(models.Avg('score_obtained'))['score_obtained__avg'] or 0
            pass_count = attempts.filter(is_passed=True).count()
            test_performance.append({
                'test': test,
                'total_attempts': total,
                'avg_score': round(avg_score, 2),
                'pass_rate': round((pass_count / total) * 100, 2),
                'pass_count': pass_count,
                'fail_count': total - pass_count,
            })
    
    context = {
        'test_performance': test_performance,
        'total_students': User.objects.filter(is_student=True).count(),
        'total_attempts': Attempt.objects.count(),
        'total_tests': Test.objects.count(),
    }
    return render(request, 'admin_panel/reports/performance.html', context)