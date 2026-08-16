from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Topic, Question

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent_topic', 'created_at']
    search_fields = ['name']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'question_type', 'topic', 'difficulty', 'created_at']
    list_filter = ['question_type', 'topic', 'difficulty', 'is_active']
    search_fields = ['question_text']