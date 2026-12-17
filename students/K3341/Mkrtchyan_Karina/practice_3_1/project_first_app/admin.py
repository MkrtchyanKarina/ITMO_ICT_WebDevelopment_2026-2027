from django.contrib import admin

from .models import Car, CarOwner, DriverLicense, Ownership

admin.site.register([Car, CarOwner, DriverLicense, Ownership])
