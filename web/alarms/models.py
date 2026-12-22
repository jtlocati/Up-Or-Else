from django.db import models
from datetime import timedelta
from alarms.GlobalVars import ALARM_WINDOW_TIME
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

    #ensure alarm time is allowed
    def clean(self):
        if self.scheduledTime is None:
            return
        now = timezone.now()
        window = timedelta(minutes=ALARM_WINDOW_TIME)
        #Check if alarm time is current
        if self.scheduledTime <= now:
            raise ValidationError("Time has passed")

        #Ensure that all alarm windows are at least 40 min apart
        earlyConflict  = self.scheduledTime - window
        lateConflict = self.scheduledTime + window

        nearAlarm = Alarm.objects.filter(scheduledTime__gt=earlyConflict, scheduledTime__lt=lateConflict)

        for other_alarm in nearAlarm:
            if other_alarm.pk == self.pk:
                continue

            other_time_text = str(other_alarm)
            raise ValidationError(f"Alarm is too close to other alam period, First Alarm Period: {other_time_text}, Alarms must be 40min apart")

        