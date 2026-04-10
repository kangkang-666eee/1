from django.db import models
from users.models import User

class Device(models.Model):
    STATUS_CHOICES = (
        ('available', '可用'),
        ('borrowed', '借出'),
        ('maintenance', '维护中'),
    )
    name = models.CharField(max_length=100, verbose_name='设备名称')
    model = models.CharField(max_length=100, verbose_name='型号')
    serial_number = models.CharField(max_length=100, unique=True, verbose_name='编号')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '设备'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.name} - {self.serial_number}"

class DeviceBorrowRecord(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审批'),
        ('approved', '已批准'),
        ('rejected', '已拒绝'),
        ('returned', '已归还'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrow_records', verbose_name='借用人')
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='borrow_records', verbose_name='借用设备')
    start_time = models.DateTimeField(verbose_name='计划借用开始时间')
    end_time = models.DateTimeField(verbose_name='计划借用结束时间')
    actual_return_time = models.DateTimeField(null=True, blank=True, verbose_name='实际归还时间')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='申请时间')

    class Meta:
        verbose_name = '设备借用记录'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} 借用 {self.device.name}"
