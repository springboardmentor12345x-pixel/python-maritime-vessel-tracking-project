from django.db import models
from django.contrib.auth.models import User

class Vessel(models.Model):
    imo = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    last_lat = models.FloatField(null=True, blank=True)
    last_lon = models.FloatField(null=True, blank=True)
    last_reported = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.imo})"
