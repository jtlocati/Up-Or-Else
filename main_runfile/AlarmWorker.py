import json 
import os
import time
from datetime import datetime, timedelta,  timezone
import requests
from main_runfile.LightsCamAct import RunAlarm

URL = os.getenv("UPORELSE_FEED_URL")
PULL_TIMEOUT = 30 #seconds
GRACE_PERIOD = 5 #minutes

CACHE = "main_runfile/alarm_cache.json"
PAST = ""