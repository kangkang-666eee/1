from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.http import HttpResponse
import openpyxl
from .models import Device, DeviceBorrowRecord
from .serializers import DeviceSerializer, DeviceBorrowRecordSerializer

class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.role == 'admin')

class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]

    @action(detail=False, methods=['get'])
    def export(self, request):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "设备清单"
        
        headers = ['ID', '设备名称', '型号', '编号', '状态', '创建时间']
        ws.append(headers)
        
        devices = self.get_queryset()
        for device in devices:
            ws.append([
                device.id,
                device.name,
                device.model,
                device.serial_number,
                device.get_status_display(),
                device.created_at.strftime('%Y-%m-%d %H:%M:%S') if device.created_at else ''
            ])
            
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="devices.xlsx"'
        wb.save(response)
        return response

class DeviceBorrowRecordViewSet(viewsets.ModelViewSet):
    serializer_class = DeviceBorrowRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return DeviceBorrowRecord.objects.all()
        return DeviceBorrowRecord.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def approve(self, request, pk=None):
        record = self.get_object()
        if record.status != 'pending':
            return Response({'detail': 'Only pending records can be approved.'}, status=status.HTTP_400_BAD_REQUEST)
        
        record.status = 'approved'
        record.device.status = 'borrowed'
        record.device.save()
        record.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def reject(self, request, pk=None):
        record = self.get_object()
        if record.status != 'pending':
            return Response({'detail': 'Only pending records can be rejected.'}, status=status.HTTP_400_BAD_REQUEST)
        
        record.status = 'rejected'
        record.save()
        return Response({'status': 'rejected'})

    @action(detail=True, methods=['post'])
    def return_device(self, request, pk=None):
        record = self.get_object()
        if record.user != request.user and request.user.role != 'admin':
            return Response({'detail': 'Not permitted.'}, status=status.HTTP_403_FORBIDDEN)
        
        if record.status != 'approved':
            return Response({'detail': 'Device is not borrowed.'}, status=status.HTTP_400_BAD_REQUEST)
        
        record.status = 'returned'
        record.actual_return_time = timezone.now()
        record.device.status = 'available'
        record.device.save()
        record.save()
        return Response({'status': 'returned'})
