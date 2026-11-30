from django.contrib import admin
from .models import Organizer, ContactPerson
from .models import ActivitySchedule, Activity
from .models import Participant, Attended
from .models import Student, Faculty, Staff


class ActivityScheduleInline(admin.TabularInline):
    model = ActivitySchedule
    can_delete = False


class ContactPersonInline(admin.StackedInline):
    model = ContactPerson
    can_delete = False
    extra = 0


class AttendedInline(admin.TabularInline):
    model = Attended
    extra = 0
    can_delete = False


class OrganizerAdmin(admin.ModelAdmin):
    model = Organizer
    list_display = ['organizer_id', 'organizer_name',
                    'address', 'organizer_type']
    inlines = [ContactPersonInline]


class ActivityAdmin(admin.ModelAdmin):
    model = Activity
    list_display = ['activity_id', 'activity_name']
    inlines = [ActivityScheduleInline]


class ActivityScheduleAdmin(admin.ModelAdmin):
    model = ActivitySchedule
    list_display = ['schedule_id', 'organizer_id',
                    'activity_id', 'location', 'date',
                    'start_time', 'end_time', 'expected_participants']
    inlines = [AttendedInline]


BASE_FIELDS = ['id_number', 'name', 'birth_date', 'department', 'participant_type']


class StudentAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['year_level']
    readonly_fields = ['id_number', 'participant_type']
    search_fields = ['name', 'id_number']
    list_filter = ['year_level', 'department']


class FacultyAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['course_instructed']
    readonly_fields = ['id_number', 'participant_type']
    search_fields = ['name', 'id_number']


class StaffAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['role']
    readonly_fields = ['id_number', 'participant_type']
    search_fields = ['name', 'id_number']


class ParticipantAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['year_level', 'course_instructed', 'role']
    list_filter = ['participant_type', 'department']
    search_fields = ['name', 'id_number']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'student', 'faculty', 'staff'
        )

    @admin.display(description='Year level')
    def year_level(self, obj):
        return obj.student.year_level if hasattr(obj, 'student') else '-'

    @admin.display(description='Course instructed')
    def course_instructed(self, obj):
        return obj.faculty.course_instructed if hasattr(obj, 'faculty') else '-'

    @admin.display(description='Role')
    def role(self, obj):
        return obj.staff.role if hasattr(obj, 'staff') else '-'

    def has_add_permission(self, request):
        return False


admin.site.register(Participant, ParticipantAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(Faculty, FacultyAdmin)
admin.site.register(Staff, StaffAdmin)
admin.site.register(Organizer, OrganizerAdmin)
admin.site.register(Activity, ActivityAdmin)
admin.site.register(ActivitySchedule, ActivityScheduleAdmin)
