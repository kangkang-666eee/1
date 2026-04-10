from rest_framework import serializers
from .models import Project, Task, Image
from users.serializers import UserSerializer

class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Image
        fields = '__all__'
        read_only_fields = ['upload_time', 'thumbnail', 'longitude', 'latitude', 'capture_time', 'resolved_address']

class TaskSerializer(serializers.ModelSerializer):
    executor_detail = UserSerializer(source='executor', read_only=True)
    images = ImageSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = '__all__'

class ProjectSerializer(serializers.ModelSerializer):
    created_by_detail = UserSerializer(source='created_by', read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ['created_by', 'created_at']
