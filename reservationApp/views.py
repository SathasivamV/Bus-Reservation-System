from email import message
from unicodedata import category
from django.shortcuts import render,redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from btrs_django.settings import MEDIA_ROOT, MEDIA_URL
import json
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import HttpResponse
from reservationApp.forms import UserRegistration, UpdateProfile, UpdatePasswords, SaveCategory, SaveLocation, SaveBus, SaveSchedule, SaveBooking, PayBooked
from reservationApp.models import Booking, Category, Location, Bus, Schedule
from cryptography.fernet import Fernet
from django.conf import settings
import base64
from datetime import datetime
from django.db.models import Q


#shyam added
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404
from .models import Booking, Schedule
from .models import Schedule, Booking


#from twilio.rest import Client  # only if using Twilio for WhatsApp


context = {
    'page_title' : 'File Management System',
}
#login
def login_user(request):
    logout(request)
    resp = {"status":'failed','msg':''}
    username = ''
    password = ''
    if request.POST:
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                resp['status']='success'
            else:
                resp['msg'] = "Incorrect username or password"
        else:
            resp['msg'] = "Incorrect username or password"
    return HttpResponse(json.dumps(resp),content_type='application/json')

#Logout
def logoutuser(request):
    logout(request)
    return redirect('/')

# @login_required
def home(request):
    context['page_title'] = 'Home'
    context['buses'] = Bus.objects.count()
    context['categories'] = Category.objects.count()
    context['upcoming_trip'] = Schedule.objects.filter(status= 1, schedule__gt = datetime.today()).count()
    return render(request, 'home.html',context)

def registerUser(request):
    user = request.user
    if user.is_authenticated:
        return redirect('home-page')
    context['page_title'] = "Register User"
    if request.method == 'POST':
        data = request.POST
        form = UserRegistration(data)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            pwd = form.cleaned_data.get('password1')
            loginUser = authenticate(username= username, password = pwd)
            login(request, loginUser)
            return redirect('home-page')
        else:
            context['reg_form'] = form

    return render(request,'register.html',context)

