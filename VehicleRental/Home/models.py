from django.db import models

# Create your models here.
class PendingCar(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='cars/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Car(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='car_images/')
    description = models.TextField()
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Approved', 'Approved')], default='Pending')


    def __str__(self):
        return self.name


class CarBooking(models.Model):
    customer_name = models.CharField(max_length=255)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    pickup_date = models.DateField()
    return_date = models.DateField()
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    proof_image = models.ImageField(upload_to='proof_images/', blank=True, null=True)  # Image field for proof
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Add this field

    def __str__(self):
        return f"Booking for {self.customer_name} on {self.car.name}"
    
class Bike(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='bike_images/')
    description = models.TextField()
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Approved', 'Approved')], default='Pending')

    def __str__(self):
        return self.name

class PendingBike(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='bikes/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name   

class BikeBooking(models.Model):
    customer_name = models.CharField(max_length=255)
    bike = models.ForeignKey(Bike, on_delete=models.CASCADE)  # Change from 'car' to 'bike'
    pickup_date = models.DateField()
    return_date = models.DateField()
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    proof_image = models.ImageField(upload_to='proof_images/', blank=True, null=True)  # Image field for proof
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Add this field

    def __str__(self):
        return f"Booking for {self.customer_name} on {self.bike.name}"

class Van(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100, default="Standard")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='van_images/')
    description = models.TextField()
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Approved', 'Approved')], default='Pending')

    def __str__(self):
        return self.name
    
class VanBooking(models.Model):
    customer_name = models.CharField(max_length=255)
    van = models.ForeignKey(Van, on_delete=models.CASCADE)  # Changed from 'Bike' to 'Van'
    pickup_date = models.DateField()
    return_date = models.DateField()
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    proof_image = models.ImageField(upload_to='proof_images/', blank=True, null=True)  # Image field for proof
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Total cost field

    def __str__(self):
        return f"{self.customer_name} - {self.van.name} ({self.pickup_date} to {self.return_date})"

class PendingVan(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, default="Standard")  #
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='vans/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
class UpdatedCar(models.Model):
    car = models.OneToOneField(Car, on_delete=models.CASCADE, related_name='updated_car')
    category = models.CharField(max_length=100)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    description = models.TextField()
    image = models.ImageField(upload_to='updated_car_images/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')], default='Pending')

class UpdatedBike(models.Model):
    bike = models.OneToOneField(Bike, on_delete=models.CASCADE, related_name='updated_bike')
    category = models.CharField(max_length=100)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    description = models.TextField()
    image = models.ImageField(upload_to='updated_bike_images/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20, 
        choices=[('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')], 
        default='Pending'
    )

class UpdatedVan(models.Model):
    van = models.OneToOneField(Van, on_delete=models.CASCADE, related_name='updated_van')
    category = models.CharField(max_length=100)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    description = models.TextField()
    image = models.ImageField(upload_to='updated_van_images/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20, 
        choices=[('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')], 
        default='Pending'
    )
