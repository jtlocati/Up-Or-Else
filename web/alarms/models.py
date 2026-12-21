from django.db import models
from datetime import timedelta
from web.alarms.GlobalVars import ALARM_WINDOW_TIME
from django.core.exceptions import ValidationError
from django.utils import timezone
