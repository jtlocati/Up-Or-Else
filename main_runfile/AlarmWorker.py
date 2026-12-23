import json 
import os
import time
from datetime import datetime, timedelta,  timezone
import requests
from main_runfile.LightsCamAct import RunAlarm

URL = os.getenv("UPORELSE_FEED_URL")

print(URL)