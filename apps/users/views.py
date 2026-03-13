from datetime import datetime, timezone

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.authentication import decode_token, generate_token
from core.permissions import IsAuthenticated

from .models import TokenBlacklist, User
from .serializers import LoginSerializer, RegisterSerializer, UpdateUserSerializer, UserSerializer


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        from apps.access_control.models import Role

        default_role = Role.objects.filter(name='user').first()

        user = User(
            first_name=data['first_name'],
            last_name=data['last_name'],
            middle_name=data.get('middle_name', ''),
            email=data['email'],
            role=default_role,
        )
        user.set_password(data['password'])
        user.save()

        token = generate_token(user.id)

        return Response(
            {'token': token, 'user': UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        user = (
            User.objects.select_related('role')
            .filter(email=data['email'], is_active=True)
            .first()
        )

        if not user or not user.check_password(data['password']):
            return Response(
                {'detail': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        token = generate_token(user.id)

        return Response({'token': token, 'user': UserSerializer(user).data})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token = request.auth
        payload = decode_token(token)
        expires_at = datetime.fromtimestamp(payload['exp'], tz=timezone.utc)

        TokenBlacklist.objects.get_or_create(
            token=token,
            defaults={'expires_at': expires_at},
        )

        return Response({'detail': 'Successfully logged out.'})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def put(self, request):
        serializer = UpdateUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        user.save(update_fields=list(serializer.validated_data.keys()) + ['updated_at'])

        return Response(UserSerializer(user).data)

    def delete(self, request):
        token = request.auth
        payload = decode_token(token)
        expires_at = datetime.fromtimestamp(payload['exp'], tz=timezone.utc)

        TokenBlacklist.objects.get_or_create(
            token=token,
            defaults={'expires_at': expires_at},
        )

        user = request.user
        user.is_active = False
        user.save(update_fields=['is_active', 'updated_at'])

        return Response({'detail': 'Account has been deactivated.'})
