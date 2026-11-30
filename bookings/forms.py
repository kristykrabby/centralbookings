from django import forms
from .models import Activity, ActivitySchedule, Organizer

class OrganizerChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.organizer_name} ({obj.organizer_id})"
    
class ActivityScheduleFilterForm(forms.Form):
    TIME_PERIOD_CHOICES = [
        ("", "Any Time"),
        ("morning", "Morning"),
        ("afternoon", "Afternoon"),
        ("evening", "Evening")
    ]

    organizer = OrganizerChoiceField(
        queryset = Organizer.objects.order_by("organizer_name"),
        required = False,
        empty_label = "All Organizers",
    )

    start_date = forms.DateField(
        required = False,
        label = "From Date(or exact date)",
        widget = forms.DateInput(attrs={"type": "date"})
    )

    end_date = forms.DateField(
        required = False,
        label = "To Date",
        widget = forms.DateInput(attrs={"type": "date"})
    )

    time = forms.ChoiceField(
        choices = TIME_PERIOD_CHOICES,
        required = False,
        label = "Starting Time"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)