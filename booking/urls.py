from django.urls import path
from .views import RoomListView, RoomBookingsListView, BookingCreateView, FreeRoomsView

urlpatterns = [
    path("rooms/", RoomListView.as_view(), name="rooms-list"),
    path("rooms/<int:id>/bookings/", RoomBookingsListView.as_view(), name="room-bookings"),
    path("rooms/free/", FreeRoomsView.as_view(), name="rooms-free"),
    path("bookings/", BookingCreateView.as_view(), name="booking-create"),
]
