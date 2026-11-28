from django.contrib import admin
from .models import ActivitySchedule, Activity, Organizer


class ActivityScheduleInline(admin.TabularInline):
    model = ActivitySchedule


class OrganizerAdmin(admin.ModelAdmin):
    model = Organizer
    list_display = ['organizer_id', 'organizer_name',
                    'address', 'organizer_type']


class ActivityAdmin(admin.ModelAdmin):
    model = Activity
    list_display = ['activity_id', 'activity_name']
    inlines = [ActivityScheduleInline]


admin.site.register(Organizer, OrganizerAdmin)
admin.site.register(Activity, ActivityAdmin)
