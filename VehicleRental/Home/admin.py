from django.contrib import admin

# Register your models here.
from .models import Car
from .models import CarBooking
from .models import PendingCar
from .models import Bike
from .models import Van
from .models import VanBooking
from .models import PendingBike
from .models import PendingVan
from .models import BikeBooking
from .models import UpdatedCar
from .models import UpdatedBike
from .models import UpdatedVan
# Register your models here.
admin.site.register(Car)
admin.site.register(CarBooking)
admin.site.register(PendingCar)
admin.site.register(Bike)
admin.site.register(PendingBike)
admin.site.register(BikeBooking)
admin.site.register(Van)
admin.site.register(VanBooking)
admin.site.register(PendingVan)
admin.site.register(UpdatedCar)
admin.site.register(UpdatedBike)
admin.site.register(UpdatedVan)