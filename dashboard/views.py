from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
import json
from django.utils.safestring import mark_safe

from django.db import models
from django.db.models import Avg, Count, Q
from tests.models import Test, Attempt, Answer
from questions.models import Topic, Question

User = get_user_model()


@login_required
def student_dashboard(request):
    """Student dashboard view with search and filter"""
    user = request.user
    student = user.student_profile
    
    # Get available tests
    available_tests = Test.objects.filter(is_active=True, is_published=True)
    
    # Search functionality for tests
    search_query = request.GET.get('search', '')
    if search_query:
        available_tests = available_tests.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(test_type__icontains=search_query)
        )
    
    # Filter by test type
    test_type_filter = request.GET.get('test_type', '')
    if test_type_filter:
        available_tests = available_tests.filter(test_type=test_type_filter)
    
    # Get student's attempt history
    attempts = Attempt.objects.filter(student=user).select_related('test')
    total_attempts = attempts.count()
    
    # Calculate stats
    passed_tests = attempts.filter(is_passed=True).count()
    failed_tests = attempts.filter(is_passed=False).count()
    
    # Get upcoming tests
    from django.utils import timezone
    upcoming_tests = Test.objects.filter(
        is_active=True, 
        is_published=True,
        start_date__gt=timezone.now()
    )
    
    # Get test history (completed attempts)
    completed_attempts = attempts.filter(status='COMPLETED').order_by('-submitted_at')[:5]
    
    # Calculate average score
    avg_score = 0
    if attempts.exists():
        avg_score = attempts.aggregate(models.Avg('score_obtained'))['score_obtained__avg'] or 0
    
    # Chart Data - Topic-wise Performance
    topic_data = []
    topics = Topic.objects.all()
    
    if topics.exists():
        for topic in topics:
            topic_questions = topic.questions.all()
            correct_count = 0
            total_count = 0
            
            for question in topic_questions:
                correct_answers = Answer.objects.filter(
                    attempt__student=user,
                    question=question,
                    is_correct=True
                )
                if correct_answers.exists():
                    correct_count += correct_answers.count()
                    total_count += 1
            
            if total_count > 0:
                topic_data.append({
                    'name': topic.name,
                    'correct': correct_count,
                    'total': total_count,
                    'percentage': round((correct_count / total_count) * 100, 2) if total_count > 0 else 0
                })
    
    # Chart Data - Score Timeline
    score_timeline = []
    real_attempts = Attempt.objects.filter(student=user, status='COMPLETED').order_by('submitted_at')[:10]
    
    if real_attempts.exists():
        for attempt in real_attempts:
            score_timeline.append({
                'test': attempt.test.name,
                'score': round(attempt.score_obtained, 2),
                'date': attempt.submitted_at.strftime('%Y-%m-%d') if attempt.submitted_at else 'N/A'
            })
    
    # Get all test types for filter dropdown
    test_types = Test.objects.filter(is_active=True, is_published=True).values_list('test_type', flat=True).distinct()
    
    context = {
        'user': user,
        'student': student,
        'available_tests': available_tests,
        'upcoming_tests': upcoming_tests[:3],
        'total_attempts': total_attempts,
        'passed_tests': passed_tests,
        'failed_tests': failed_tests,
        'avg_score': round(avg_score, 2) if avg_score > 0 else 0,
        'recent_attempts': completed_attempts,
        'topic_data': mark_safe(json.dumps(topic_data)),
        'score_timeline': mark_safe(json.dumps(score_timeline)),
        'has_real_topic_data': len(topic_data) > 0,
        'has_real_score_data': len(score_timeline) > 0,
        'search_query': search_query,
        'test_type_filter': test_type_filter,
        'test_types': test_types,
    }
    return render(request, 'dashboard/student_dashboard.html', context)


@staff_member_required
def admin_dashboard(request):
    """Admin dashboard view with real data only"""
    
    # Real stats from database
    total_students = User.objects.filter(is_student=True).count()
    total_tests = Test.objects.count()
    total_questions = Question.objects.count()
    total_attempts = Attempt.objects.count()
    
    # Recent activity
    recent_attempts = Attempt.objects.select_related('student', 'test').order_by('-submitted_at')[:10]
    recent_tests = Test.objects.order_by('-created_at')[:5]
    
    # Test Performance Stats (only tests with actual attempts)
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
    
    # ✅ IMPORTANT: Pass has_real_test_stats to template
    has_real_test_stats = len(tests_stats) > 0
    
    context = {
        'total_students': total_students,
        'total_tests': total_tests,
        'total_questions': total_questions,
        'total_attempts': total_attempts,
        'recent_attempts': recent_attempts,
        'recent_tests': recent_tests,
        'tests_stats': mark_safe(json.dumps(tests_stats)),
        'has_real_test_stats': has_real_test_stats,  # ✅ Fixed
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
def leaderboard(request):
    """Leaderboard - Top performers across all tests"""
    attempts = Attempt.objects.filter(status='COMPLETED')
    
    leaderboard_data = (
        attempts
        .values('student__username', 'student__id')
        .annotate(
            avg_score=Avg('score_obtained'),
            total_attempts=Count('id'),
            passed_count=Count('id', filter=Q(is_passed=True))
        )
        .order_by('-avg_score')[:50]
    )
    
    for index, item in enumerate(leaderboard_data, 1):
        item['rank'] = index
    
    context = {
        'leaderboard': leaderboard_data,
    }
    return render(request, 'dashboard/leaderboard.html', context)


def home(request):
    return render(request, 'dashboard/home.html')