from django.contrib import admin
from alarms.models import Alarm
# Register your models here.

#add alarm model to admin access
@admin.register(Alarm)
class AlarmAdmin(admin.ModelAdmin):
    list_display = ("scheduledTime", "AlarmRole", "createdTime")

    list_filter = ("AlarmRole",)

    fields = ("scheduledTime", )
    def save_model(self, request, obj, form, change):
        if not change:
            obj.AlarmRole = True
        else:
            pass
        super().save_model(request, obj, form, change)