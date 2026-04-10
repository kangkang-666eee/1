from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', '系统管理员'),
        ('manager', '项目经理'),
        ('operator', '外业采集人员'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='operator', verbose_name='角色')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系电话')

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
