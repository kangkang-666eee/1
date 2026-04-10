from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DeviceViewSet, DeviceBorrowRecordViewSet

router = DefaultRouter()
router.register(r'devices', DeviceViewSet)
router.register(r'borrow-records', DeviceBorrowRecordViewSet, basename='borrow-record')

urlpatterns = [
    path('', include(router.urls)),
]
