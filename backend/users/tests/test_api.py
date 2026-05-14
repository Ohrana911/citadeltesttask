from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from proxy.models import VirtualMachine

User = get_user_model()

@pytest.fixture
def api():
    return APIClient()


@pytest.mark.django_db
def test_register_creates_user(api):
    payload = {
        'email': 'new@example.com',
        'password': 'ComplexPass1!',
        'password_confirm': 'ComplexPass1!',
    }
    r = api.post('/api/register/', payload, format='json')
    assert r.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(email='new@example.com').exists()
    assert 'email' in r.data


@pytest.mark.django_db
def test_register_duplicate_email(api):
    User.objects.create_user(email='dup@example.com', password='ComplexPass1!')
    r = api.post(
        '/api/register/',
        {
            'email': 'dup@example.com',
            'password': 'ComplexPass1!',
            'password_confirm': 'ComplexPass1!',
        },
        format='json',
    )
    assert r.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_login_returns_tokens(api):
    User.objects.create_user(email='u@example.com', password='ComplexPass1!')
    r = api.post(
        '/api/login/',
        {'email': 'u@example.com', 'password': 'ComplexPass1!'},
        format='json',
    )
    assert r.status_code == status.HTTP_200_OK
    assert 'access' in r.data and 'refresh' in r.data


@pytest.mark.django_db
def test_profile_requires_auth(api):
    r = api.get('/api/profile/')
    assert r.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_profile_authenticated(api):
    user = User.objects.create_user(email='p@example.com', password='ComplexPass1!')
    api.force_authenticate(user=user)
    r = api.get('/api/profile/')
    assert r.status_code == status.HTTP_200_OK
    assert r.data['email'] == 'p@example.com'


@pytest.mark.django_db
def test_activate_key_assigns_vm(api):
    user = User.objects.create_user(
        email='act@example.com',
        password='ComplexPass1!',
        activation_key='deadbeef' * 4,
        activation_key_expires=timezone.now() + timedelta(days=1),
    )
    VirtualMachine.objects.create(
        name='vm1',
        host='127.0.0.1',
        port=1080,
        protocol=VirtualMachine.Protocol.SOCKS5,
        is_active=True,
    )
    r = api.post('/api/activate-key/', {'key': user.activation_key}, format='json')
    assert r.status_code == status.HTTP_200_OK
    assert r.data['host'] == '127.0.0.1'
    assert r.data['user_id'] == user.id
    user.refresh_from_db()
    assert user.activation_key is None


@pytest.mark.django_db
def test_activate_key_invalid(api):
    r = api.post('/api/activate-key/', {'key': 'no-such-key'}, format='json')
    assert r.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_activate_key_only_inactive_vms(api):
    user = User.objects.create_user(
        email='inact@example.com',
        password='ComplexPass1!',
        activation_key='cafebabe' * 4,
        activation_key_expires=timezone.now() + timedelta(days=1),
    )
    VirtualMachine.objects.create(
        name='off',
        host='10.0.0.1',
        port=1080,
        protocol=VirtualMachine.Protocol.SOCKS5,
        is_active=False,
    )
    r = api.post('/api/activate-key/', {'key': user.activation_key}, format='json')
    assert r.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert 'Активна' in (r.data.get('detail') or '')


@pytest.mark.django_db
def test_swagger_schema_available(api):
    r = api.get('/api/schema/', HTTP_ACCEPT='application/vnd.oai.openapi+json; version=3.0')
    assert r.status_code == status.HTTP_200_OK
    assert 'openapi' in r.data