from django.urls import path
from .views import ActivityDetailView, ActivityListView

app_name = "bookings"

urlpatterns = [
    path('activity/', ActivityListView.as_view(),
         name='activity_list'),
    path('activity/<str:pk>/', ActivityDetailView.as_view(),
         name='activity_detail'),
]
