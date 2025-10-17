from django.shortcuts import render
from decimal import Decimal,InvalidOperation
from django.http import HttpResponse
from django.contrib.auth import authenticate,login
from .models import Car
from .models import Van,VanBooking
from .models import Bike,BikeBooking
from .models import CarBooking
from .models import PendingCar
from .models import PendingBike
from .models import PendingVan
from django.shortcuts import render, get_object_or_404
from django.core.files.storage import FileSystemStorage
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Car
import re
from io import BytesIO
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth, TruncWeek, TruncHour
from datetime import timedelta
from .models import CarBooking
import calendar
from django.shortcuts import render
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth, TruncWeek
from datetime import timedelta
import calendar
from .models import BikeBooking  # Ensure the correct model is used
from .models import Car,UpdatedCar,UpdatedBike, UpdatedVan
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import logging
logger = logging.getLogger(__name__)


# Create your views here.
def index(request):
    return render(request,'index.html')

def about(request):
    return render(request,'about.html')

def pricing(request):
    return render(request,'pricing.html')

def car(request):
    cars = Car.objects.all()
    return render(request, 'car.html', {'cars': cars})
    # return render(request,'car.html')

def bike(request):
    # Fetch all bike objects from the database
    bikes = Bike.objects.all()
    # Pass the bikes to the template
    return render(request, 'bike.html', {'bikes': bikes}) 

def van(request):
    # Fetch all van objects from the database
    vans = Van.objects.all()
    return render(request, 'van.html', {'vans': vans})

def contact(request):
    return render(request,'contact.html')

def loginn(request):
    if request.method == "POST":
        # Get username and password from the POST request
        username = request.POST['username']
        password = request.POST['password']
        
        # Authenticate the user
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # If authentication is successful, log the user in
            login(request, user)
            return redirect('dash')  # Redirect to the dashboard or any other page
        else:
            # If authentication fails, add an error message and redirect back to login page
            messages.error(request, "Invalid username or password. Please try again.")
            return redirect('login')  # Make sure this matches the name of your login URL

    # If not a POST request, simply render the login page
    return render(request, 'login.html')

def register(request):
    if request.method == 'POST':
        # Get form data
        name = request.POST['name']
        username = request.POST['username']
        #phone_number = request.POST['number']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']

        # Validation
        if password != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('register')
        
        # Create user
        user = User.objects.create(
            first_name=name,
            username=username,
            email=email,
            password=make_password(password)
        )
        user.save()

        messages.success(request, "Your account has been created successfully!")
        return redirect('login')  # Redirect to login page or any other page

    return render(request, 'register.html')

def dash(request):
    return render(request,'dashboard.html')

def book1(request,car_id):
    car = Car.objects.get(id=car_id)
    return render(request,'bookingform1.html',{'car': car})

def book2(request, bike_id):
    bike = Bike.objects.get(id=bike_id)
    return render(request, 'bookingform2.html', {'bike': bike})

def book3(request, van_id):
    van = Van.objects.get(id=van_id)
    return render(request, 'bookingform3.html', {'van': van})

def book_car(request, car_id):
    car = get_object_or_404(Car, id=car_id)

    if request.method == 'POST':
        # Get form data
        customer_name = request.POST.get('customer_name')
        pickup_date = request.POST.get('pickup_date')
        return_date = request.POST.get('return_date')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        proof_image = request.FILES.get('proof_image')

        # Validate phone number (must be exactly 10 digits)
        if not re.match(r'^\d{10}$', phone):
            messages.error(request, "❌ Phone number must be exactly 10 digits.")
            return redirect('carerror_page')

        # Convert dates
        try:
            pickup_date = datetime.strptime(pickup_date, "%Y-%m-%d").date()
            return_date = datetime.strptime(return_date, "%Y-%m-%d").date()
        except ValueError:
            messages.error(request, "❌ Invalid date format.")
            return redirect('carerror_page')

        # Check for booking conflicts
        existing_booking = CarBooking.objects.filter(
            car=car, pickup_date__lt=return_date, return_date__gt=pickup_date
        ).exists()

        if existing_booking:
            messages.error(request, "❌ This car is already booked.")
            return redirect('carerror_page')

        # Calculate total days and amount
        num_days = (return_date - pickup_date).days
        total_amount = num_days * car.price_per_day

        # Save the booking
        booking = CarBooking(
            customer_name=customer_name,
            car=car,
            pickup_date=pickup_date,
            return_date=return_date,
            email=email,
            phone=phone,
            proof_image=proof_image,
            total_amount=total_amount
        )
        booking.save()

        logger.info(f"✅ Booking ID Generated: {booking.id}")

        # Pass `booking_id` to `bill.html`
        return render(request, "bill.html", {
            "customer_name": customer_name,
            "phone": phone,
            "email": email,
            "car_name": car.name,
            "pickup_date": pickup_date,
            "return_date": return_date,
            "num_days": num_days,
            "total_amount": total_amount,
            "booking_id": booking.id  # Ensure booking_id is passed
        })

    return render(request, 'bookingform1.html', {'car': car})


