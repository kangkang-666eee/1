import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django_celery_beat.models import PeriodicTask, CrontabSchedule

def setup_periodic_tasks():
    # Create crontab for daily 2 AM
    schedule_daily, _ = CrontabSchedule.objects.get_or_create(
        minute='0',
        hour='2',
        day_of_week='*',
        day_of_month='*',
        month_of_year='*',
    )
    
    # Create crontab for weekly Monday 8 AM
    schedule_weekly, _ = CrontabSchedule.objects.get_or_create(
        minute='0',
        hour='8',
        day_of_week='1',
        day_of_month='*',
        month_of_year='*',
    )
    
    # Task 1: Daily overdue check
    PeriodicTask.objects.get_or_create(
        crontab=schedule_daily,
        name='Daily Overdue Task Check',
        task='projects.tasks.check_deadline_and_alert',
    )
    
    # Task 2: Weekly Report Generation
    PeriodicTask.objects.get_or_create(
        crontab=schedule_weekly,
        name='Weekly Report Generation',
        task='projects.tasks.generate_weekly_report',
    )
    
    print("Periodic tasks successfully initialized!")

if __name__ == '__main__':
    setup_periodic_tasks()
