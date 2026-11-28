from django.urls import path
from .views import ActivityListView, ActivityDetailView

app_name = "bookings"

urlpatterns = [
    path('activities', ActivityListView.as_view(), name='activity_list'),
    path('activity/<int:pk>/', ActivityDetailView.as_view(),
         name='activity_detail'),
]
