from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    # Dashboard
    path('', views.admin_dashboard, name='dashboard'),
    
    # Topics
    path('topics/', views.topic_list, name='topic_list'),
    path('topics/add/', views.topic_add, name='topic_add'),
    path('topics/edit/<int:topic_id>/', views.topic_edit, name='topic_edit'),
    path('topics/delete/<int:topic_id>/', views.topic_delete, name='topic_delete'),
    
    # Questions
    path('questions/', views.question_list, name='question_list'),
    path('questions/add/', views.question_add, name='question_add'),
    path('questions/edit/<int:question_id>/', views.question_edit, name='question_edit'),
    path('questions/delete/<int:question_id>/', views.question_delete, name='question_delete'),
    
    # Tests
    path('tests/', views.test_list, name='test_list'),
    path('tests/add/', views.test_add, name='test_add'),
    path('tests/edit/<int:test_id>/', views.test_edit, name='test_edit'),
    path('tests/delete/<int:test_id>/', views.test_delete, name='test_delete'),
    path('tests/<int:test_id>/questions/', views.test_questions, name='test_questions'),
    path('tests/<int:test_id>/add-question/', views.add_question_to_test, name='add_question_to_test'),
    path('tests/<int:test_id>/add-question/<int:question_id>/', views.add_question_to_test_from_list, name='add_question_to_test_from_list'),
    path('tests/<int:test_id>/remove-question/<int:test_question_id>/', views.remove_question_from_test, name='remove_question_from_test'),
    
    # Students
    path('students/', views.student_list, name='student_list'),
    path('students/<int:student_id>/', views.student_detail, name='student_detail'),
    
    # Reports
    path('reports/', views.reports, name='reports'),
]