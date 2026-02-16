import logging
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from .models import Room, Booking

logger = logging.getLogger(__name__)


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ["id", "name", "capacity", "has_projector"]


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["id", "room", "user_name", "start_time", "end_time", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        room = attrs.get("room")
        user_name = attrs.get("user_name")
        start_time = attrs.get("start_time")
        end_time = attrs.get("end_time")

        # 1) end_time <= start_time
        if end_time <= start_time:
            raise serializers.ValidationError("end_time must be greater than start_time")

        # 2) пересечения по комнате:
        # start_time < existing.end_time AND end_time > existing.start_time
        overlap_exists = Booking.objects.filter(
            room=room,
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exists()
        if overlap_exists:
            raise serializers.ValidationError("This room is already booked for this time interval")

        # 3) не более 3 активных броней пользователя (пересекаются с текущим моментом)
        now = timezone.now()
        active_count = Booking.objects.filter(
            user_name=user_name,
            start_time__gt=now,  # будущие
        ).count()

        # Если хочешь считать ещё и текущие активные (уже начались, но не закончились) — используй:
        # active_count = Booking.objects.filter(user_name=user_name, start_time__lt=now, end_time__gt=now).count() + \
        #               Booking.objects.filter(user_name=user_name, start_time__gt=now).count()

        if active_count >= 3:
            raise serializers.ValidationError("User already has 3 active bookings")

        return attrs

    def create(self, validated_data):
        # 4) transaction.atomic()
        with transaction.atomic():
            booking = Booking.objects.create(**validated_data)

            # 5) лог если менее чем за 10 минут до start_time
            now = timezone.now()
            delta = booking.start_time - now
            if delta.total_seconds() < 10 * 60:
                logger.warning(
                    "Booking created less than 10 minutes before start_time: user=%s room_id=%s start=%s",
                    booking.user_name,
                    booking.room_id,
                    booking.start_time,
                )

            return booking
