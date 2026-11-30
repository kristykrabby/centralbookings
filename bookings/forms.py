from django import forms
from .models import Activity, ActivitySchedule, Organizer

class OrganizerChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f" ({obj.organizer_id}) | {obj.organizer_name}"
    
class ActivityScheduleFilterForm(forms.Form):
    TIME_PERIOD_CHOICES = [
        ("", "Any Time"),
        ("morning", "Morning"),
        ("afternoon", "Afternoon"),
        ("evening", "Evening")
    ]

    SORT_CHOICES = [
        ("", "Default Order"),
        ("organizer", "Organizer"),
        ("activity", "Activity"),
        ("location", "Location"),
        ("date", "Date"),
        ("start_time", "Start Time"),
        ("end_time", "End Time"),
        ("expected_participants", "Expected Participants"),
    ]

    SORT_DIRECTION = [
        ("asc", "Ascending"),
        ("desc", "Descending")
    ]

    organizer = OrganizerChoiceField(
        queryset = Organizer.objects.order_by("organizer_id"),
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

    location = forms.MultipleChoiceField(
        choices = [],
        required = False,
        widget = forms.CheckboxSelectMultiple,
        label = "Location"
    )

    sort_by = forms.ChoiceField(
        choices = SORT_CHOICES,
        required = False,
        label = "Sort By"
    )

    sort_direction = forms.ChoiceField(
        choices = SORT_DIRECTION,
        required = False,
        label = "Order"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        locations = (
            ActivitySchedule.objects.order_by("location").values_list("location", flat=True).distinct()
        )

        location_choices = []

        for location in locations:
            location_choices.append((location, location))

        self.fields["location"].choices = location_choices
