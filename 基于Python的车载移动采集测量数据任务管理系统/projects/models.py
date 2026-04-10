from django.db import models
from users.models import User

class Project(models.Model):
    name = models.CharField(max_length=200, verbose_name='项目名称')
    client = models.CharField(max_length=200, verbose_name='客户名称', blank=True, null=True)
    start_time = models.DateField(verbose_name='开始时间')
    end_time = models.DateField(verbose_name='结束时间')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_projects', verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '项目'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

class Task(models.Model):
    STATUS_CHOICES = (
        ('pending', '未开始'),
        ('in_progress', '进行中'),
        ('completed', '已完成'),
    )
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks', verbose_name='所属项目')
    name = models.CharField(max_length=200, verbose_name='任务名称')
    location = models.CharField(max_length=200, verbose_name='采集地点')
    deadline = models.DateField(verbose_name='截止日期')
    executor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks', verbose_name='执行人')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='任务状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '采集任务'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

class Image(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审核'),
        ('approved', '审核通过'),
        ('rejected', '审核不通过'),
    )
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='images', verbose_name='所属任务')
    image_file = models.ImageField(upload_to='images/%Y/%m/%d/', verbose_name='图像文件')
    thumbnail = models.ImageField(upload_to='thumbnails/%Y/%m/%d/', null=True, blank=True, verbose_name='缩略图')
    upload_time = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='审核状态')
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True, verbose_name='经度')
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True, verbose_name='纬度')
    capture_time = models.DateTimeField(null=True, blank=True, verbose_name='拍摄时间')
    review_comments = models.TextField(blank=True, null=True, verbose_name='审核意见')
    resolved_address = models.CharField(max_length=255, blank=True, null=True, verbose_name='解析地址')

    class Meta:
        verbose_name = '采集图像'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.task.name} - Image {self.id}"
