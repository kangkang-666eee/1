from celery import shared_task
from django.utils import timezone
from .models import Task, Project
import datetime
import openpyxl
import io
from django.core.mail import EmailMessage

@shared_task
def check_deadline_and_alert():
    """
    每日凌晨2点：检查即将延期的任务（例如距离截止日期还有2天或更少）并发送预警。
    """
    today = timezone.now().date()
    warning_date = today + datetime.timedelta(days=2)
    
    tasks = Task.objects.filter(
        status__in=['pending', 'in_progress'],
        deadline__lte=warning_date
    )
    
    alert_messages = []
    for task in tasks:
        msg = f"预警: 任务 '{task.name}' (项目: {task.project.name}) 即将到期，截止日期为 {task.deadline}。负责人: {task.executor.username}"
        alert_messages.append(msg)
        print(msg)
    
    if alert_messages:
        # 在实际部署时，替换为真实的管理员或项目经理邮箱
        # send_mail('任务延期预警', '\n'.join(alert_messages), 'system@example.com', ['manager@example.com'])
        pass

    return f"Checked {tasks.count()} tasks for deadline warning."

@shared_task
def generate_weekly_report():
    """
    每周一：为所有项目生成数据报告并发送。
    """
    projects = Project.objects.all()
    
    for project in projects:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "项目图像清单"
        
        headers = ['任务名称', '采集地点', '上传时间', '图像文件名', '经度', '纬度', '审核状态', '审核意见']
        ws.append(headers)
        
        for task in project.tasks.all():
            for img in task.images.all():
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
                
        # Save to memory and send email (mock logic)
        excel_file = io.BytesIO()
        wb.save(excel_file)
        excel_file.seek(0)
        
        # email = EmailMessage(
        #     f'【每周报告】项目 {project.name} 数据报告',
        #     '附件是本周最新的项目图像采集审核报告。',
        #     'system@example.com',
        #     ['manager@example.com']
        # )
        # email.attach(f'project_{project.id}_report.xlsx', excel_file.read(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        # email.send()
        
        print(f"为项目 '{project.name}' 生成了每周报告。")
        
    return "Weekly reports generated and sent."
