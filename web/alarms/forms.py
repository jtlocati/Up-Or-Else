from django import forms
from alarms.models import Alarm
from web.config.settings import TIME_ZONE

#allow and implement rules on user-made alarm times
class AlarmForm(forms.ModelForm):
    class Meta:
        model = Alarm
        #visitors may only choose a new time slot
        fields = ["scheduledTime"]
        lables = {"scheduledTime": f"Wake Jet at ({TIME_ZONE})"}
        #Define alarm formatting 
        widgets  = {"scheduled_for": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),}
        