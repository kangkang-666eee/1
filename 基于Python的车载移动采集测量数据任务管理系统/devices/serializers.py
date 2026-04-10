from rest_framework import serializers
from .models import Device, DeviceBorrowRecord
from users.serializers import UserSerializer

class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = '__all__'

class DeviceBorrowRecordSerializer(serializers.ModelSerializer):
    user_detail = UserSerializer(source='user', read_only=True)
    device_detail = DeviceSerializer(source='device', read_only=True)

    class Meta:
        model = DeviceBorrowRecord
        fields = '__all__'
        read_only_fields = ['user', 'status', 'actual_return_time']