def booking_success(request):
    return render(request, 'booking_success.html')

def dealer_loginn(request):
    if request.method == "POST":
        # Get username and password from the POST request
        username = request.POST['username']
        password = request.POST['password']
        
        # Authenticate the user
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # If authentication is successful, log the user in
            login(request, user)
            return redirect('dealdash')  # Redirect to the dashboard or any other page
        else:
            # If authentication fails, add an error message and redirect back to login page
            messages.error(request, "Invalid username or password. Please try again.")
            return redirect('dealer_login')  # Make sure this matches the name of your login URL

    # If not a POST request, simply render the login page
    return render(request,'dealerlogin.html')

def dealer_register(request):
    if request.method == 'POST':
        # Get form data
        name = request.POST['name']
        username = request.POST['username']
        #phone_number = request.POST['number']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']

        # Validation
        if password != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('dealer_register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('dealer_register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('dealer_register')
        
        # Create user
        user = User.objects.create(
            first_name=name,
            username=username,
            email=email,
            password=make_password(password)
        )
        user.save()

        messages.success(request, "Your account has been created successfully!")
        return redirect('dealer_login')  # Redirect to login page or any other page
    return render(request,'dealerregister.html')

def dealer_dash(request):
    if request.method == 'POST':
        # Get form data
        name = request.POST.get('name')
        category = request.POST.get('category')
        price_per_day = request.POST.get('price_per_day')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        # Validate that all required fields are filled
        if not name or not category or not price_per_day or not description or not image:
            messages.error(request, "All fields are required.")
            return render(request, 'dealercarrentform.html')

        try:
            # Save the vehicle as pending in the database
            pending_car = PendingCar(
                name=name,
                category=category,
                price_per_day=price_per_day,
                image=image,
                description=description,
            )
            pending_car.save()

            # messages.success(request, "Vehicle submitted successfully, awaiting admin approval.")
            return redirect('successcar')  # Redirect to a success page or wherever needed

        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return render(request, 'dealerdashboard.html')

    return render(request, 'dealercarrentform.html')


def successcar(request):
    return render(request, 'successcar.html')

def successbike(request):
    return render(request, 'successbike.html')

def successvan(request):
    return render(request, 'successvan.html')

def dealdash(request):
    cars = Car.objects.all()  # Ensure Car model is imported
    return render(request, 'dealdash.html', {'cars': cars})

def admindash(request):
    # Get all pending cars and bikes
    pending_cars = PendingCar.objects.all()
    pending_bikes = PendingBike.objects.all()
    pending_vans = PendingVan.objects.all()
    pending_updates = UpdatedCar.objects.filter(status='Pending')
    pending_bikeupdate = UpdatedBike.objects.filter(status='Pending')
    pending_vanupdate = UpdatedVan.objects.filter(status='Pending')


    # Pass both pending cars and bikes to the template
    return render(request, 'admindash.html', {'pending_cars': pending_cars, 'pending_bikes': pending_bikes, 'pending_vans': pending_vans, 'pending_updates': pending_updates, 'pending_bikeupdate': pending_bikeupdate, 'pending_vanupdate': pending_vanupdate})

def approve_vehicle(request, car_id):
    try:
        # Get the pending vehicle by ID
        pending_car = PendingCar.objects.get(id=car_id)

        # Create the actual Car object and transfer data from PendingCar
        car = Car(
            name=pending_car.name,
            category=pending_car.category,
            price_per_day=pending_car.price_per_day,
            image=pending_car.image,  # Assuming the image is handled correctly
            description=pending_car.description
        )
        car.save()  # Save the approved vehicle to the Car table

        # Delete the pending vehicle from the PendingCar table
        pending_car.delete()

        # Success message
        messages.success(request, "Vehicle approved and added to the system.")
    except PendingCar.DoesNotExist:
        # If the vehicle doesn't exist in PendingCar, show an error message
        messages.error(request, "Vehicle not found.")
    
    # Redirect to the admin dashboard after handling success or failure
    return redirect('admindash')

def reject_vehicle(request, car_id):
    try:
        # Attempt to get the pending car by its ID
        pending_car = PendingCar.objects.get(id=car_id)
        
        # Delete the rejected pending car
        pending_car.delete()
        
        # Display a success message
        messages.success(request, "Vehicle rejected successfully.")
    except PendingCar.DoesNotExist:
        # If the car does not exist, display an error message
        messages.error(request, "Vehicle not found.")
    
    # Redirect to the admin dashboard, not the login page
    return redirect('admindash')

def adminlogin(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Authenticate the user
        user = authenticate(request, username=username, password=password)

        # Check if user is authenticated and is an admin
        if user is not None:
            if user.is_superuser:
                login(request, user)  # Log the user in if admin
                return redirect("admindash")  # Redirect to the admin dashboard
            else:
                messages.error(request, "You do not have admin privileges")
                return redirect("admin_login")  # Redirect back to login if not an admin
        else:
            messages.error(request, "Invalid username or password")
            return redirect("admin_login")  # Redirect back to login if authentication fails

    # If the request is not POST, render the login page
    return render(request, "adminlogin.html")

def booking_bikeerror(request):
    error_messages = messages.get_messages(request)
    return render(request, 'bikeerror.html', {'error_messages': error_messages})

def booking_carerror(request):
    error_messages = messages.get_messages(request)
    return render(request, 'carerror.html', {'error_messages': error_messages})

def booking_vanerror(request):
    error_messages = messages.get_messages(request)
    return render(request, 'vanerror.html', {'error_messages': error_messages})

def dealer_bike(request):
    if request.method == 'POST':
        # Get form data
        name = request.POST.get('name')
        category = request.POST.get('category')
        price_per_day = request.POST.get('price_per_day')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        # Validate that all required fields are filled
        if not name or not category or not price_per_day or not description or not image:
            messages.error(request, "All fields are required.")
            return render(request, 'dealerbikerentform.html')

        # Validate that price_per_day is a valid decimal value
        try:
            price_per_day = Decimal(price_per_day)
        except (ValueError, InvalidOperation):
            messages.error(request, "Invalid price value. Please enter a valid number.")
            return render(request, 'dealerbikerentform.html')

        try:
            # Save the vehicle as pending in the database
            pending_bike = PendingBike(
                name=name,
                category=category,
                price_per_day=price_per_day,
                image=image,
                description=description,
            )
            pending_bike.save()

            # messages.success(request, "Vehicle submitted successfully, awaiting admin approval.")
            return redirect('successbike')  # Redirect to a success page or wherever needed

        except Exception as e:
            # Catch any exception and show an error message
            messages.error(request, f"An error occurred: {str(e)}")
            return render(request, 'dealerbikerentform.html')

    # If not POST request, simply render the form
    return render(request, 'dealerbikerentform.html')

def approve_bike(request, bike_id):
    try:
        # Get the pending bike by ID
        pending_bike = get_object_or_404(PendingBike, id=bike_id)

        # Create the actual Bike object
        bike = Bike(
            name=pending_bike.name,
            category=pending_bike.category,
            price_per_day=pending_bike.price_per_day,
            image=pending_bike.image,
            description=pending_bike.description
        )
        bike.save()  # Save the bike to the Bike table

        # Delete the pending bike from PendingBike table
        pending_bike.delete()

        messages.success(request, "Bike approved and added to the system.")
    except PendingBike.DoesNotExist:
        messages.error(request, "Bike not found.")
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")

    # Redirect to the admin dashboard after handling success or failure
    return redirect('admindash')

def reject_bike(request, bike_id):
    try:
        # Get the pending bike by ID
        pending_bike = get_object_or_404(PendingBike, id=bike_id)

        # Delete the rejected pending bike
        pending_bike.delete()

        # Add success message
        messages.success(request, "Bike rejected.")
    except PendingBike.DoesNotExist:
        # If bike does not exist, show an error message
        messages.error(request, "Bike not found.")
    
    # Redirect to the admin dashboard
    return redirect('admindash')

def book_bike(request, bike_id):
    bike = get_object_or_404(Bike, id=bike_id)

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        pickup_date = request.POST.get('pickup_date')
        return_date = request.POST.get('return_date')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        proof_image = request.FILES.get('proof_image')

        if not re.match(r'^\d{10}$', phone):
            messages.error(request, "❌ Phone number must be exactly 10 digits.")
            return redirect('bikeerror_page')

        try:
            pickup_date = datetime.strptime(pickup_date, "%Y-%m-%d").date()
            return_date = datetime.strptime(return_date, "%Y-%m-%d").date()
        except ValueError:
            messages.error(request, "❌ Invalid date format.")
            return redirect('bikeerror_page')

        existing_booking = BikeBooking.objects.filter(
            bike=bike, pickup_date__lt=return_date, return_date__gt=pickup_date
        ).exists()

        if existing_booking:
            messages.error(request, "❌ This bike is already booked.")
            return redirect('bikeerror_page')

        num_days = (return_date - pickup_date).days
        total_amount = num_days * bike.price_per_day

        booking = BikeBooking(
            customer_name=customer_name,
            bike=bike,
            pickup_date=pickup_date,
            return_date=return_date,
            email=email,
            phone=phone,
            proof_image=proof_image,
            total_amount=total_amount
        )
        booking.save()
        logger.info(f"✅ Bike Booking ID Generated: {booking.id}")

        return render(request, "billbike.html", {
            "customer_name": customer_name,
            "phone": phone,
            "email": email,
            "bike_name": bike.name,
            "pickup_date": pickup_date,
            "return_date": return_date,
            "num_days": num_days,
            "total_amount": total_amount,
            "booking_id": booking.id
        })
    
    return render(request, 'bookingform2.html', {'bike': bike})


def generate_report(request):
    """
    Generate and display the monthly report based on the user's selected month.
    """
    selected_month = request.GET.get('month')  # Expecting format "YYYY-MM"
    
    if not selected_month:
        return render(request, "report.html", {"error": "Please select a month."})

    try:
        year, month = map(int, selected_month.split('-'))
        start_date = datetime(year, month, 1)
        last_day = calendar.monthrange(year, month)[1]
        end_date = datetime(year, month, last_day)
        
        # Convert month to word format (e.g., "March 2025")
        formatted_month = start_date.strftime('%B %Y')

    except ValueError:
        return render(request, "report.html", {"error": "Invalid month format."})

    # Query database for bookings in the selected month
    bookings = CarBooking.objects.filter(
        pickup_date__range=[start_date, end_date]
    )

    # Aggregate total bookings and revenue
    report_data = bookings.aggregate(
        total_bookings=Count('id'),
        total_revenue=Sum('total_amount')
    )

    # Prepare the final data to send to the template
    data = {
        'selected_month': formatted_month,  # Pass formatted month name
        'total_bookings': report_data['total_bookings'] or 0,
        'total_revenue': report_data['total_revenue'] or 0.00,
        'bookings': bookings,  # List of all bookings in that month
    }

    return render(request, "report.html", data)

def car_report(request):
    return render(request, 'carreport.html')

def bike_report(request):
    return render(request, 'bikereport.html')

def van_report(request):
    return render(request, 'vanreport.html')

def generatereport_bike(request):
    """
    Generate and display the bike booking report based on the user's selected month.
    """
    selected_month = request.GET.get('month')  # Expecting format "YYYY-MM"
    
    if not selected_month:
        return render(request, "reportbike.html", {"error": "Please select a month."})

    try:
        year, month = map(int, selected_month.split('-'))
        start_date = datetime(year, month, 1)
        last_day = calendar.monthrange(year, month)[1]
        end_date = datetime(year, month, last_day)

        # Convert month to word format (e.g., "March 2025")
        formatted_month = start_date.strftime('%B %Y')

    except ValueError:
        return render(request, "reportbike.html", {"error": "Invalid month format."})

    # Query database for bookings in the selected month
    bookings = BikeBooking.objects.filter(
        pickup_date__range=[start_date, end_date]
    )

    # Aggregate total bookings and revenue
    report_data = bookings.aggregate(
        total_bookings=Count('id'),
        total_revenue=Sum('total_amount')
    )

    # Prepare the final data to send to the template
    data = {
        'selected_month': formatted_month,  # Pass formatted month name
        'total_bookings': report_data['total_bookings'] or 0,
        'total_revenue': report_data['total_revenue'] or 0.00,
        'bookings': bookings,  # List of all bookings in that month
    }

    return render(request, "reportbike.html", data)

def payment_success_page(request):
    payment_id = request.GET.get("payment_id", "N/A")
    booking_id = request.GET.get("booking_id")

    if not booking_id:
        logger.error("❌ Booking ID not received in request!")
        return render(request, "payment_success.html", {
            "payment_id": payment_id,
            "error": "Booking ID missing"
        })

    try:
        booking_id = int(booking_id)
    except ValueError:
        logger.error(f"❌ Invalid booking_id: {booking_id}")
        return render(request, "payment_success.html", {
            "payment_id": payment_id,
            "error": "Invalid Booking ID"
        })

    # Ensure correct booking model is selected
    booking = None
    vehicle_type = None
    
    try:
        # Attempt to fetch from each model
        car_booking = CarBooking.objects.filter(id=booking_id).first()
        bike_booking = BikeBooking.objects.filter(id=booking_id).first()
        van_booking = VanBooking.objects.filter(id=booking_id).first()

        if car_booking:
            booking = car_booking
            vehicle_type = "Car"
        elif bike_booking:
            booking = bike_booking
            vehicle_type = "Bike"
        elif van_booking:
            booking = van_booking
            vehicle_type = "Van"

        if not booking:
            logger.error(f"❌ No booking found for ID: {booking_id}")
            return render(request, "payment_success.html", {
                "payment_id": payment_id,
                "error": "No booking found with this ID"
            })

    except Exception as e:
        logger.error(f"❌ Error retrieving booking for ID {booking_id}: {str(e)}")
        return render(request, "payment_success.html", {
            "payment_id": payment_id,
            "error": "Error retrieving booking details."
        })

    # Fetch vehicle name dynamically
    vehicle_attr = vehicle_type.lower()  # 'car', 'bike', or 'van'
    vehicle_obj = getattr(booking, vehicle_attr, None)
    
    # Ensure that the correct vehicle is used
    if not vehicle_obj:
        logger.error(f"⚠️ Booking ID {booking_id} has no associated {vehicle_type}.")
    vehicle_name = getattr(vehicle_obj, 'name', f"Unknown {vehicle_type}")

    # Debugging logs
    logger.info(f"📨 Preparing to send email for {vehicle_type} Booking ID: {booking_id}")
    logger.info(f"📨 Booking Email: {booking.email}")

    # Validate email before sending
    if not booking.email or not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", booking.email):
        logger.error(f"❌ Invalid email for {vehicle_type} Booking ID {booking_id}: {booking.email}")
        return render(request, "payment_success.html", {
            "payment_id": payment_id,
            "error": "Invalid or missing email address for this booking."
        })

    subject = f"Booking Confirmation - Your {vehicle_type} Rental"
    message = f"""
    Dear {booking.customer_name},

    Your {vehicle_type.lower()} booking has been confirmed. Here are your details:

    Name: {booking.customer_name}
    Phone: {booking.phone}
    Email: {booking.email}
    Vehicle Name: {vehicle_name}
    Pick-up Date: {booking.pickup_date}
    Return Date: {booking.return_date}
    Total Amount: Rs.{booking.total_amount}

    Payment ID: {payment_id}

    Thank you for choosing our service!

    Best regards,
    CaterEase Team
    """

    # Debug SMTP Settings
    logger.info(f"📤 DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")

    try:
        result = send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [booking.email],
            fail_silently=False,  # Change to True if needed
        )
        if result:
            logger.info(f"✅ Email sent successfully to {booking.email}")
        else:
            logger.error(f"❌ Email send function did not return success for {vehicle_type} booking {booking_id}")

    except Exception as e:
        logger.error(f"❌ Email sending failed for {vehicle_type} booking {booking_id}. Error: {str(e)}")

    return render(request, "payment_success.html", {
        "payment_id": payment_id,
        "booking_id": booking.id,
        "booking": booking,
        "vehicle_type": vehicle_type
    })

def report(request):
    return render(request,'report.html')

def book_van(request, van_id):
    van = get_object_or_404(Van, id=van_id)

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        pickup_date = request.POST.get('pickup_date')
        return_date = request.POST.get('return_date')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        proof_image = request.FILES.get('proof_image')

        # Validate phone number
        if not re.match(r'^\d{10}$', phone):
            messages.error(request, "❌ Phone number must be exactly 10 digits.")
            return redirect('vanerror_page')

        # Convert and validate dates
        try:
            pickup_date = datetime.strptime(pickup_date, "%Y-%m-%d").date()
            return_date = datetime.strptime(return_date, "%Y-%m-%d").date()
        except ValueError:
            messages.error(request, "❌ Invalid date format.")
            return redirect('vanerror_page')

        if pickup_date < datetime.now().date():
            messages.error(request, "❌ Pickup date cannot be in the past.")
            return redirect('vanerror_page')

        if return_date <= pickup_date:
            messages.error(request, "❌ Return date must be after the pickup date.")
            return redirect('vanerror_page')

        # Check for booking conflicts
        existing_booking = VanBooking.objects.filter(
            van=van, pickup_date__lt=return_date, return_date__gt=pickup_date
        ).exists()

        if existing_booking:
            messages.error(request, "❌ This van is already booked.")
            return redirect('vanerror_page')

        # Calculate total cost
        num_days = (return_date - pickup_date).days
        total_amount = num_days * van.price_per_day

        # Save booking
        booking = VanBooking(
            customer_name=customer_name,
            van=van,
            pickup_date=pickup_date,
            return_date=return_date,
            email=email,
            phone=phone,
            proof_image=proof_image,
            total_amount=total_amount
        )
        booking.save()

        logger.info(f"✅ Van Booking ID Generated: {booking.id}")

        # Pass `booking_id` to `vanbill.html`
        return render(request, "vanbill.html", {
            "customer_name": customer_name,
            "phone": phone,
            "email": email,
            "van_name": van.name,
            "pickup_date": pickup_date,
            "return_date": return_date,
            "num_days": num_days,
            "total_amount": total_amount,
            "booking_id": booking.id
        })

    return render(request, 'bookingform_van.html', {'van': van})

def approve_van(request, van_id):
    try:
        # Get the pending van by ID
        pending_van = get_object_or_404(PendingVan, id=van_id)

        # Create the actual Van object and transfer data from PendingVan
        van = Van(
            name=pending_van.name,
            category=pending_van.category,
            price_per_day=pending_van.price_per_day,
            image=pending_van.image,  # Assuming the image is handled correctly
            description=pending_van.description
        )
        van.save()  # Save the approved van to the Van table

        # Delete the pending van from the PendingVan table
        pending_van.delete()

        # Success message
        messages.success(request, "✅ Van approved and added to the system.")
    except PendingVan.DoesNotExist:
        # If the van doesn't exist in PendingVan, show an error message
        messages.error(request, "❌ Van not found.")
    
    # Redirect to the admin dashboard after handling success or failure
    return redirect('admindash')

def reject_van(request, van_id):
    try:
        # Get the pending van by ID
        pending_van = get_object_or_404(PendingVan, id=van_id)

        # Delete the rejected pending van
        pending_van.delete()

        # Add success message
        messages.success(request, "✅ Van rejected.")
    except PendingVan.DoesNotExist:
        # If the van does not exist, show an error message
        messages.error(request, "❌ Van not found.")
    
    # Redirect to the admin dashboard
    return redirect('admindash')

def dealer_van(request):
    if request.method == 'POST':
        # Get form data
        name = request.POST.get('name')
        price_per_day = request.POST.get('price_per_day')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        # Validate that all required fields are filled
        if not name or not price_per_day or not description or not image:
            messages.error(request, "❌ All fields are required.")
            return render(request, 'dealervanrentform.html')

        # Validate that price_per_day is a valid decimal value
        try:
            price_per_day = Decimal(price_per_day)
        except (ValueError, InvalidOperation):
            messages.error(request, "❌ Invalid price value. Please enter a valid number.")
            return render(request, 'dealervanrentform.html')

        try:
            # Save the van as pending in the database
            pending_van = PendingVan(
                name=name,
                price_per_day=price_per_day,
                image=image,
                description=description,
            )
            pending_van.save()

            # Redirect to a success page
            return redirect('successvan')  

        except Exception as e:
            # Catch any exception and show an error message
            messages.error(request, f"❌ An error occurred: {str(e)}")
            return render(request, 'dealervanrentform.html')

    # If not POST request, simply render the form
    return render(request, 'dealervanrentform.html')

def generatereport_van(request):
    """
    Generate and display the van booking report based on the user's selected month.
    """
    selected_month = request.GET.get('month')  # Expecting format "YYYY-MM"
    
    if not selected_month:
        return render(request, "reportvan.html", {"error": "❌ Please select a month."})

    try:
        year, month = map(int, selected_month.split('-'))
        start_date = datetime(year, month, 1)
        last_day = calendar.monthrange(year, month)[1]
        end_date = datetime(year, month, last_day)

        # Convert month to word format (e.g., "March 2025")
        formatted_month = start_date.strftime('%B %Y')

    except ValueError:
        return render(request, "reportvan.html", {"error": "❌ Invalid month format."})

    # Query database for bookings in the selected month
    bookings = VanBooking.objects.filter(
        pickup_date__range=[start_date, end_date]
    )

    # Aggregate total bookings and revenue
    report_data = bookings.aggregate(
        total_bookings=Count('id'),
        total_revenue=Sum('total_amount')
    )

    # Prepare the final data to send to the template
    data = {
        'selected_month': formatted_month,  # Pass formatted month name
        'total_bookings': report_data['total_bookings'] or 0,
        'total_revenue': report_data['total_revenue'] or 0.00,
        'bookings': bookings,  # List of all bookings in that month
    }

    return render(request, "reportvan.html", data)

def edit_car(request, car_id):
    cars = Car.objects.all()
    car = get_object_or_404(Car, id=car_id)

    if request.method == 'POST':
        car_id_from_form = request.POST.get('car_id')
        car = get_object_or_404(Car, id=car_id_from_form)

        # Check if a pending update already exists
        updated_car, created = UpdatedCar.objects.get_or_create(car=car)

        updated_car.category = request.POST.get('category', updated_car.category)
        updated_car.price_per_day = request.POST.get('price_per_day', updated_car.price_per_day)
        updated_car.description = request.POST.get('description', updated_car.description)

        if 'image' in request.FILES:
            updated_car.image = request.FILES['image']

        updated_car.save()
        messages.success(request, 'Car update submitted for approval.')
        return redirect('car_update_success')

    return render(request, 'editcar.html', {'car': car, 'cars': cars})

from django.http import JsonResponse
def get_car_details(request, car_id):
    try:
        car = Car.objects.get(id=car_id)
        data = {
            'category': car.category,
            'price_per_day': car.price_per_day,
            'description': car.description,
            'image_url': car.image.url if car.image else None,
        }
        return JsonResponse(data)
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Car not found'}, status=404)

def editvehicle(request):
    cars = Car.objects.all()
    bikes = Bike.objects.all()
    vans = Van.objects.all()
    
    # Pass the first car, first bike, and first van by default if they exist
    car = cars.first() if cars.exists() else None
    bike = bikes.first() if bikes.exists() else None
    van = vans.first() if vans.exists() else None

    return render(request, 'editvehicle.html', {'cars': cars, 'car': car, 'bikes': bikes, 'bike': bike, 'vans': vans, 'van': van})

def approve_updatecar(request, update_id):
    update = get_object_or_404(UpdatedCar, id=update_id)

    # Update the actual Car object
    car = update.car
    car.category = update.category
    car.price_per_day = update.price_per_day
    car.description = update.description
    if update.image:
        car.image = update.image

    car.save()
    update.delete()  # Remove the update after applying it

    messages.success(request, 'Car update approved and applied successfully.')
    return redirect('admindash')

def reject_updatecar(request, update_id):
    try:
        # Get the car update using the provided ID
        updated_car = get_object_or_404(UpdatedCar, id=update_id)
        print(f"Car found: {updated_car}")

        # Delete the rejected car update
        updated_car.delete()

        # Add success message
        messages.success(request, 'Car update request rejected and removed.')
        print("Car update successfully rejected and deleted.")
    except UpdatedCar.DoesNotExist:
        print("Car update not found.")
        messages.error(request, "Car update not found.")
    except Exception as e:
        print(f"Error rejecting car update: {e}")
        messages.error(request, 'An error occurred while rejecting the car update.')

    # Redirect to the admin dashboard
    return redirect('admindash')

def edit_bike(request, bike_id):
    bikes = Bike.objects.all()
    bike = get_object_or_404(Bike, id=bike_id)

    if request.method == 'POST':
        bike_id_from_form = request.POST.get('bike_id')
        bike = get_object_or_404(Bike, id=bike_id_from_form)

        # Provide defaults to avoid IntegrityError
        updated_bike, created = UpdatedBike.objects.get_or_create(
            bike=bike,
            defaults={
                'category': bike.category,
                'price_per_day': bike.price_per_day,
                'description': bike.description,
            }
        )

        updated_bike.category = request.POST.get('category', updated_bike.category)
        updated_bike.price_per_day = request.POST.get('price_per_day', updated_bike.price_per_day)
        updated_bike.description = request.POST.get('description', updated_bike.description)

        if 'image' in request.FILES:
            updated_bike.image = request.FILES['image']

        updated_bike.save()
        messages.success(request, 'Bike update submitted for approval.')
        return redirect('bike_update_success')

    return render(request, 'editbike.html', {'bike': bike, 'bikes': bikes})

def approve_updatebike(request, update_id):
    update = get_object_or_404(UpdatedBike, id=update_id)

    # Update the actual Bike object
    bike = update.bike
    bike.category = update.category
    bike.price_per_day = update.price_per_day
    bike.description = update.description
    if update.image:
        bike.image = update.image

    bike.save()
    update.delete()  # Remove the update after applying it

    messages.success(request, 'Bike update approved and applied successfully.')
    return redirect('admindash')

def reject_updatebike(request, update_id):
    try:
        # Get the bike update using the provided ID
        updated_bike = get_object_or_404(UpdatedBike, id=update_id)
        print(f"Bike found: {updated_bike}")

        # Delete the rejected bike update
        updated_bike.delete()

        # Add success message
        messages.success(request, 'Bike update request rejected and removed.')
        print("Bike update successfully rejected and deleted.")
    except UpdatedBike.DoesNotExist:
        print("Bike update not found.")
        messages.error(request, "Bike update not found.")
    except Exception as e:
        print(f"Error rejecting bike update: {e}")
        messages.error(request, 'An error occurred while rejecting the bike update.')

    # Redirect to the admin dashboard
    return redirect('admindash')

def get_bike_details(request, bike_id):
    try:
        bike = Bike.objects.get(id=bike_id)
        data = {
            'category': bike.category,
            'price_per_day': bike.price_per_day,
            'description': bike.description,
            'image_url': bike.image.url if bike.image else None,
        }
        return JsonResponse(data)
    except Bike.DoesNotExist:
        return JsonResponse({'error': 'Bike not found'}, status=404)

def edit_van(request, van_id):
    vans = Van.objects.all()
    van = get_object_or_404(Van, id=van_id)

    if request.method == 'POST':
        van_id_from_form = request.POST.get('van_id')
        van = get_object_or_404(Van, id=van_id_from_form)

        # Provide defaults to avoid IntegrityError
        updated_van, created = UpdatedVan.objects.get_or_create(
            van=van,
            defaults={
                'category': van.category,
                'price_per_day': van.price_per_day,
                'description': van.description,
            }
        )

        updated_van.category = request.POST.get('category', updated_van.category)
        updated_van.price_per_day = request.POST.get('price_per_day', updated_van.price_per_day)
        updated_van.description = request.POST.get('description', updated_van.description)

        if 'image' in request.FILES:
            updated_van.image = request.FILES['image']

        updated_van.save()
        messages.success(request, 'Van update submitted for approval.')
        return redirect('van_update_success')

    return render(request, 'editvan.html', {'van': van, 'vans': vans})

def approve_updatevan(request, update_id):
    update = get_object_or_404(UpdatedVan, id=update_id)

    # Update the actual Van object
    van = update.van
    van.category = update.category
    van.price_per_day = update.price_per_day
    van.description = update.description
    if update.image:
        van.image = update.image

    van.save()
    update.delete()  # Remove the update after applying it

    messages.success(request, 'Van update approved and applied successfully.')
    return redirect('admindash')

def reject_updatevan(request, update_id):
    try:
        # Get the van update using the provided ID
        updated_van = get_object_or_404(UpdatedVan, id=update_id)
        print(f"Van found: {updated_van}")

        # Delete the rejected van update
        updated_van.delete()

        # Add success message
        messages.success(request, 'Van update request rejected and removed.')
        print("Van update successfully rejected and deleted.")
    except UpdatedVan.DoesNotExist:
        print("Van update not found.")
        messages.error(request, "Van update not found.")
    except Exception as e:
        print(f"Error rejecting van update: {e}")
        messages.error(request, 'An error occurred while rejecting the van update.')

    # Redirect to the admin dashboard
    return redirect('admindash')

def get_van_details(request, van_id):
    try:
        van = Van.objects.get(id=van_id)
        data = {
            'category': van.category,
            'price_per_day': van.price_per_day,
            'description': van.description,
            'image_url': van.image.url if van.image else None,
        }
        return JsonResponse(data)
    except Van.DoesNotExist:
        return JsonResponse({'error': 'Van not found'}, status=404)
    
def car_update_success(request):
    return render(request, 'successupdatecar.html')

def bike_update_success(request):
    return render(request, 'successupdatebike.html')

def van_update_success(request):
    return render(request, 'successupdatevan.html')