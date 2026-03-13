from rest_framework import serializers
from events.models import Event, Registration

class EventSerializer(serializers.ModelSerializer):
    registration_count = serializers.SerializerMethodField()
    class Meta:
        model  = Event
        fields = ["id", "name", "description", "start_date", "end_date",
                  "location", "created_at", "updated_at", "registration_count"]
    def get_registration_count(self, obj):
        return obj.registration_set.count()

class RegistrationSerializer(serializers.ModelSerializer):
    username   = serializers.CharField(source="user.username", read_only=True)
    event_name = serializers.CharField(source="event.name",    read_only=True)
    class Meta:
        model  = Registration
        fields = ["id", "user", "username", "event", "event_name", "registered_at"]
