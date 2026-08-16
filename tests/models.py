from django.db import models
from django.conf import settings
from django.utils import timezone
from questions.models import Question

class Test(models.Model):
    """Test/Quiz model"""
    TEST_TYPES = [
        ('APTITUDE', 'Aptitude Test'),
        ('CODING', 'Coding Quiz'),
        ('MIXED', 'Mixed Test'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    test_type = models.CharField(max_length=20, choices=TEST_TYPES, default='APTITUDE')
    
    # Timing
    time_limit_minutes = models.IntegerField(default=30)
    passing_score = models.IntegerField(default=40, help_text="Passing percentage")
    
    # Scheduling
    start_date = models.DateTimeField(blank=True, null=True)
    end_date = models.DateTimeField(blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_published = models.BooleanField(default=False)
    
    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_tests')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    @property
    def total_questions(self):
        return self.test_questions.count()
    
    @property
    def is_available(self):
        """Check if test is currently available for students"""
        now = timezone.now()
        if not self.is_active or not self.is_published:
            return False
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True
    
    class Meta:
        ordering = ['-created_at']


class TestQuestion(models.Model):
    """Mapping between Test and Questions with order"""
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='test_questions')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='test_questions')
    order = models.IntegerField(default=0)
    marks = models.IntegerField(default=1)
    
    class Meta:
        ordering = ['order']
        unique_together = ['test', 'question']
    
    def __str__(self):
        return f"{self.test.name} - Q{self.order}"


class Attempt(models.Model):
    """Track student's test attempt"""
    STATUS_CHOICES = [
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('TIMED_OUT', 'Timed Out'),
        ('ABANDONED', 'Abandoned'),
    ]
    
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='test_attempts')
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    
    # Timing
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    time_taken = models.IntegerField(default=0, help_text="Time taken in seconds")
    
    # Scores
    total_questions = models.IntegerField(default=0)
    attempted_questions = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    wrong_answers = models.IntegerField(default=0)
    score_obtained = models.FloatField(default=0.0, help_text="Score in percentage")
    marks_obtained = models.FloatField(default=0.0)
    total_marks = models.FloatField(default=0.0)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='IN_PROGRESS')
    is_passed = models.BooleanField(default=False)
    
    # Metadata
    submitted_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.student.username} - {self.test.name} ({self.status})"
    
    @property
    def remaining_time(self):
        """Calculate remaining time in seconds"""
        if self.status != 'IN_PROGRESS':
            return 0
        elapsed = (timezone.now() - self.start_time).total_seconds()
        remaining = (self.test.time_limit_minutes * 60) - elapsed
        return max(0, int(remaining))
    
    @property
    def is_expired(self):
        """Check if test time is up"""
        if self.status != 'IN_PROGRESS':
            return False
        return self.remaining_time <= 0
    
    def calculate_score(self):
        """Calculate final score"""
        answers = self.answers.all()
        
        # ✅ Re-evaluate all answers before calculating score
        for answer in answers:
            if answer.question.question_type == 'MCQ' and answer.selected_option:
                answer.evaluate_mcq()
        
        self.total_questions = self.test.total_questions
        self.attempted_questions = answers.filter(selected_option__isnull=False).count()
        self.correct_answers = answers.filter(is_correct=True).count()
        self.wrong_answers = answers.filter(is_correct=False, selected_option__isnull=False).count()
        
        # Calculate marks
        total_marks = 0
        marks_obtained = 0
        for answer in answers:
            test_question = TestQuestion.objects.filter(test=self.test, question=answer.question).first()
            if test_question:
                total_marks += test_question.marks
                if answer.is_correct:
                    marks_obtained += test_question.marks
        
        self.total_marks = total_marks
        self.marks_obtained = marks_obtained
        
        if total_marks > 0:
            self.score_obtained = (marks_obtained / total_marks) * 100
        else:
            self.score_obtained = 0
        
        self.is_passed = self.score_obtained >= self.test.passing_score
        self.status = 'COMPLETED'
        self.submitted_at = timezone.now()
        self.save()
        
        return {
            'score_obtained': self.score_obtained,
            'is_passed': self.is_passed,
            'correct_answers': self.correct_answers,
            'wrong_answers': self.wrong_answers,
        }
    
    class Meta:
        ordering = ['-start_time']


class Answer(models.Model):
    """Store student's answer for each question"""
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    
    # Student's response
    selected_option = models.CharField(max_length=10, blank=True, null=True)  # For MCQ
    submitted_code = models.TextField(blank=True, null=True)  # For coding questions
    
    # Evaluation
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.FloatField(default=0.0)
    
    # Timing
    answered_at = models.DateTimeField(auto_now_add=True)
    time_taken = models.IntegerField(default=0, help_text="Time taken in seconds")
    
    def __str__(self):
        return f"{self.attempt.student.username} - Q{self.question.id}"
    
    def evaluate_mcq(self):
        """Evaluate MCQ answer"""
        if not self.selected_option:
            return False
        
        # Get the correct answer from the question
        correct_answer = self.question.correct_answer
        
        # ✅ Map selected option (A, B, C, D) to actual value
        option_mapping = {
            'A': self.question.option_a,
            'B': self.question.option_b,
            'C': self.question.option_c,
            'D': self.question.option_d,
        }
        
        # Get the actual value of the selected option
        selected_value = option_mapping.get(self.selected_option, '')
        
        # ✅ Compare the actual values (not the letters)
        if selected_value.strip() == correct_answer.strip():
            self.is_correct = True
            # Get marks from TestQuestion
            try:
                test_question = TestQuestion.objects.get(test=self.attempt.test, question=self.question)
                self.marks_obtained = test_question.marks
            except TestQuestion.DoesNotExist:
                self.marks_obtained = 1
        else:
            self.is_correct = False
            self.marks_obtained = 0
        
        self.save()
        return self.is_correct
    
    class Meta:
        ordering = ['answered_at']