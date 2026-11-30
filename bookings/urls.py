from django.urls import path
from .views import ActivityDetailView, ActivityListView,
from .views import ActivityScheduleListView, OrganizerListView

app_name = "bookings"

urlpatterns = [
    path('activities/', ActivityScheduleListView.as_view(),
         name='activityschedule_list'),
    path('activity/<str:pk>/', ActivityDetailView.as_view(),
         name='activity_detail'),
    path('organizer/', OrganizerListView.as_view(),
         name='organizer_list'),
]
