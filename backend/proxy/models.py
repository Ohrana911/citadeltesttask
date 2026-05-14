from django.conf import settings
from django.db import models


class VirtualMachine(models.Model):
    class Protocol(models.TextChoices):
        SOCKS5 = 'socks5', 'SOCKS5'
        HTTP = 'http', 'HTTP'
        HTTPS = 'https', 'HTTPS'

    name = models.CharField(max_length=128)
    host = models.CharField(max_length=255)
    port = models.PositiveIntegerField()
    protocol = models.CharField(max_length=16, choices=Protocol.choices)
    is_active = models.BooleanField(default=True)
    current_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='virtual_machines',
    )
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'proxy_virtualmachine'
        verbose_name = 'virtual machine'
        verbose_name_plural = 'virtual machines'

    def __str__(self) -> str:
        return f'{self.name} ({self.protocol}://{self.host}:{self.port})'
