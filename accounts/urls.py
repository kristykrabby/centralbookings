from django.urls import path, include
from .views import ParticipantUpdateView, RegisterView

urlpatterns = [
    path('', include('django.contrib.auth.urls')),
    path('register/', RegisterView.as_view(), name='register'),
    path(
        '<str:username>/',
        ParticipantUpdateView.as_view(),
        name='profile_update'
    ),
]
