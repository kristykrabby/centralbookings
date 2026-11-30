from multiprocessing import context
from .models import Activity, ActivitySchedule, Organizer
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


class ActivityScheduleListView(ListView):
    model = ActivitySchedule
    template_name = "activityschedulelist.html"


class ActivityDetailView(DetailView):
    model = Activity
    template_name = "activitydetail.html"


class OrganizerListView(ListView):
    model = Organizer
    template_name = "organizerlist.html"
