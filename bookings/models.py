from django.db import models
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.validators import RegexValidator


class ActivitySchedule(models.Model):
    schedule_id = models.CharField(
        max_length=7,
        validators=[
            RegexValidator(
                regex=r'^\d{7}$',
                message='Must be exactly 7 digits (e.g., 0000001).',
            )
        ]
    )
    organizer_id = models.CharField(max_length=255)
    activity_id = models.CharField(max_length=255)
    location = models.TextField()
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    expected_participants = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.title}"

    def get_absolute_url(self):
        return reverse('bookings:activity_detail', args=[str(self.id)])

    class Meta:
        verbose_name = 'activity'
        verbose_name_plural = 'activities'
        ordering = ['-date', '-start_time']

class Activity(models.Model):
    activity_id = models.CharField(
        max_length=8,
        validators=[
            RegexValidator(
                regex=r'^\d{8}$',
                message='Must be exactly 8 digits (e.g., 00000001).',
            )
        ]
    )
    activity_name = models.CharField(max_length=255)

