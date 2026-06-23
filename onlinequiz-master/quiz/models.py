from django.db import models
from student.models import Student

from django.contrib.auth.models import User
# Remove that line completely

# If you still need to define Course, add this code below your imports:

class Course(models.Model):
    course_name = models.CharField(max_length=100)
    question_number = models.PositiveIntegerField()
    total_marks = models.PositiveIntegerField()

    def __str__(self):
        return self.course_name


class Course(models.Model):
    course_name = models.CharField(max_length=50)
    question_number = models.PositiveIntegerField()
    total_marks = models.PositiveIntegerField()

    def __str__(self):
        return self.course_name
    


    


class Question(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    marks = models.PositiveIntegerField()
    question = models.CharField(max_length=600)
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    cat = (
        ('Option1', 'Option1'),
        ('Option2', 'Option2'),
        ('Option3', 'Option3'),
        ('Option4', 'Option4')
    )
    answer = models.CharField(max_length=200, choices=cat)

    def __str__(self):
        return self.question


class Video(models.Model):
    title = models.CharField(max_length=200)
    youtube_url = models.URLField()
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title

    def get_embed_url(self):
        import re
        match = re.search(r'(?:v=|be/)([\w-]+)', self.youtube_url)
        if match:
            return f"https://www.youtube.com/embed/{match.group(1)}"
        return self.youtube_url
    


    from django.db import models
from django.contrib.auth.models import User
from .models import Course  # If Course is in same file, skip this line

class Result(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    score = models.FloatField()
    date_taken = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.course.course_name} - {self.score}"

