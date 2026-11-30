from .models import Activity, ActivitySchedule, Organizer
from bookings.models import Participant, Attended
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView
from django.views.generic.edit import UpdateView
# from accounts.mixins import RoleRequiredMixin
# from accounts.decorators import role_required
from django.db.models import Avg
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone


from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.views.generic import ListView


class ActivityScheduleListView(ListView):
    model = ActivitySchedule
    template_name = "activityschedulelist.html"

    def get_queryset(self):
        return ActivitySchedule.objects.select_related('activity_id', 'organizer_id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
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
