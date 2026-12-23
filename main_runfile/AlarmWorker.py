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
PAST = "main_runfile/alarm_past.json"

#gain list of alarms in %datetime
def fetchAlarms():
    try:
        responce = requests.get(URL, timeout=10)
    except requests.RequestException as error:
        print(f"could not retreave data from website endpoint: {error}")
        return None

    if responce.status_code != 200:
        print(f"Unsucessfull web API acess attempt: {responce.status_code}")
        return None

    #extraction steps
    feed = responce.json()
    time_txt = feed.get("alarms", [])

    alarmTimes = []
    for i in time_txt:
        alarmTime = datetime.fromisoformat(i)
        alarmTimes.append(alarmTime)

    return alarmTimes


def saveTimes(alarms, location):
    time_text = []
    for alarm in alarms:
        time_text.append(alarm.isoformat())

    with open(location, "w") as file:
        json.dump(time_text, file)

