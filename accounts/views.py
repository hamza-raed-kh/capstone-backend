from django.shortcuts import get_object_or_404
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User, UserBlock, UserFollower, UserInterest
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    UserBlockSerializer,
    UserFollowerSerializer,
    UserInterestSerializer,
    NestedUserSerializer,
    AdminTokenObtainPairSerializer,
    ChangePasswordSerializer,
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)


class MeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request):
        request.user.is_active = False
        request.user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)

class UserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        serializer = UserSerializer(target)
        return Response(serializer.data)


class FollowedUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        exists = UserFollower.objects.filter(
            followed=target, follower=request.user
        ).exists()

        return Response({"is_followed": exists})


class FollowUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        if target == request.user:
            return Response({"detail": "Cannot follow yourself"}, status=status.HTTP_400_BAD_REQUEST)
        _, created = UserFollower.objects.get_or_create(
            followed=target, follower=request.user
        )
        if created:
            return Response(status=status.HTTP_201_CREATED)
        return Response({"detail": "Already following"}, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        deleted, _ = UserFollower.objects.filter(
            followed=target, follower=request.user
        ).delete()
        if deleted:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({"detail": "Not following"}, status=status.HTTP_404_NOT_FOUND)


class UserFollowersListView(generics.ListAPIView):
    serializer_class = UserFollowerSerializer
    permission_classes = (permissions.AllowAny,)

    def get_queryset(self):
        user = get_object_or_404(User, pk=self.kwargs["pk"])
        return UserFollower.objects.filter(followed=user)


class UserFollowingListView(generics.ListAPIView):
    serializer_class = UserFollowerSerializer
    permission_classes = (permissions.AllowAny,)

    def get_queryset(self):
        user = get_object_or_404(User, pk=self.kwargs["pk"])
        return UserFollower.objects.filter(follower=user)


class BlockUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        if target == request.user:
            return Response({"detail": "Cannot block yourself"}, status=status.HTTP_400_BAD_REQUEST)
        _, created = UserBlock.objects.get_or_create(
            blocker=request.user, blocked=target
        )
        if not created:
            return Response({"detail": "Already blocked"}, status=status.HTTP_200_OK)
        UserFollower.objects.filter(follower=request.user, followed=target).delete()
        UserFollower.objects.filter(follower=target, followed=request.user).delete()
        return Response(status=status.HTTP_201_CREATED)

    def delete(self, request, pk):
        target = get_object_or_404(User, pk=pk)
        deleted, _ = UserBlock.objects.filter(
            blocker=request.user, blocked=target
        ).delete()
        if deleted:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({"detail": "Not blocked"}, status=status.HTTP_404_NOT_FOUND)


class BlockedUsersListView(generics.ListAPIView):
    serializer_class = UserBlockSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return UserBlock.objects.filter(blocker=self.request.user)


class UserInterestView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        interests = UserInterest.objects.filter(user=request.user)
        serializer = UserInterestSerializer(interests, many=True)
        return Response(serializer.data)

    def put(self, request):
        topic_ids = request.data.get("topic_ids", [])
        if not isinstance(topic_ids, list):
            return Response(
                {"detail": "topic_ids must be a list."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = request.user
        UserInterest.objects.filter(user=user).delete()
        for tid in topic_ids:
            UserInterest.objects.create(user=user, topic_id=tid)
        interests = UserInterest.objects.filter(user=user)
        serializer = UserInterestSerializer(interests, many=True)
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class DeleteAccountView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        password = request.data.get("password", "")
        if not request.user.check_password(password):
            return Response(
                {"detail": "Incorrect password."},
                status=status.HTTP_403_FORBIDDEN,
            )
        request.user.is_active = False
        request.user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = NestedUserSerializer
    permission_classes = (permissions.AllowAny,)


class AdminTokenObtainPairView(TokenObtainPairView):
    serializer_class = AdminTokenObtainPairSerializer
