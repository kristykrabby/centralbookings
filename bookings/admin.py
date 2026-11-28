from django.contrib import admin
from .models import ActivitySchedule, Activity, Organizer


class ActivityInline(admin.TabularInline):
    model = Activity


class ActivityScheduleAdmin(admin.ModelAdmin):
    model = ActivitySchedule
    list_display = ['schedule_id', 'organizer_id', 'activity_id',
                    'location', 'date', 'start_time', 'end_time', 
                    'expected_participants']
#    inlines = [ActivityInline,]


class OrganizerAdmin(admin.ModelAdmin):
    model = Organizer
    list_display = ['organizer_id', 'organizer_name',
                    'address', 'organizer_type']


admin.site.register(ActivitySchedule, ActivityScheduleAdmin)
admin.site.register(Organizer, OrganizerAdmin)
