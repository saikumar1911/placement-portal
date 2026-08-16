from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.contrib import messages
from django.db import models
from .models import Test, TestQuestion, Attempt, Answer
from questions.models import Topic, Question
import json


@login_required
def test_instructions(request, test_id):
    """Show test instructions before starting"""
    try:
        test = get_object_or_404(Test, id=test_id)
    except:
        messages.error(request, "Test not found.")
        return redirect('student_dashboard')
    
    # Check if test is active and published
    if not test.is_active or not test.is_published:
        messages.error(request, "This test is not available.")
        return redirect('student_dashboard')
    
    # Check if test has questions
    if test.test_questions.count() == 0:
        messages.error(request, "This test has no questions.")
        return redirect('student_dashboard')
    
    # Check if student already completed this test
    existing_attempt = Attempt.objects.filter(student=request.user, test=test, status='COMPLETED').first()
    if existing_attempt:
        messages.warning(request, "You have already completed this test.")
        return redirect('student_dashboard')
    
    context = {
        'test': test,
        'total_questions': test.test_questions.count(),
    }
    return render(request, 'tests/test_instructions.html', context)


@login_required
def start_test(request, test_id):
    """Start the test and create attempt"""
    try:
        test = get_object_or_404(Test, id=test_id)
    except:
        messages.error(request, "Test not found.")
        return redirect('student_dashboard')
    
    # Check if test is available
    if not test.is_active or not test.is_published:
        messages.error(request, "This test is not available.")
        return redirect('student_dashboard')
    
    # Check if student already attempted
    existing_attempt = Attempt.objects.filter(student=request.user, test=test).first()
    if existing_attempt and existing_attempt.status == 'COMPLETED':
        messages.warning(request, "You have already completed this test.")
        return redirect('student_dashboard')
    
    # Create or get existing attempt
    if existing_attempt and existing_attempt.status == 'IN_PROGRESS':
        attempt = existing_attempt
    else:
        # Create new attempt
        attempt = Attempt.objects.create(
            student=request.user,
            test=test,
            total_questions=test.test_questions.count(),
            status='IN_PROGRESS'
        )
    
    # Get all questions for this test
    test_questions = TestQuestion.objects.filter(test=test).select_related('question')
    
    # Create answers if not exists
    for tq in test_questions:
        Answer.objects.get_or_create(
            attempt=attempt,
            question=tq.question,
            defaults={'time_taken': 0}
        )
    
    # Get answers with questions
    answers = Answer.objects.filter(attempt=attempt).select_related('question')
    
    context = {
        'attempt': attempt,
        'test': test,
        'answers': answers,
        'total_questions': test.test_questions.count(),
        'time_limit': test.time_limit_minutes * 60,
    }
    return render(request, 'tests/take_test.html', context)


@login_required
def submit_answer(request):
    """Submit answer via AJAX"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request'}, status=400)
    
    try:
        data = json.loads(request.body)
        answer_id = data.get('answer_id')
        selected_option = data.get('selected_option')
        
        answer = get_object_or_404(Answer, id=answer_id, attempt__student=request.user)
        
        # Update answer with selected option (A, B, C, or D)
        answer.selected_option = selected_option
        answer.time_taken = 0
        answer.save()
        
        # ✅ Re-evaluate with the fix
        if answer.question.question_type == 'MCQ' and selected_option:
            answer.evaluate_mcq()
        
        return JsonResponse({'success': True, 'is_correct': answer.is_correct})
        
    except Exception as e:
        print(f"❌ Error in submit_answer: {str(e)}")
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def submit_test(request, attempt_id):
    """Submit the entire test"""
    attempt = get_object_or_404(Attempt, id=attempt_id, student=request.user)
    
    if attempt.status == 'COMPLETED':
        return redirect('test_result', attempt_id=attempt.id)
    
    # Calculate final score
    result = attempt.calculate_score()
    messages.success(request, f"Test submitted! You scored {result['score_obtained']:.1f}%")
    return redirect('test_result', attempt_id=attempt.id)


@login_required
def test_result(request, attempt_id):
    """Show test results"""
    attempt = get_object_or_404(Attempt, id=attempt_id, student=request.user)
    
    if attempt.status != 'COMPLETED':
        attempt.calculate_score()
    
    answers = Answer.objects.filter(attempt=attempt).select_related('question')
    
    context = {
        'attempt': attempt,
        'answers': answers,
        'test': attempt.test,
    }
    return render(request, 'tests/test_result.html', context)


def debug_tests(request):
    """Debug view to check tests"""
    tests = Test.objects.all()
    output = "<h1>All Tests</h1>"
    if tests.exists():
        output += "<ul>"
        for test in tests:
            output += f"<li>ID: {test.id} - {test.name} - Active: {test.is_active} - Published: {test.is_published} - Questions: {test.test_questions.count()}</li>"
        output += "</ul>"
        output += f"<p>Total tests: {tests.count()}</p>"
        output += f'<p><a href="/tests/instructions/{tests.first().id}/">Click here to test instructions</a></p>'
    else:
        output += "<p>No tests found!</p>"
    return HttpResponse(output)