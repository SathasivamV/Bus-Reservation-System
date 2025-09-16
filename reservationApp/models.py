from django.db import models
from django.utils import timezone
from django.db.models import Sum

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=250)
    description = models.TextField()
    status = models.CharField(max_length=2, choices=(('1','Active'),('2','Inactive')), default='1')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Location(models.Model):
    location = models.CharField(max_length=250)
    status = models.CharField(max_length=2, choices=(('1','Active'),('2','Inactive')), default='1')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.location


class Bus(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, blank=True, null=True)
    bus_number = models.CharField(max_length=250)
    seats = models.IntegerField(default=0)
    status = models.CharField(max_length=2, choices=(('1','Active'),('2','Inactive')), default='1')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.bus_number


#class Schedule(models.Model):
    # code = models.CharField(max_length=100)
    # bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    # depart = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='depart_location')
    # destination = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='destination')
    # schedule = models.DateTimeField()
    # fare = models.FloatField()
    # status = models.CharField(max_length=2, choices=(('1','Active'), ('2','Cancelled')), default='1')
    # date_created = models.DateTimeField(default=timezone.now)
    # date_updated = models.DateTimeField(auto_now=True)

    # def __str__(self):
    #     return f"{self.code} - {self.bus.bus_number}"

    # def count_available(self):
    #     booked = Booking.objects.filter(schedule=self).aggregate(total=Sum('seats'))['total'] or 0
    #     return self.bus.seats - booked

# 
class Schedule(models.Model):
    code = models.CharField(max_length=100)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    depart = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='depart_location')
    destination = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='destination')
    schedule = models.DateTimeField()
    fare = models.FloatField()
    status = models.CharField(max_length=2, choices=(('1', 'Active'), ('2', 'Cancelled')), default='1')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.code} - {self.bus.bus_number}"

    def booked_seats(self):
        """
        Return a flat list of all booked seat numbers for this schedule.
        Assumes Booking.seats is stored as comma-separated values like "1,2,3".
        """
        bookings = Booking.objects.filter(schedule=self).values_list("seats", flat=True)
        booked = []
        for b in bookings:
            if b:
                booked.extend(b.split(","))   # split CSV seats into list
        return [int(seat) for seat in booked if seat.isdigit()]

    def available_seats(self):
        """
        Calculate how many seats are still available.
        """
        return int(self.bus.seats) - len(self.booked_seats())




class Booking(models.Model):
    code = models.CharField(max_length=100)
    name = models.CharField(max_length=250)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    seats = models.CharField(max_length=255)  # Use CharField to store "1,2,5"
    status = models.CharField(max_length=2, choices=(('1','Pending'), ('2','Paid')), default='1')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)
    email = models.EmailField(max_length=250, blank=True, null=True)  
    phone = models.CharField(max_length=20, blank=True, null=True) 
    #shyam added
    #schedule = models.ForeignKey("reservationApp.Schedule", on_delete=models.CASCADE)
#seats_count = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.code} - {self.name}"

    def total_payable(self):
        num_seats = len(self.seats.split(",")) if self.seats else 0
        return num_seats * self.schedule.fare

