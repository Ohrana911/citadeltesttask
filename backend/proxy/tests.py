from django.contrib.auth import get_user_model
from proxy.models import VirtualMachine


def test_virtual_machine_str():
    vm = VirtualMachine(name='n', host='h', port=1, protocol=VirtualMachine.Protocol.HTTP)
    assert 'h' in str(vm) and 'n' in str(vm)
