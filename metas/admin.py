from django.contrib import admin
from .models import Area, Goal, CheckIn, Reminder, Review
admin.site.register([Area, Goal, CheckIn, Reminder, Review])
