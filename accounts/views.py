from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from posts.choices import NOTIFICATION_FOLLOW, NOTIFICATION_FOLLOW_ACCEPT, NOTIFICATION_FOLLOW_REQUEST
from posts.helpers import notify

from .choices import FOLLOW_ACCEPTED, FOLLOW_PENDING
from .models import Follow, Profile
from .serializers import (
    FollowSerializer,
    ProfileSerializer,
    RegisterSerializer,
    UserMiniSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ProfileViewSet(viewsets.ModelViewSet):
    serializer_class = ProfileSerializer
    lookup_field = 'user__username'
    lookup_url_kwarg = 'username'
    search_fields = ['user__username', 'user__first_name', 'bio']

    def get_queryset(self):
        return Profile.objects.select_related('user').all()

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAuthenticated()]

    def perform_update(self, serializer):
        serializer.save()

    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if request.method == 'PATCH':
            serializer = self.get_serializer(profile, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return Response(self.get_serializer(profile).data)

    @action(detail=True, methods=['post'])
    def follow(self, request, username=None):
        target = self.get_object().user
        if target == request.user:
            return Response({'detail': 'You cannot follow yourself.'}, status=400)
        old = Follow.objects.filter(follower=request.user, following=target).first()
        if old:
            old.delete()
            return Response({'following': False, 'requested': False})
        follow_status = FOLLOW_PENDING if target.profile.is_private else FOLLOW_ACCEPTED
        Follow.objects.create(follower=request.user, following=target, status=follow_status)
        notify(
            target,
            request.user,
            NOTIFICATION_FOLLOW_REQUEST if follow_status == FOLLOW_PENDING else NOTIFICATION_FOLLOW,
        )
        return Response(
            {
                'following': follow_status == FOLLOW_ACCEPTED,
                'requested': follow_status == FOLLOW_PENDING,
            }
        )

    @action(detail=True, methods=['get'])
    def followers(self, request, username=None):
        target = self.get_object().user
        rows = Follow.objects.filter(following=target, status=FOLLOW_ACCEPTED)
        users = [row.follower for row in rows.select_related('follower__profile')]
        return Response(UserMiniSerializer(users, many=True).data)

    @action(detail=True, methods=['get'])
    def following(self, request, username=None):
        target = self.get_object().user
        rows = Follow.objects.filter(follower=target, status=FOLLOW_ACCEPTED)
        users = [row.following for row in rows.select_related('following__profile')]
        return Response(UserMiniSerializer(users, many=True).data)

    @action(detail=False, methods=['get'])
    def follow_requests(self, request):
        rows = Follow.objects.filter(following=request.user, status=FOLLOW_PENDING).select_related(
            'follower__profile', 'following__profile'
        )
        return Response(FollowSerializer(rows, many=True).data)

    @action(detail=False, methods=['post'], url_path='follow-requests/(?P<follow_id>[0-9]+)/accept')
    def accept_request(self, request, follow_id=None):
        row = get_object_or_404(Follow, id=follow_id, following=request.user, status=FOLLOW_PENDING)
        row.status = FOLLOW_ACCEPTED
        row.save()
        notify(row.follower, request.user, NOTIFICATION_FOLLOW_ACCEPT)
        return Response({'detail': 'Request accepted.'})

    @action(detail=False, methods=['post'], url_path='follow-requests/(?P<follow_id>[0-9]+)/reject')
    def reject_request(self, request, follow_id=None):
        row = get_object_or_404(Follow, id=follow_id, following=request.user, status=FOLLOW_PENDING)
        row.delete()
        return Response({'detail': 'Request removed.'})

    @action(detail=False, methods=['post'])
    def toggle_private(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile.is_private = not profile.is_private
        profile.save()
        # Going public accepts all pending requests automatically
        if not profile.is_private:
            Follow.objects.filter(following=request.user, status=FOLLOW_PENDING).update(
                status=FOLLOW_ACCEPTED
            )
        return Response({'is_private': profile.is_private})
