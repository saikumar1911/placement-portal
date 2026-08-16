from django.urls import path
from . import views

urlpatterns = [
    path('instructions/<int:test_id>/', views.test_instructions, name='test_instructions'),
    path('start/<int:test_id>/', views.start_test, name='start_test'),
    path('submit-answer/', views.submit_answer, name='submit_answer'),
    path('submit/<int:attempt_id>/', views.submit_test, name='submit_test'),
    path('result/<int:attempt_id>/', views.test_result, name='test_result'),
    path('debug/', views.debug_tests, name='debug_tests'),
]