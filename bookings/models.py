from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import F, Max, Q
from django.urls import reverse


def month_field():
    return models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )


def day_field():
    return models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(31)],
    )


def year_field():
    return models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(9999)],
    )


def build_date(year, month, day):
    try:
        return date(year, month, day)
    except (TypeError, ValueError, OverflowError):
        return None


def format_name(first, mi, last):
    middle = f"{mi}." if mi else ""
    return " ".join(part for part in (first, middle, last) if part)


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
    street = models.CharField(max_length=255)
    barangay = models.CharField(max_length=255)
    city = models.CharField(max_length=255)
    region = models.CharField(max_length=255)

    class type(models.TextChoices):
        Internal = "Internal", "Internal"
        External = "External", "External"

    organizer_type = models.CharField(
        choices=type.choices,
        default=type.Internal,
    )

    @property
    def address(self):
        parts = (self.street, self.barangay, self.city, self.region)
        return ", ".join(part for part in parts if part)

    def __str__(self):
        return f"{self.organizer_id} | {self.organizer_name}"

#    def get_absolute_url(self):
#        return reverse('bookings:activity_detail', args=[str(self.pk)])

    class Meta:
        verbose_name = 'organizer'
        verbose_name_plural = 'organizers'
        ordering = ['organizer_id']


class ContactPerson(models.Model):
    organizer = models.OneToOneField(
        Organizer,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='contact_person',
    )

    con_first = models.CharField(max_length=255)
    con_mi = models.CharField(max_length=1, blank=True)
    con_last = models.CharField(max_length=255)
    contact_email = models.EmailField()
    contact_number = models.CharField(max_length=20)

    @property
    def full_name(self):
        return format_name(self.con_first, self.con_mi, self.con_last)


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
        return f"{self.activity_id} | {self.activity_name}"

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

    organizer = models.ForeignKey('Organizer', on_delete=models.CASCADE,
                                  related_name='activity_schedule')
    activity = models.ForeignKey('Activity', on_delete=models.CASCADE,
                                 related_name='activity_schedule')
    location = models.TextField()
    sch_month = month_field()
    sch_day = day_field()
    sch_year = year_field()
    start_time = models.TimeField()
    end_time = models.TimeField()
    expected_participants = models.PositiveIntegerField()

    @property
    def sch_date(self):
        return build_date(self.sch_year, self.sch_month, self.sch_day)

    def __str__(self):
        return f"{self.schedule_id}"

    class Meta:
        verbose_name = 'activity schedule'
        verbose_name_plural = 'activity schedules'
        ordering = ['schedule_id']
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=F("start_time")),
                name="end_time_after_start_time",
                violation_error_message="End time must be after start time.",
            )
        ]

    def clean(self):
        super().clean()
        parts = (self.sch_year, self.sch_month, self.sch_day)
        if None not in parts and self.sch_date is None:
            raise ValidationError({"sch_day": "Enter a valid calendar date."})
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError(
                {"end_time": "End time must be after start time."}
            )


class Participant(models.Model):
    id_number = models.CharField(
        max_length=6,
        primary_key=True,
        editable=False,
        validators=[RegexValidator(regex=r'^\d{6}$',
                                   message='Must be exactly 6 digits (e.g., 000001).')],
    )

    par_first = models.CharField(max_length=255)
    par_mi = models.CharField(max_length=1, blank=True)
    par_last = models.CharField(max_length=255)
    birth_month = month_field()
    birth_day = day_field()
    birth_year = year_field()
    department = models.CharField(max_length=255)

    class type(models.TextChoices):
        Student = "Student", "Student"
        Faculty = "Faculty", "Faculty"
        Staff = "Staff", "Staff"

    participant_type = models.CharField(
        max_length=7,
        choices=type.choices,
        editable=False,
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='participant',
        null=True,
        blank=True,
    )

    def save(self, *args, **kwargs):
        if not self.participant_type:
            raise ValueError("Create a Student, Faculty, or Staff, not a bare Participant.")
        if not self.id_number:
            last = Participant.objects.aggregate(Max('id_number'))['id_number__max']
            next_num = int(last) + 1 if last else 1
            self.id_number = f"{next_num:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.id_number}"

    @property
    def full_name(self):
        return format_name(self.par_first, self.par_mi, self.par_last)

    @property
    def birth_date(self):
        return build_date(self.birth_year, self.birth_month, self.birth_day)

    @birth_date.setter
    def birth_date(self, value):
        self.birth_year = value.year
        self.birth_month = value.month
        self.birth_day = value.day

    def clean(self):
        super().clean()
        parts = (self.birth_year, self.birth_month, self.birth_day)
        if None not in parts and self.birth_date is None:
            raise ValidationError({"birth_day": "Enter a valid calendar date."})

    @property
    def subtype(self):
        return getattr(self, self.participant_type.lower())

    class Meta:
        verbose_name = 'participant'
        verbose_name_plural = 'participants'
        ordering = ['id_number']


class Student(Participant):
    student_id_number = models.OneToOneField(
        Participant,
        on_delete=models.CASCADE,
        parent_link=True,
        primary_key=True,
        editable=False,
        db_column='student_id_number',
        related_name='student',
    )
    year_level = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4)],
    )

    def save(self, *args, **kwargs):
        self.participant_type = Participant.type.Student
        super().save(*args, **kwargs)


class Faculty(Participant):
    faculty_id_number = models.OneToOneField(
        Participant,
        on_delete=models.CASCADE,
        parent_link=True,
        primary_key=True,
        editable=False,
        db_column='faculty_id_number',
        related_name='faculty',
    )
    course_instructed = models.CharField(max_length=255)

    def save(self, *args, **kwargs):
        self.participant_type = Participant.type.Faculty
        super().save(*args, **kwargs)


class Staff(Participant):
    staff_id_number = models.OneToOneField(
        Participant,
        on_delete=models.CASCADE,
        parent_link=True,
        primary_key=True,
        editable=False,
        db_column='staff_id_number',
        related_name='staff',
    )
    role = models.CharField(max_length=255)

    def save(self, *args, **kwargs):
        self.participant_type = Participant.type.Staff
        super().save(*args, **kwargs)


class Attended(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE,
                                    related_name='attendances',
                                    db_column='id_number')
    schedule = models.ForeignKey(ActivitySchedule, on_delete=models.CASCADE,
                                 related_name='attendances')
    attended = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.attended}"

    class Meta:
        verbose_name = 'attended'
        verbose_name_plural = 'attended'
        ordering = ['participant', 'schedule']
