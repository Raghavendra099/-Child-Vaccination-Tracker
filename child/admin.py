from django.contrib import admin
from .models import CustomUser, Vaccination, VaccinationBooking, Child, GrowthRecord

admin.site.register(CustomUser)
admin.site.register(Vaccination)
admin.site.register(VaccinationBooking)
admin.site.register(Child)
admin.site.register(GrowthRecord)
