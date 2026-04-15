from django.contrib.auth import get_user_model, authenticate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.timezone import now
from django.db.models import Q

from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Profile, FinancialData
from .serializers import UserSerializer, SignupSerializer, ProfileSerializer, FinancialDataSerializer
from notifications.models import Notification

User = get_user_model()


# ---------------------------------------------------------------------------
# User data
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_data(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_avatar(request):
    if 'avatar' not in request.FILES:
        return Response({'error': 'No file uploaded'}, status=400)
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.avatar = request.FILES['avatar']
    profile.save()
    return Response({'message': 'Avatar updated successfully!', 'avatar': profile.avatar.url})


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class SignupView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = []

    def post(self, request):
        username = request.data.get('username') or request.data.get('email')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'message': 'Login successful',
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# ---------------------------------------------------------------------------
# Profile & Financial data
# ---------------------------------------------------------------------------

class ProfileSetupView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile


class FinancialInputView(generics.RetrieveUpdateAPIView):
    serializer_class = FinancialDataSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        data, _ = FinancialData.objects.get_or_create(user=self.request.user)
        return data


class FinancialDataView(generics.RetrieveAPIView):
    serializer_class = FinancialDataSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        data = get_object_or_404(FinancialData, user_id=user_id)
        return Response(self.get_serializer(data).data)


# ---------------------------------------------------------------------------
# Profile API (returns avatar from Profile model)
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    user = request.user
    profile = getattr(user, 'profile', None)
    avatar_url = ''
    if profile and profile.avatar:
        try:
            avatar_url = profile.avatar.url
        except ValueError:
            avatar_url = ''

    return JsonResponse({
        'id': str(user.id),
        'username': user.username,
        'email': user.email,
        'avatar': avatar_url,
    })


# ---------------------------------------------------------------------------
# User notifications
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_notifications(request):
    user = request.user
    subscription_type = 'premium' if user.is_premium else 'free'

    notifications = Notification.objects.filter(
        Q(user=user) | Q(recipients__in=['all', subscription_type])
    ).order_by('-timestamp')

    notifications_list = [
        {
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'status': n.status,
            'is_read': n.is_read,
            'timestamp': n.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        }
        for n in notifications
    ]
    return JsonResponse(notifications_list, safe=False)
