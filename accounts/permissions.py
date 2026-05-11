from rest_framework.permissions import BasePermission, SAFE_METHODS
from teams.models import TeamParticipant


class IsStaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff


class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user


class IsOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsEventOrganizerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and obj.organizer == request.user


class IsEventOrganizer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.organizer == request.user


class IsTeamLeaderOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and TeamParticipant.objects.filter(
            team=obj, user=request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists()


class IsTeamLeader(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return TeamParticipant.objects.filter(
            team=obj, user=request.user, leader=True,
            status=TeamParticipant.Status.ACCEPTED,
        ).exists()
