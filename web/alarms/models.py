from django.db import models
from datetime import timedelta
from web.alarms.GlobalVars import ALARM_WINDOW_TIME
from django.core.exceptions import ValidationError
from django.utils import timezone

class Alarm(models.Model):
    
    #COLS

    #store alarm time
    scheduledTime = models.DateTimeField(db_index=True)
    #specify who set the alarm (False = Not Owners)
    AlarmRole = models.BooleanField(default=False)
    createdTime = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["scheduledTime"]

    def __str__(self):
        local_time = timezone.localtime(self.scheduledTime)
        return local_time.strftime("%Y-%m-%d %H:%M")

