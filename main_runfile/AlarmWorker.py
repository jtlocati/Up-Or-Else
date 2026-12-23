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

#gain list of alarms in %datetime from the website
def fetchAlarms(AlarmList, location, work):
    try:
        responce = requests.get(URL, timeout=10)
    except requests.RequestException as error:
        print(f"could not retreave data from website endpoint: {error}")
        return None

    if responce.status_code != 200:
        print(f"Unsucessfull web API acess attempt: {responce.status_code}")
        return None

    #extraction steps
    try:
        feed = responce.json()
        time_txt = feed.get("alarms", [])

        alarmTimes = []
        for i in time_txt:
            alarmTime = datetime.fromisoformat(i)
            alarmTimes.append(alarmTime)
    except (ValueError, AttributeError, TypeError) as error:
        print(f"Could not read website data: {error}")
        return None

    return alarmTimes

#save list of %datetime alarms to a specified file as text
def saveAlarms(AlarmList, location):
    time_txt = []
    for alarm in AlarmList:
        time_txt.append(alarm.isoformat())

    with open(location, "w") as file:
        json.dump(time_txt, file)

#load list of alarms from a specified file back into %datetime
def loadAlarms(location):
    if not os.path.exists(location):
        return []

    with open(location, "r") as file:
        time_txt = json.load(file)

    alarmTimes = []
    for i in time_txt:
        alarmTime = datetime.fromisoformat(i)
        alarmTimes.append(alarmTime)

    return alarmTimes

def dueAlarms(alarmTimes, spentTimes, now):

    for alarm in alarmTimes:
        if alarm <= now:
            HasArived = True
        else:
            HasArived = False

        if (now - alarm) <= timedelta(minutes=GRACE_PERIOD):
            NotYetArrived = True
        else:
            NotYetArrived = False

        if alarm in spentTimes:
            SpentTime = True
        else:
            SpentTime = False

        if HasArived and NotYetArrived and not SpentTime:
            return alarm

    return None

def main():
    print(f"Began scraping info @ {URL}")

    alarm_times = loadAlarms(CACHE)
    spent_alarms = loadAlarms(PAST)

    #tracks when we acess endpoint
    last_pool = None

    while True:
        #Fire if alarm is due
        DUEalarm = dueAlarms(alarm_times, spent_alarms, datetime.now(timezone.utc))
        if DUEalarm is not None:
            spent_alarms.append(DUEalarm)
            saveAlarms(spent_alarms, PAST)
            print(f"firing alarm: {DUEalarm}")
            RunAlarm(False)
            last_pool = None

        if last_pool is None or (datetime.now() - last_pool).total_seconds() >= PULL_TIMEOUT:
            ItsTime = True
        else:
            ItsTime = False

        if ItsTime:
            last_pool = datetime.now()
            fresh_times = fetchAlarms([], "", False)

            if fresh_times is not None:
                print(f"New times found!")
                alarm_times = fresh_times
                saveAlarms(fresh_times, CACHE)
                print("New times synced")
            else:
                print("No new times, trying again soon")
        time.sleep(1)

if __name__ == "__main__":
    main()