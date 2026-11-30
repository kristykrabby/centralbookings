from django.contrib import admin

from .models import (
    Activity,
    ActivitySchedule,
    Attended,
    ContactPerson,
    Faculty,
    Organizer,
    Participant,
    Staff,
    Student,
)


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
    list_display = ['organizer_id', 'organizer_name', 'organizer_type',
                    'street', 'barangay', 'city', 'region']
    inlines = [ContactPersonInline]


class ContactPersonAdmin(admin.ModelAdmin):
    model = ContactPerson
    list_display = ['organizer', 'organizer_name', 'con_first', 'con_mi',
                    'con_last', 'contact_email', 'contact_number']
    list_select_related = ['organizer']
    search_fields = ['con_first', 'con_last', 'contact_email',
                     'organizer__organizer_name']

    @admin.display(description='Organizer name',
                   ordering='organizer__organizer_name')
    def organizer_name(self, obj):
        return obj.organizer.organizer_name

    def get_readonly_fields(self, request, obj=None):
        return ['organizer'] if obj else []


class ActivityAdmin(admin.ModelAdmin):
    model = Activity
    list_display = ['activity_id', 'activity_name']
    inlines = [ActivityScheduleInline]


class ActivityScheduleAdmin(admin.ModelAdmin):
    model = ActivitySchedule
    list_display = ['schedule_id', 'organizer', 'activity', 'location',
                    'sch_month', 'sch_day', 'sch_year',
                    'start_time', 'end_time', 'expected_participants']
    inlines = [AttendedInline]


BASE_FIELDS = ['id_number', 'par_first', 'par_mi', 'par_last',
               'birth_month', 'birth_day', 'birth_year',
               'department', 'participant_type']
SEARCH_FIELDS = ['par_first', 'par_last', 'id_number']


class StudentAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['year_level']
    readonly_fields = ['id_number', 'participant_type']
    search_fields = SEARCH_FIELDS
    list_filter = ['year_level', 'department']


class FacultyAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['course_instructed']
    readonly_fields = ['id_number', 'participant_type']
    search_fields = SEARCH_FIELDS


class StaffAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['role']
    readonly_fields = ['id_number', 'participant_type']
    search_fields = SEARCH_FIELDS


class ParticipantAdmin(admin.ModelAdmin):
    list_display = BASE_FIELDS + ['year_level', 'course_instructed', 'role']
    list_filter = ['participant_type', 'department']
    search_fields = SEARCH_FIELDS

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
admin.site.register(ContactPerson, ContactPersonAdmin)
admin.site.register(Activity, ActivityAdmin)
admin.site.register(ActivitySchedule, ActivityScheduleAdmin)
