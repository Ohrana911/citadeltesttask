import secrets
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import OpenApiExample, extend_schema, inline_serializer
from rest_framework import generics, serializers as rf_serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from proxy.models import VirtualMachine

from .serializers import (
    ActivateKeySerializer,
    ChangePasswordSerializer,
    RegisterSerializer,
    UserProfileSerializer,
)
from .tasks import send_activation_email

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        if user.activation_key:
            send_activation_email.delay(user.email, user.activation_key)

        return Response(
            {
                'detail': 'Регистрация успешна. Письмо с ключом отправлено на почту.',
                **serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]


class ProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class RefreshActivationKeyView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        new_key = secrets.token_hex(16)
        user.activation_key = new_key
        user.activation_key_expires = timezone.now() + timedelta(days=7)
        user.save(update_fields=['activation_key', 'activation_key_expires', 'updated_at'])
        send_activation_email.delay(user.email, new_key)
        return Response(
            {
                'detail': 'Новый ключ сгенерирован и отправлен на почту.',
                'activation_key_expires': user.activation_key_expires,
            },
            status=status.HTTP_200_OK,
        )


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'old_password': ['Неверный текущий пароль.']}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password', 'updated_at'])
        return Response({'detail': 'Пароль успешно изменён.'}, status=status.HTTP_200_OK)


_activate_key_response = inline_serializer(
    name='ActivateKeyResponse',
    fields={
        'user_id': rf_serializers.IntegerField(help_text='ID пользователя для WebSocket /ws/status/{user_id}/'),
        'name': rf_serializers.CharField(),
        'host': rf_serializers.CharField(),
        'port': rf_serializers.IntegerField(),
        'protocol': rf_serializers.CharField(),
    },
)


@extend_schema(
    summary='Активация ключа',
    description=(
        'Тело запроса — JSON `{"key": "<строка из личного кабинета или письма>"}`. '
        'Успех: выдаётся прокси и ключ сбрасывается.'
    ),
    auth=[],
    request=ActivateKeySerializer,
    responses={200: _activate_key_response},
    examples=[
        OpenApiExample(
            'Пример',
            value={'key': '0123456789abcdef0123456789abcdef'},
            request_only=True,
        ),
    ],
)
class ActivateKeyView(APIView):
    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request):
        serializer = ActivateKeySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        key = serializer.validated_data['key']

        user = User.objects.select_for_update().filter(activation_key=key).first()
        if not user:
            return Response({'detail': 'Неверный ключ активации.'}, status=status.HTTP_400_BAD_REQUEST)
        if user.activation_key_expires and user.activation_key_expires < timezone.now():
            return Response({'detail': 'Срок действия ключа истёк.'}, status=status.HTTP_400_BAD_REQUEST)

        vm = (
            VirtualMachine.objects.select_for_update()
            .filter(is_active=True, current_user__isnull=True)
            .order_by('id')
            .first()
        )
        if not vm:
            if not VirtualMachine.objects.filter(is_active=True).exists():
                return Response(
                    {
                        'detail': (
                            'Нет активных прокси в пуле. В админке Django включите «Активна» '
                            '(Is active) хотя бы у одной виртуальной машины.'
                        ),
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            return Response({'detail': 'Все прокси заняты.'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        vm.current_user = user
        vm.last_used_at = timezone.now()
        vm.save(update_fields=['current_user', 'last_used_at'])

        user.activation_key = None
        user.activation_key_expires = None
        user.save(update_fields=['activation_key', 'activation_key_expires', 'updated_at'])

        return Response(
            {
                'user_id': user.id,
                'name': vm.name,
                'host': vm.host,
                'port': vm.port,
                'protocol': vm.protocol,
            },
            status=status.HTTP_200_OK,
        )


