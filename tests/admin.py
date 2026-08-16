from django.contrib import admin
from .models import Test, TestQuestion, Attempt, Answer

class TestQuestionInline(admin.TabularInline):
    model = TestQuestion
    extra = 1
    ordering = ['order']

@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ['name', 'test_type', 'total_questions', 'is_published', 'is_active', 'created_at']
    list_filter = ['test_type', 'is_published', 'is_active']
    search_fields = ['name', 'description']
    inlines = [TestQuestionInline]

@admin.register(TestQuestion)
class TestQuestionAdmin(admin.ModelAdmin):
    list_display = ['test', 'question', 'order', 'marks']
    list_filter = ['test']
    search_fields = ['test__name', 'question__question_text']

@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'test', 'score_obtained', 'is_passed', 'status', 'start_time']
    list_filter = ['status', 'is_passed', 'test']
    search_fields = ['student__username', 'test__name']
    readonly_fields = ['start_time', 'submitted_at']

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['attempt', 'question', 'selected_option', 'is_correct', 'marks_obtained']
    list_filter = ['is_correct']
    search_fields = ['attempt__student__username', 'question__question_text']