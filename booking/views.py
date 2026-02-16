from django.utils.dateparse import parse_datetime
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Room, Booking
from .serializers import RoomSerializer, BookingSerializer


class RoomListView(generics.ListAPIView):
    queryset = Room.objects.all().order_by("id")
    serializer_class = RoomSerializer


class RoomBookingsListView(generics.ListAPIView):
    serializer_class = BookingSerializer

    def get_queryset(self):
        room_id = self.kwargs["id"]
        return Booking.objects.filter(room_id=room_id).order_by("start_time")


class BookingCreateView(generics.CreateAPIView):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer


class FreeRoomsView(APIView):
    """
    GET /rooms/free/?start_time=<datetime>&end_time=<datetime>
    """

    def get(self, request):
        start_str = request.query_params.get("start_time")
        end_str = request.query_params.get("end_time")

        if not start_str or not end_str:
            return Response(
                {"detail": "start_time and end_time are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        start_time = parse_datetime(start_str)
        end_time = parse_datetime(end_str)

        if start_time is None or end_time is None:
            return Response(
                {"detail": "Invalid datetime format. Use ISO 8601, e.g. 2026-02-16T10:00:00Z"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if end_time <= start_time:
            return Response(
                {"detail": "end_time must be greater than start_time"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Комнаты без пересечений бронирований:
        # пересечение: booking.start < end AND booking.end > start
        rooms = Room.objects.exclude(
            bookings__start_time__lt=end_time,
            bookings__end_time__gt=start_time,
        ).distinct().order_by("id")

        data = RoomSerializer(rooms, many=True).data
        return Response(data, status=status.HTTP_200_OK)
