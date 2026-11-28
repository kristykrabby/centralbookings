from django.db import models
from django.urls import reverse
from django.db.models import Max
# from accounts.models import Profile
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.validators import RegexValidator


class Organizer(models.Model):
    organizer_id = models.CharField(
        max_length=5,
        primary_key=True,
        editable=False,
        validators=[
            RegexValidator(
                regex=r'^\d{5}$',
                message='Must be exactly 5 digits (e.g., 00001).',
            )
        ],
    )

    def save(self, *args, **kwargs):
        if not self.organizer_id:
            last = Organizer.objects.aggregate(Max('organizer_id'))['organizer_id__max']
            next_num = int(last) + 1 if last else 1
            self.organizer_id = f"{next_num:05d}"
        super().save(*args, **kwargs)

    organizer_name = models.CharField(max_length=255)
    address = models.TextField()

    class type(models.TextChoices):
        Internal = "Internal", "Internal"
        External = "External", "External"

    organizer_type = models.CharField(
        choices=type.choices,
        default=type.Internal,
    )

    def __str__(self):
        return f"{self.organizer_id}"

#    def get_absolute_url(self):
#        return reverse('bookings:activity_detail', args=[str(self.pk)])

    class Meta:
        verbose_name = 'organizer'
        verbose_name_plural = 'organizers'
        ordering = ['organizer_id']


class Activity(models.Model):
    activity_id = models.CharField(
        max_length=8,
        primary_key=True,
        editable=False,
        validators=[
            RegexValidator(
                regex=r'^\d{8}$',
                message='Must be exactly 8 digits (e.g., 00000001).',
            )
        ],
    )

    def save(self, *args, **kwargs):
        if not self.activity_id:
            last = Activity.objects.aggregate(Max('activity_id'))['activity_id__max']
            next_num = int(last) + 1 if last else 1
            self.activity_id = f"{next_num:08d}"
        super().save(*args, **kwargs)

    activity_name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.activity_id}"

    def get_absolute_url(self):
        return reverse('bookings:activity_detail', args=[str(self.pk)])

    class Meta:
        verbose_name = 'activity'
        verbose_name_plural = 'activities'
        ordering = ['activity_id']


class ActivitySchedule(models.Model):
    schedule_id = models.CharField(
        max_length=7,
        primary_key=True,
        editable=False,
        validators=[
            RegexValidator(
                regex=r'^\d{7}$',
                message='Must be exactly 7 digits (e.g., 0000001).',
            )
        ],
    )

    def save(self, *args, **kwargs):
        if not self.schedule_id:
            last = ActivitySchedule.objects.aggregate(Max('schedule_id'))['schedule_id__max']
            next_num = int(last) + 1 if last else 1
            self.schedule_id = f"{next_num:07d}"
        super().save(*args, **kwargs)

    organizer_id = models.ForeignKey('Organizer', on_delete=models.CASCADE,
                                     related_name='activity_schedule')
    activity_id = models.ForeignKey('Activity', on_delete=models.CASCADE,
                                    related_name='activity_schedule')
    location = models.TextField()
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    expected_participants = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.schedule_id}"

#    def get_absolute_url(self):
#        return reverse('bookings:activity_detail', args=[str(self.pk)])

    class Meta:
        verbose_name = 'activity schedule'
        verbose_name_plural = 'activity schedules'
        ordering = ['schedule_id']

        
class Participant(models.Model):
    id_number = models.CharField(
        max_length=6,
        primary_key=True,
        editable=False,
        validators=[
            RegexValidator(
                regex=r'^\d{6}$',
                message='Must be exactly 6 digits (e.g., 000001).',
            )
        ],
    )

    def save(self, *args, **kwargs):
        if not self.id_number:
            last = Participant.objects.aggregate(Max('id_number'))['id_number__max']
            next_num = int(last) + 1 if last else 1
            self.id_number = f"{next_num:06d}"
        super().save(*args, **kwargs)

    name = models.CharField(max_length=255)
    birth_date = models.DateField()
    department = models.CharField(max_length=255)

    class type(models.TextChoices):
        Student = "Student", "Student"
        Faculty = "Faculty", "Faculty"
        Staff = "Staff", "Staff"

    participant_type = models.CharField(
        choices=type.choices,
        default=type.Student,
    )

    if participant_type == type.Student:
        year_level = models.PositiveIntegerField(
            validators=[MinValueValidator(1), MaxValueValidator(4)],)

    if participant_type == type.Faculty:
        course_instructed = models.CharField(max_length=255)

    if participant_type == type.Staff:
        role = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.id_number}"

    class Meta:
        verbose_name = 'participant'
        verbose_name_plural = 'participants'
        ordering = ['id_number']


class Attended(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE,
                                    related_name='attendances')
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE,
                                 related_name='attendances')
    attended = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.participant.id_number} - {self.activity.activity_id}"

    class Meta:
        verbose_name = 'attended'
        verbose_name_plural = 'attended'
        ordering = ['participant', 'activity']
