from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Project, Task, Image
from devices.models import Device
from .serializers import ProjectSerializer, TaskSerializer, ImageSerializer
from backend.utils.ai_helper import analyze_task_progress
import io
from django.core.files.base import ContentFile
from django.http import HttpResponse
import openpyxl
from PIL import Image as PILImage
import exifread

class DashboardStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # 1. 基础总览数据
        if user.role in ['admin', 'manager']:
            tasks = Task.objects.all()
            images = Image.objects.all()
            devices = Device.objects.all()
        else:
            tasks = Task.objects.filter(executor=user)
            images = Image.objects.filter(task__executor=user)
            devices = Device.objects.none()
            
        task_stats = {
            'total': tasks.count(),
            'pending': tasks.filter(status='pending').count(),
            'in_progress': tasks.filter(status='in_progress').count(),
            'completed': tasks.filter(status='completed').count(),
        }
        
        image_stats = {
            'total': images.count(),
            'approved': images.filter(status='approved').count(),
            'rejected': images.filter(status='rejected').count(),
            'pending': images.filter(status='pending').count(),
        }
        
        device_stats = {
            'total': devices.count(),
            'available': devices.filter(status='available').count(),
            'borrowed': devices.filter(status='borrowed').count(),
            'maintenance': devices.filter(status='maintenance').count(),
        }

        # 2. 近7天数据采集趋势
        today = timezone.now().date()
        last_7_days = [today - timedelta(days=i) for i in range(6, -1, -1)]
        trend_data = []
        for day in last_7_days:
            count = images.filter(upload_time__date=day).count()
            trend_data.append({
                'date': day.strftime('%m-%d'),
                'count': count
            })

        # 3. 延期预警任务列表
        warning_date = today + timedelta(days=2)
        overdue_tasks = tasks.filter(
            status__in=['pending', 'in_progress'],
            deadline__lte=warning_date
        ).order_by('deadline')[:5]
        
        warnings = [{
            'id': t.id,
            'name': t.name,
            'deadline': t.deadline.strftime('%Y-%m-%d'),
            'executor': t.executor.username,
            'is_overdue': t.deadline < today
        } for t in overdue_tasks]

        # 4. 全局数据质量报告（自动化审核结果）
        total_images_count = images.count()
        approved_images_count = images.filter(status='approved').count()
        missing_gps_count = images.filter(longitude__isnull=True).count()
        missing_time_count = images.filter(capture_time__isnull=True).count()
        
        # 5. 各任务执行明细
        task_details = []
        for task in tasks:
            t_images = task.images.all()
            task_details.append({
                'id': task.id,
                'name': task.name,
                'project': task.project.name,
                'status': task.get_status_display(),
                'executor': task.executor.username,
                'total_images': t_images.count(),
                'approved': t_images.filter(status='approved').count(),
                'completion_rate': f"{(t_images.filter(status='approved').count() / t_images.count() * 100):.1f}%" if t_images.count() > 0 else "0%"
            })
        
        quality_report = {
            'total_images': total_images_count,
            'approved_images': approved_images_count,
            'pass_rate': f"{(approved_images_count / total_images_count * 100):.1f}%" if total_images_count > 0 else "0%",
            'issues': {
                'missing_gps': missing_gps_count,
                'missing_time': missing_time_count
            },
            'task_details': task_details
        }

        return Response({
            'tasks': task_stats,
            'images': image_stats,
            'devices': device_stats,
            'trend': trend_data,
            'warnings': warnings,
            'quality_report': quality_report
        })

class IsManagerOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.role in ['admin', 'manager'])

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrAdmin]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['get'])
    def data_report(self, request, pk=None):
        project = self.get_object()
        tasks = project.tasks.all()
        
        # 统计数据
        total_tasks = tasks.count()
        completed_tasks = tasks.filter(status='completed').count()
        
        all_images = Image.objects.filter(task__in=tasks)
        total_images = all_images.count()
        approved_images = all_images.filter(status='approved').count()
        rejected_images = all_images.filter(status='rejected').count()
        
        # 错误原因统计
        missing_gps = all_images.filter(longitude__isnull=True).count()
        missing_time = all_images.filter(capture_time__isnull=True).count()
        
        # 按任务维度的明细
        task_details = []
        for task in tasks:
            t_images = task.images.all()
            task_details.append({
                'id': task.id,
                'name': task.name,
                'status': task.get_status_display(),
                'executor': task.executor.username,
                'total_images': t_images.count(),
                'approved': t_images.filter(status='approved').count(),
                'rejected': t_images.filter(status='rejected').count(),
                'completion_rate': f"{(t_images.filter(status='approved').count() / t_images.count() * 100):.1f}%" if t_images.count() > 0 else "0%"
            })
            
        report_data = {
            'project_name': project.name,
            'summary': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'total_images': total_images,
                'approved_images': approved_images,
                'rejected_images': rejected_images,
                'pass_rate': f"{(approved_images / total_images * 100):.1f}%" if total_images > 0 else "0%"
            },
            'issues': {
                'missing_gps': missing_gps,
                'missing_time': missing_time
            },
            'task_details': task_details
        }
        
        return Response(report_data)

    @action(detail=True, methods=['get'])
    def export_report(self, request, pk=None):
        project = self.get_object()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "项目图像清单"
        
        headers = ['任务名称', '采集地点', '上传时间', '图像文件名', '经度', '纬度', '审核状态', '审核意见']
        ws.append(headers)
        
        tasks = project.tasks.all()
        for task in tasks:
            images = task.images.all()
            for img in images:
                ws.append([
                    task.name,
                    task.location,
                    img.upload_time.strftime('%Y-%m-%d %H:%M:%S') if img.upload_time else '',
                    img.image_file.name.split('/')[-1] if img.image_file else '',
                    str(img.longitude) if img.longitude else '',
                    str(img.latitude) if img.latitude else '',
                    img.get_status_display(),
                    img.review_comments or ''
                ])
                
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="project_{project.id}_report.xlsx"'
        wb.save(response)
        return response

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return Task.objects.all()
        return Task.objects.filter(executor=user)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        task = self.get_object()
        new_status = request.data.get('status')
        if new_status in dict(Task.STATUS_CHOICES).keys():
            task.status = new_status
            task.save()
            return Response({'status': task.status})
        return Response({'detail': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def ai_chat(self, request, pk=None):
        task = self.get_object()
        history = request.data.get('history', [])
        user_input = request.data.get('message', '请分析当前任务进度')
        
        images = task.images.all()
        image_data = []
        for img in images:
            image_data.append({
                'id': img.id,
                'status': img.get_status_display(),
                'coords': f"{img.longitude}, {img.latitude}" if img.longitude else "无",
                'time': img.capture_time.strftime('%Y-%m-%d %H:%M:%S') if img.capture_time else "无",
                'address': img.resolved_address or "未解析"
            })
            
        task_info = {
            '任务名称': task.name,
            '截止日期': str(task.deadline),
            '当前状态': task.get_status_display(),
            '所属项目': task.project.name,
            '执行人': task.executor.username,
            '已上传图像': image_data
        }
        
        # 将用户最新消息加入历史
        history.append({"role": "user", "content": user_input})
        
        # 调用 AI
        from backend.utils.ai_helper import analyze_task_progress
        ai_response = analyze_task_progress(str(task_info), history=history[:-1]) # 排除掉刚加进去的 user_input 因为 helper 会自己加 context
        
        return Response({
            'response': ai_response,
            'history': history + [{"role": "assistant", "content": ai_response}]
        })

class ImageViewSet(viewsets.ModelViewSet):
    serializer_class = ImageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'manager']:
            return Image.objects.all()
        return Image.objects.filter(task__executor=user)

    def _get_exif_data(self, image_file):
        try:
            tags = exifread.process_file(image_file)
            
            def _convert_to_degrees(value):
                d = float(value.values[0].num) / float(value.values[0].den)
                m = float(value.values[1].num) / float(value.values[1].den)
                s = float(value.values[2].num) / float(value.values[2].den)
                return d + (m / 60.0) + (s / 3600.0)

            lon, lat, capture_time = None, None, None
            if 'GPS GPSLongitude' in tags and 'GPS GPSLatitude' in tags:
                lon = _convert_to_degrees(tags['GPS GPSLongitude'])
                lat = _convert_to_degrees(tags['GPS GPSLatitude'])
                
                lon_ref = tags.get('GPS GPSLongitudeRef')
                lat_ref = tags.get('GPS GPSLatitudeRef')
                
                if lon_ref and lon_ref.values[0] == 'W':
                    lon = -lon
                if lat_ref and lat_ref.values[0] == 'S':
                    lat = -lat
                    
            if 'EXIF DateTimeOriginal' in tags:
                date_str = str(tags['EXIF DateTimeOriginal'])
                try:
                    # EXIF format is usually 'YYYY:MM:DD HH:MM:SS'
                    import datetime
                    capture_time = datetime.datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
                    capture_time = timezone.make_aware(capture_time)
                except Exception:
                    pass
            
            return lon, lat, capture_time
        except Exception:
            return None, None, None

    def perform_create(self, serializer):
        image_instance = serializer.save()
        
        # Create thumbnail
        try:
            img = PILImage.open(image_instance.image_file)
            # Ensure correct orientation based on EXIF before thumbnailing
            if hasattr(PILImage, 'ExifTags'):
                try:
                    for orientation in PILImage.ExifTags.TAGS.keys():
                        if PILImage.ExifTags.TAGS[orientation] == 'Orientation':
                            break
                    exif = img._getexif()
                    if exif is not None:
                        exif = dict(exif.items())
                        if orientation in exif:
                            if exif[orientation] == 3:
                                img = img.rotate(180, expand=True)
                            elif exif[orientation] == 6:
                                img = img.rotate(270, expand=True)
                            elif exif[orientation] == 8:
                                img = img.rotate(90, expand=True)
                except Exception:
                    pass

            img.thumbnail((200, 200))
            thumb_io = io.BytesIO()
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(thumb_io, format='JPEG')
            thumb_file = ContentFile(thumb_io.getvalue(), name=f"thumb_{image_instance.image_file.name.split('/')[-1]}")
            image_instance.thumbnail.save(thumb_file.name, thumb_file, save=False)
        except Exception as e:
            pass

        # Extract EXIF
        try:
            image_instance.image_file.seek(0)
            lon, lat, capture_time = self._get_exif_data(image_instance.image_file)
            
            is_valid = True
            comments = []

            if lon and lat:
                image_instance.longitude = lon
                image_instance.latitude = lat
            else:
                is_valid = False
                comments.append("缺失GPS坐标")

            if capture_time:
                image_instance.capture_time = capture_time
            else:
                is_valid = False
                comments.append("缺失拍摄时间")

            # 自动化审核逻辑
            if is_valid:
                image_instance.status = 'approved'
                image_instance.review_comments = '系统自动审核：坐标及时间信息完整，通过。'
            else:
                image_instance.status = 'rejected'
                image_instance.review_comments = '系统自动审核不通过：' + '，'.join(comments)

        except Exception as e:
            image_instance.status = 'rejected'
            image_instance.review_comments = f'系统自动审核失败，解析异常: {str(e)}'

        image_instance.save()

    @action(detail=False, methods=['post'], permission_classes=[IsManagerOrAdmin])
    def auto_process(self, request):
        images = self.get_queryset().filter(longitude__isnull=False, latitude__isnull=False, resolved_address__isnull=True)
        count = 0
        for img in images:
            # Here we mock a reverse geocoding call
            # In a real scenario, you would call Amap/Baidu map API here
            img.resolved_address = f"模拟解析地址: 经度{img.longitude:.2f}, 纬度{img.latitude:.2f} 附近"
            img.save()
            count += 1
            
        return Response({'detail': f'成功处理并解析了 {count} 条带有坐标的数据'})

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAdmin])
    def review(self, request, pk=None):
        image = self.get_object()
        new_status = request.data.get('status')
        comments = request.data.get('comments', '')
        if new_status in ['approved', 'rejected']:
            image.status = new_status
            image.review_comments = comments
            image.save()
            return Response({'status': image.status})
        return Response({'detail': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)