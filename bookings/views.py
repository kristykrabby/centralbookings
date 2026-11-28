from multiprocessing import context
from .models import Activity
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


class ActivityListView(ListView):
    model = Activity
    template_name = "activitylist.html"


class ActivityDetailView(DetailView):
    model = Activity
    template_name = "activitydetail.html"

    def get_success_url(self):
        return reverse_lazy('bookings:activity_detail',
                            kwargs={'pk': self.kwargs['pk']})
