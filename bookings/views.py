from .models import Activity, ActivitySchedule, Organizer
from bookings.models import Participant, Attended
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView
from django.views.generic.edit import UpdateView
# from accounts.mixins import RoleRequiredMixin
# from accounts.decorators import role_required
from django.db.models import Avg
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone


from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.views.generic import ListView
from datetime import time
from .forms import ActivityScheduleFilterForm

class ActivityScheduleListView(ListView):
    model = ActivitySchedule
    template_name = "activityschedulelist.html"
    context_object_name = "schedules"

    SORT_FIELDS = {
        "organizer": "organizer_id__organizer_name",
        "activity": "activity_id__activity_name",
        "location": "location",
        "date": "date",
        "start_time": "start_time",
        "end_time": "end_time",
        "expected_participants": "expected_participants",
    }

    def get_queryset(self):
        queryset = ActivitySchedule.objects.select_related('activity_id', 'organizer_id')

        form = ActivityScheduleFilterForm(self.request.GET or None)

        if not self.request.GET or not form.is_valid():
            return queryset
        
        if form.is_valid():
            organizer = form.cleaned_data.get("organizer")
            start_date = form.cleaned_data.get("start_date")
            end_date = form.cleaned_data.get("end_date")
            time_of_day = form.cleaned_data.get("time")
            locations = form.cleaned_data.get("location")
            sort_by = form.cleaned_data.get("sort_by")
            sort_direction = form.cleaned_data.get("sort_direction")

            if organizer:
                queryset = queryset.filter(organizer_id = organizer)

            if start_date and end_date:
                queryset = queryset.filter(date__range = (start_date, end_date))
            elif start_date:
                queryset = queryset.filter(date = start_date)
            elif end_date:
                queryset = queryset.filter(date__lte=end_date)

            if time_of_day == "morning":
                queryset = queryset.filter(start_time__lt=time(12, 0))
            elif time_of_day == "afternoon":
                queryset = queryset.filter(start_time__lt=time(18, 0), start_time__gte=time(12, 0))
            elif time_of_day == "evening":
                queryset = queryset.filter(start_time__gte=time(18, 0))

            if len(locations) > 0:
                queryset = queryset.filter(location__in = locations)

            if sort_by in self.SORT_FIELDS:
                field = self.SORT_FIELDS[sort_by]
                order_expr = field
                if sort_direction == "desc":
                    order_expr = f"-{field}"
                queryset = queryset.order_by(order_expr)
            else:
                queryset = queryset.order_by("schedule_id")
                    
            return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = ActivityScheduleFilterForm(self.request.GET or None)
        participant = getattr(self.request.user, 'participant', None)
        if participant:
            context['registered_ids'] = set(
                participant.attendances.values_list('schedule_id', flat=True)
            )
        else:
            context['registered_ids'] = set()
        return context

    def post(self, request, *args, **kwargs):
        participant = getattr(request.user, 'participant', None)
        if participant is None:
            return redirect(request.path)

        schedule = get_object_or_404(ActivitySchedule, pk=request.POST.get('schedule_id'))

        record = Attended.objects.filter(participant=participant, schedule=schedule)
        if record.exists():
            record.delete()
        else:
            Attended.objects.create(participant=participant, schedule=schedule,
                                    attended=False)

        return redirect(request.path)


class ActivityDetailView(DetailView):
    model = Activity
    template_name = "activitydetail.html"


class OrganizerListView(ListView):
    model = Organizer
    template_name = "organizerlist.html"


class ParticipantListView(ListView):
    model = Participant
    template_name = "participantlist.html"
