from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task(name='users.send_activation_email')
def send_activation_email(email: str, activation_key: str) -> str:
    subject = 'Ваш ключ активации'
    message = (
        f'Здравствуйте!\n\n'
        f'Ваш ключ активации для подключения к прокси: {activation_key}\n\n'
        f'Вставьте его в десктопное приложение и нажмите кнопку "Подключиться".'
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )
    return email