@login_required
def update_profile(request):
    context['page_title'] = 'Update Profile'
    user = User.objects.get(id = request.user.id)
    if not request.method == 'POST':
        form = UpdateProfile(instance=user)
        context['form'] = form
        print(form)
    else:
        form = UpdateProfile(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile has been updated")
            return redirect("profile")
        else:
            context['form'] = form
            
    return render(request, 'manage_profile.html',context)


@login_required
def update_password(request):
    context['page_title'] = "Update Password"
    if request.method == 'POST':
        form = UpdatePasswords(user = request.user, data= request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,"Your Account Password has been updated successfully")
            update_session_auth_hash(request, form.user)
            return redirect("profile")
        else:
            context['form'] = form
    else:
        form = UpdatePasswords(request.POST)
        context['form'] = form
    return render(request,'update_password.html',context)


@login_required
def profile(request):
    context['page_title'] = 'Profile'
    return render(request, 'profile.html',context)


# Category
@login_required
def category_mgt(request):
    context['page_title'] = "Bus Categories"
    categories = Category.objects.all()
    context['categories'] = categories

    return render(request, 'category_mgt.html', context)

@login_required
def save_category(request):
    resp = {'status':'failed','msg':''}
    if request.method == 'POST':
        if (request.POST['id']).isnumeric():
            category = Category.objects.get(pk=request.POST['id'])
        else:
            category = None
        if category is None:
            form = SaveCategory(request.POST)
        else:
            form = SaveCategory(request.POST, instance= category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category has been saved successfully.')
            resp['status'] = 'success'
        else:
            for fields in form:
                for error in fields.errors:
                    resp['msg'] += str(error + "<br>")
    else:
        resp['msg'] = 'No data has been sent.'
    return HttpResponse(json.dumps(resp), content_type = 'application/json')

@login_required
def manage_category(request, pk=None):
    context['page_title'] = "Manage Category"
    if not pk is None:
        category = Category.objects.get(id = pk)
        context['category'] = category
    else:
        context['category'] = {}

    return render(request, 'manage_category.html', context)

@login_required
def delete_category(request):
    resp = {'status':'failed', 'msg':''}

    if request.method == 'POST':
        try:
            category = Category.objects.get(id = request.POST['id'])
            category.delete()
            messages.success(request, 'Category has been deleted successfully')
            resp['status'] = 'success'
        except Exception as err:
            resp['msg'] = 'Category has failed to delete'
            print(err)

    else:
        resp['msg'] = 'Category has failed to delete'
    
    return HttpResponse(json.dumps(resp), content_type="application/json")

# Location
@login_required
def location_mgt(request):
    context['page_title'] = "Locations"
    locations = Location.objects.all()
    context['locations'] = locations

    return render(request, 'location_mgt.html', context)

@login_required
def save_location(request):
    resp = {'status':'failed','msg':''}
    if request.method == 'POST':
        if (request.POST['id']).isnumeric():
            location = Location.objects.get(pk=request.POST['id'])
        else:
            location = None
        if location is None:
            form = SaveLocation(request.POST)
        else:
            form = SaveLocation(request.POST, instance= location)
        if form.is_valid():
            form.save()
            messages.success(request, 'Location has been saved successfully.')
            resp['status'] = 'success'
        else:
            for fields in form:
                for error in fields.errors:
                    resp['msg'] += str(error + "<br>")
    else:
        resp['msg'] = 'No data has been sent.'
    return HttpResponse(json.dumps(resp), content_type = 'application/json')

@login_required
def manage_location(request, pk=None):
    context['page_title'] = "Manage Location"
    if not pk is None:
        location = Location.objects.get(id = pk)
        context['location'] = location
    else:
        context['location'] = {}

    return render(request, 'manage_location.html', context)

@login_required
def delete_location(request):
    resp = {'status':'failed', 'msg':''}

    if request.method == 'POST':
        try:
            location = Location.objects.get(id = request.POST['id'])
            location.delete()
            messages.success(request, 'Location has been deleted successfully')
            resp['status'] = 'success'
        except Exception as err:
            resp['msg'] = 'location has failed to delete'
            print(err)

    else:
        resp['msg'] = 'location has failed to delete'
    
    return HttpResponse(json.dumps(resp), content_type="application/json")


# bus
@login_required
def bus_mgt(request):
    context['page_title'] = "Buses"
    buses = Bus.objects.all()
    context['buses'] = buses

    return render(request, 'bus_mgt.html', context)

@login_required
def save_bus(request):
    resp = {'status':'failed','msg':''}
    if request.method == 'POST':
        if (request.POST['id']).isnumeric():
            bus = Bus.objects.get(pk=request.POST['id'])
        else:
            bus = None
        if bus is None:
            form = SaveBus(request.POST)
        else:
            form = SaveBus(request.POST, instance= bus)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bus has been saved successfully.')
            resp['status'] = 'success'
        else:
            for fields in form:
                for error in fields.errors:
                    resp['msg'] += str(error + "<br>")
    else:
        resp['msg'] = 'No data has been sent.'
    return HttpResponse(json.dumps(resp), content_type = 'application/json')

@login_required
def manage_bus(request, pk=None):
    context['page_title'] = "Manage Bus"
    categories = Category.objects.filter(status = 1).all()
    context['categories'] = categories
    if not pk is None:
        bus = Bus.objects.get(id = pk)
        context['bus'] = bus
    else:
        context['bus'] = {}

    return render(request, 'manage_bus.html', context)

@login_required
def delete_bus(request):
    resp = {'status':'failed', 'msg':''}

    if request.method == 'POST':
        try:
            bus = Bus.objects.get(id = request.POST['id'])
            bus.delete()
            messages.success(request, 'Bus has been deleted successfully')
            resp['status'] = 'success'
        except Exception as err:
            resp['msg'] = 'bus has failed to delete'
            print(err)

    else:
        resp['msg'] = 'bus has failed to delete'
    
    return HttpResponse(json.dumps(resp), content_type="application/json")    


# schedule
@login_required
def schedule_mgt(request):
    context['page_title'] = "Trip Schedules"
    schedules = Schedule.objects.all()
    context['schedules'] = schedules

    return render(request, 'schedule_mgt.html', context)

@login_required
def save_schedule(request):
    resp = {'status':'failed','msg':''}
    if request.method == 'POST':
        if (request.POST['id']).isnumeric():
            schedule = Schedule.objects.get(pk=request.POST['id'])
        else:
            schedule = None
        if schedule is None:
            form = SaveSchedule(request.POST)
        else:
            form = SaveSchedule(request.POST, instance= schedule)
        if form.is_valid():
            form.save()
            messages.success(request, 'Schedule has been saved successfully.')
            resp['status'] = 'success'
        else:
            for fields in form:
                for error in fields.errors:
                    resp['msg'] += str(error + "<br>")
    else:
        resp['msg'] = 'No data has been sent.'
    return HttpResponse(json.dumps(resp), content_type = 'application/json')

@login_required
def manage_schedule(request, pk=None):
    context['page_title'] = "Manage Schedule"
    buses = Bus.objects.filter(status = 1).all()
    locations = Location.objects.filter(status = 1).all()
    context['buses'] = buses
    context['locations'] = locations
    if not pk is None:
        schedule = Schedule.objects.get(id = pk)
        context['schedule'] = schedule
    else:
        context['schedule'] = {}

    return render(request, 'manage_schedule.html', context)

@login_required
def delete_schedule(request):
    resp = {'status':'failed', 'msg':''}

    if request.method == 'POST':
        try:
            schedule = Schedule.objects.get(id = request.POST['id'])
            schedule.delete()
            messages.success(request, 'Schedule has been deleted successfully')
            resp['status'] = 'success'
        except Exception as err:
            resp['msg'] = 'schedule has failed to delete'
            print(err)

    else:
        resp['msg'] = 'Schedule has failed to delete'
    
    return HttpResponse(json.dumps(resp), content_type="application/json")  


# scheduled Trips
def scheduled_trips(request):
    if not request.method == 'POST':
        context['page_title'] = "Scheduled Trips"
        schedules = Schedule.objects.filter(status = 1, schedule__gt = datetime.now()).all()
        context['schedules'] = schedules
        context['is_searched'] = False
        context['data'] = {}
    else:
        context['page_title'] = "Search Result | Scheduled Trips"
        context['is_searched'] = True
        date = datetime.strptime(request.POST['date'],"%Y-%m-%d").date()
        year = date.strftime('%Y')
        month = date.strftime('%m')
        day = date.strftime('%d')
        depart = Location.objects.get(id = request.POST['depart'])
        destination = Location.objects.get(id = request.POST['destination'])
        schedules = Schedule.objects.filter(Q(status = 1) & Q(schedule__year = year) & Q(schedule__month = month) & Q(schedule__day = day) & Q(Q(depart = depart) | Q(destination = destination ))).all()
        context['schedules'] = schedules
        context['data'] = {'date':date,'depart':depart, 'destination': destination}

    return render(request, 'scheduled_trips.html', context)

def manage_booking(request, schedPK=None, pk=None):
    context['page_title'] = "Manage Booking"
    context['schedPK'] = schedPK
    if not schedPK is None:
        schedule = Schedule.objects.get(id = schedPK)
        context['schedule'] = schedule
    else:
        context['schedule'] = {}
    if not pk is None:
        book = Booking.objects.get(id = pk)
        context['book'] = book
    else:
        context['book'] = {}

    return render(request, 'manage_book.html', context)


def save_booking(request):
    resp = {'status': 'failed', 'msg': ''}

    if request.method == 'POST':
        if (request.POST['id']).isnumeric():
            booking = Booking.objects.get(pk=request.POST['id'])
        else:
            booking = None

        if booking is None:
            form = SaveBooking(request.POST)
        else:
            form = SaveBooking(request.POST, instance=booking)

        if form.is_valid():
            booking = form.save()   # ✅ this returns the saved booking instance

            if booking.id:  # New or updated
                if request.POST['id'].isnumeric():
                    messages.success(request, f'<b>{booking.code}</b> Booking updated successfully.')
                else:
                    messages.success(request, f'Booking saved successfully. Reference Code: <b>{booking.code}</b>', extra_tags='stay')

            # ✅ Send email confirmation
            try:
                send_booking_email(booking.email, booking)
            except Exception as e:
                print("Email sending failed:", e)

            resp['status'] = 'success'    

           
        else:
            for field in form:
                for error in field.errors:
                    resp['msg'] += str(error) + "<br>"
    else:
        resp['msg'] = 'No data has been sent.'

    # ✅ Always return a response
    return HttpResponse(json.dumps(resp), content_type="application/json")





def bookings(request):
    context['page_title'] = "Bookings"
    bookings = Booking.objects.all()
    context['bookings'] = bookings

    return render(request, 'bookings.html', context)


@login_required
def view_booking(request,pk=None):
    if pk is None:
        messages.error(request, "Unkown Booking ID")
        return redirect('booking-page')
    else:
        context['page_title'] = 'Vieww Booking'
        context['booking'] = Booking.objects.get(id = pk)
        return render(request, 'view_booked.html', context)


@login_required
def pay_booked(request):
    resp = {'status':'failed','msg':''}
    if not request.method == 'POST':
        resp['msg'] = "Unknown Booked ID"
    else:
        booking = Booking.objects.get(id= request.POST['id'])
        form = PayBooked(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            messages.success(request, f"<b>{booking.code}</b> has been paid successfully", extra_tags='stay')
            resp['status'] = 'success'
        else:
            for field in form:
                for error in field.errors:
                    resp['msg'] += str(error + "<br>")
    
    return HttpResponse(json.dumps(resp),content_type = 'application/json')

@login_required
def delete_booking(request):
    resp = {'status':'failed', 'msg':''}

    if request.method == 'POST':
        try:
            booking = Booking.objects.get(id = request.POST['id'])
            code = booking.code
            booking.delete()
            messages.success(request, f'[<b>{code}</b>] Booking has been deleted successfully')
            resp['status'] = 'success'
        except Exception as err:
            resp['msg'] = 'booking has failed to delete'
            print(err)

    else:
        resp['msg'] = 'booking has failed to delete'
    
    return HttpResponse(json.dumps(resp), content_type="application/json")  

def find_trip(request):
    context['page_title'] = 'Find Trip Schedule'
    context['locations'] = Location.objects.filter(status = 1).all
    today = datetime.today().strftime("%Y-%m-%d")
    context['today'] = today
    return render(request, 'find_trip.html', context)


#shyam added

# from django.core.mail import send_mail
# from django.conf import settings

# def send_booking_email(user_email, booking):
#     subject = "Bus Ticket Confirmation"
#     message = f"""
#     Hello {booking.name},

#     ✅ Your bus booking is confirmed!

#     🚌 Bus: {booking.schedule.bus.bus_number}
#     📍 Route: {booking.schedule.depart} → {booking.schedule.destination}
#     📅 Journey Date: {booking.schedule.schedule.strftime('%Y-%m-%d %H:%M')}
#     🎟 Seats: {booking.seats}
#     💰 Amount Paid: ₱{booking.total_payable()}

#     Reference Code: {booking.code}

#     Thank you for booking with us!
#     """
#     try:
#         send_mail(
#             subject,
#             message,
#             settings.DEFAULT_FROM_EMAIL,
#             [user_email],
#             fail_silently=False
#         )
#         print(f"✅ Email sent successfully to {user_email}")
#     except Exception as e:
#         print("❌ Email sending failed:", e)

from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from .models import Booking, Schedule


# ✅ Email sending function
def send_booking_email(user_email, booking):
    subject = "Bus Ticket Confirmation"
    message = f"""
    Hello {booking.name},

    ✅ Your bus booking is confirmed!

    🚌 Bus: {booking.schedule.bus.bus_number}
    📍 Route: {booking.schedule.depart} → {booking.schedule.destination}
    📅 Journey Date: {booking.schedule.schedule.strftime('%Y-%m-%d %H:%M')}
    🎟 Seats: {booking.seats}
    💰 Amount Paid: ₹{booking.total_payable()}

    Reference Code: {booking.code}

    Thank you for booking with us!
    """
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user_email],
            fail_silently=False
        )
        print(f"✅ Email sent successfully to {user_email}")
    except Exception as e:
        print("❌ Email sending failed:", e)



#shyam
def seat_selection(request, sid):
    schedule = get_object_or_404(Schedule, pk=sid)
    return render(request, "seat_selection.html", {"schedule": schedule})

#satha added
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
import json
from .models import Schedule, Booking
from .forms import SaveBooking

held_seats_store = {}

def hold_seat(request, schedule_id, seat_num):
    seats = held_seats_store.get(schedule_id, [])
    if seat_num in seats:
        return JsonResponse({"success": False, "message": "Already held"})
    seats.append(seat_num)
    held_seats_store[schedule_id] = seats
    return JsonResponse({"success": True})

def release_seat(request, schedule_id, seat_num):
    seats = held_seats_store.get(schedule_id, [])
    if seat_num in seats:
        seats.remove(seat_num)
        held_seats_store[schedule_id] = seats
    return JsonResponse({"success": True})

from django.shortcuts import render, get_object_or_404
from .models import Schedule, Booking

def seat_selection(request, schedule_id):
    schedule = get_object_or_404(Schedule, pk=schedule_id)

    # Fetch booked seats
    bookings = Booking.objects.filter(schedule=schedule).values_list("seats", flat=True)
    booked = []
    for b in bookings:
        if b:
            booked.extend(b.split(","))

    # Convert to integers (for consistency in JS)
    booked_seats = [int(seat) for seat in booked if seat.isdigit()]

    # 🚧 (Optional) Held seats – seats selected but not confirmed yet
    # For now, let's keep it empty. If you want session-based held seats,
    # we can store them in Redis or DB and fetch here.
    held_seats = []

    return render(request, "seat_selection.html", {
        "schedule": schedule,
        "booked_seats": booked_seats,
        "held_seats": held_seats,
    })


def manage_booking(request, schedule_id):
    seats = request.GET.get("seats", "")
    seat_list = seats.split(",") if seats else []

    schedule = get_object_or_404(Schedule, id=schedule_id)

    return render(request, "manage_book.html", {
        "schedule": schedule,
        "selected_seats": seat_list,
    })

from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from .models import Booking, Schedule

from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from .models import Booking, Schedule
# def save_booking(request):
#     if request.method == 'POST':
#         booking = None

#         # ✅ If editing an existing booking
#         if request.POST.get('id') and request.POST['id'].isnumeric():
#             try:
#                 booking = Booking.objects.get(pk=request.POST['id'])
#             except Booking.DoesNotExist:
#                 return JsonResponse({'status': 'error', 'msg': 'Booking not found'})

#         generated_code = "BK" + str(timezone.now().timestamp()).replace('.', '')

#         customer_name = request.POST.get('name')
#         customer_email = request.POST.get('email')
#         schedule_id = request.POST.get('schedule')

#         # ✅ Validate schedule
#         try:
#             schedule_instance = Schedule.objects.get(id=schedule_id)
#         except Schedule.DoesNotExist:
#             return JsonResponse({'status': 'error', 'msg': 'Invalid schedule'})

#         # ✅ Get selected seats
#         selected_seats = request.POST.getlist('selected_seats')  # ['1', '3', '5']
#         if not selected_seats:
#             return JsonResponse({'status': 'error', 'msg': 'No seats selected'})

#         seats_str = ",".join(selected_seats)  # "1,3,5"

#         # ✅ Check for already booked seats
#         existing_bookings = Booking.objects.filter(schedule=schedule_instance)
#         already_booked = []
#         for b in existing_bookings:
#             booked_seats = b.seats.split(",")
#             for seat in selected_seats:
#                 if seat in booked_seats:
#                     already_booked.append(seat)

#         if already_booked:
#             return JsonResponse({
#                 'status': 'error',
#                 'msg': f"Seats already booked: {', '.join(already_booked)}"
#             })

#         # ✅ Save booking (update or create)
#         if booking:  
#             booking.name = customer_name
#             booking.email = customer_email
#             booking.seats = seats_str
#             booking.schedule = schedule_instance
#             booking.save()
#         else:
#             booking = Booking.objects.create(
#                 code=generated_code,
#                 name=customer_name,
#                 schedule=schedule_instance,
#                 seats=seats_str,
#                 email=customer_email,
#             )


#         messages.success(request, f'Booking saved successfully. Reference: <b>{booking.id}</b>')
#         return JsonResponse({'status': 'success', 'booking_id': booking.id})
    
#     return JsonResponse({'status': 'error', 'msg': 'Invalid method'})


# ✅ Save booking + send email
def save_booking(request):
    if request.method == 'POST':
        booking = None

        # ✅ If editing an existing booking
        if request.POST.get('id') and request.POST['id'].isnumeric():
            try:
                booking = Booking.objects.get(pk=request.POST['id'])
            except Booking.DoesNotExist:
                return JsonResponse({'status': 'error', 'msg': 'Booking not found'})

        generated_code = "BK" + str(timezone.now().timestamp()).replace('.', '')

        customer_name = request.POST.get('name')
        customer_email = request.POST.get('email')
        schedule_id = request.POST.get('schedule')

        # ✅ Validate schedule
        try:
            schedule_instance = Schedule.objects.get(id=schedule_id)
        except Schedule.DoesNotExist:
            return JsonResponse({'status': 'error', 'msg': 'Invalid schedule'})

        # ✅ Get selected seats
        selected_seats = request.POST.getlist('selected_seats')  # ['1', '3', '5']
        if not selected_seats:
            return JsonResponse({'status': 'error', 'msg': 'No seats selected'})

        seats_str = ",".join(selected_seats)  # "1,3,5"

        # ✅ Check for already booked seats
        existing_bookings = Booking.objects.filter(schedule=schedule_instance)
        already_booked = []
        for b in existing_bookings:
            booked_seats = b.seats.split(",")
            for seat in selected_seats:
                if seat in booked_seats:
                    already_booked.append(seat)

        if already_booked:
            return JsonResponse({
                'status': 'error',
                'msg': f"Seats already booked: {', '.join(already_booked)}"
            })

        # ✅ Save booking (update or create)
        if booking:  
            booking.name = customer_name
            booking.email = customer_email
            booking.seats = seats_str
            booking.schedule = schedule_instance
            booking.save()
        else:
            booking = Booking.objects.create(
                code=generated_code,
                name=customer_name,
                schedule=schedule_instance,
                seats=seats_str,
                email=customer_email,
            )

        # ✅ Send confirmation email after booking is saved
        if booking.email:
            send_booking_email(booking.email, booking)

        messages.success(request, f'Booking saved successfully. Reference: <b>{booking.id}</b>')
        return JsonResponse({'status': 'success', 'booking_id': booking.id})
    
    return JsonResponse({'status': 'error', 'msg': 'Invalid method'})