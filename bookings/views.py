from datetime import time

# from accounts.mixins import RoleRequiredMixin
# from accounts.decorators import role_required
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView
from django.views.generic.detail import DetailView

from bookings.models import Attended, Participant

from .forms import ActivityScheduleFilterForm
from .models import Activity, ActivitySchedule, Organizer


class ActivityScheduleListView(ListView):
    model = ActivitySchedule
    template_name = "activityschedulelist.html"
    context_object_name = "schedules"

    SORT_FIELDS = {
        "organizer": "organizer__organizer_name",
        "activity": "activity__activity_name",
        "location": "location",
        "sch_date": "date_key",
        "start_time": "start_time",
        "end_time": "end_time",
        "expected_participants": "expected_participants",
    }

    @staticmethod
    def to_date_key(value):
        return value.year * 10000 + value.month * 100 + value.day

    def get_queryset(self):
        # date_key is the date as a YYYYMMDD number, used to filter and sort
        queryset = ActivitySchedule.objects.select_related('activity', 'organizer').annotate(
            date_key=F('sch_year') * 10000 + F('sch_month') * 100 + F('sch_day')
        )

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
                queryset = queryset.filter(organizer = organizer)

            if start_date and end_date:
                queryset = queryset.filter(
                    date_key__range=(self.to_date_key(start_date), self.to_date_key(end_date))
                )
            elif start_date:
                queryset = queryset.filter(date_key=self.to_date_key(start_date))
            elif end_date:
                queryset = queryset.filter(date_key__lte=self.to_date_key(end_date))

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
