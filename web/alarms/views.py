from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.utils import timezone
from alarms.forms import AlarmForm
from alarms.models import Alarm
# Create your views here.

def home(request):

    #Inital Visit
    if request.method == "GET":
        form = AlarmForm()
    #user has posted a time, we fill form then send, then render
    else:
        form = AlarmForm(request.POST)
        #chech if form is valid
        if form.is_valid():
            form.save()
            return redirect("/?booked=1")

    #render upcoming alarms:
    upcomingAlarms = Alarm.objects.filter(scheduledTime__gt=timezone.now())

    #add sucess case:
    JustBooked = False
    if request.GET.get("booked") == "1":
        JustBooked = True

    return render(
        request,
        "alarms/home.html",
        {
            "form": form,
            "upcoming_alarms": upcomingAlarms,
            "just_booked": JustBooked
        }
    )

#load upcoming alarms from DB
def upcoming_alarms(request):
    upcoming_alarm = Alarm.objects.filter(scheduledTime__gt=timezone.now())

    #build list
    alams = []
    for i in upcoming_alarm:
        timeTXT = i.scheduledTime.isoformat()
        alams.append(timeTXT)

    return JsonResponse({"alarms": alams})