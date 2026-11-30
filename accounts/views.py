from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView, UpdateView

from bookings.models import Participant
from .forms import RegisterForm, ParticipantUpdateForm


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')


class ParticipantUpdateView(LoginRequiredMixin, UpdateView):
    model = Participant
    form_class = ParticipantUpdateForm
    template_name = 'registration/profile_update.html'
    success_url = reverse_lazy('homepage')

    def get_object(self, queryset=None):
        try:
            return self.request.user.participant
        except Participant.DoesNotExist:
            raise Http404("This account has no participant record.")
