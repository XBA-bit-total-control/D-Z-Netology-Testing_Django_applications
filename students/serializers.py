from django_testing.settings import MAX_STUDENTS_PER_COURSE
from django.core.exceptions import ValidationError
from rest_framework import serializers
from students.models import Course


class CourseSerializer(serializers.ModelSerializer):

    def validate_students(self, data):
        if isinstance(data, list):
            if len(data) > MAX_STUDENTS_PER_COURSE:
                raise ValidationError("The maximum number of students"
                                      " per course exceeds the allowed number")
        return data

    class Meta:
        model = Course
        fields = ("id", "name", "students")
