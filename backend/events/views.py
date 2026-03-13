import logging
from django.db.models import Count
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from events.models import Event, Registration
from events.serializers import EventSerializer, RegistrationSerializer

logger = logging.getLogger(__name__)

class EventViewSet(viewsets.ModelViewSet):
    queryset         = Event.objects.all().order_by("-start_date")
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), _OrganizerOrAdmin()]
        return [IsAuthenticated()]

    @action(detail=True, methods=["post"], url_path="register")
    def register(self, request, pk=None):
        event = self.get_object()
        if Registration.objects.filter(user=request.user, event=event).exists():
            return Response({"detail": "already registered"}, status=status.HTTP_400_BAD_REQUEST)
        Registration.objects.create(user=request.user, event=event)
        return Response({"detail": "registered successfully"}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="unregister")
    def unregister(self, request, pk=None):
        event = self.get_object()
        deleted, _ = Registration.objects.filter(user=request.user, event=event).delete()
        if not deleted:
            return Response({"detail": "registration not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "unregistered successfully"})

    @action(detail=True, methods=["get"], url_path="registrations")
    def registrations(self, request, pk=None):
        event = self.get_object()
        regs  = Registration.objects.filter(event=event).select_related("user")
        return Response(RegistrationSerializer(regs, many=True).data)

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        popular = (
            Event.objects
            .annotate(registration_count=Count("registration"))
            .order_by("-registration_count")
            .values("id", "name", "registration_count")[:5]
        )
        return Response({
            "total_events":        Event.objects.count(),
            "total_registrations": Registration.objects.count(),
            "popular_events":      list(popular),
        })

class RegistrationViewSet(viewsets.ModelViewSet):
    serializer_class   = RegistrationSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Registration.objects.filter(user=self.request.user)

class _OrganizerOrAdmin:
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and
                    getattr(request.user, "role", "") in ("organizer", "admin"))
