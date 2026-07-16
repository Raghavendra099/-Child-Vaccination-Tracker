import uuid
import qrcode
import os
from io import BytesIO
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.files import File
from django.conf import settings


class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("doctor", "Doctor"),
        ("patient", "Patient"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="patient")
    city = models.CharField(max_length=100, blank=True, null=True)
    mobile_no = models.CharField(max_length=15, blank=True, null=True)

    def is_admin(self):
        return self.role == "admin"

    def is_doctor(self):
        return self.role == "doctor"

    def is_patient(self):
        return self.role == "patient"


class Vaccination(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    dosage = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class VaccinationBooking(models.Model):
    patient = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    vaccination = models.ForeignKey(Vaccination, on_delete=models.CASCADE)
    booking_date = models.DateField()
    assigned_doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_bookings",
    )

    child_age = models.CharField(max_length=20, blank=True, null=True)
    appointment_details = models.TextField(blank=True, null=True)
    polio_last_6_months = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("approved", "Approved"),
            ("completed", "Completed"),
            ("rejected", "Rejected"),
        ],
        default="pending",
    )
    created_at = models.DateTimeField(auto_now_add=True)


class Child(models.Model):
    GENDER_CHOICES = (
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
    )

    unique_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default="male")
    blood_group = models.CharField(max_length=5, blank=True, null=True)
    parent = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="children",
        limit_choices_to={"role": "patient"},
    )
    qr_code = models.ImageField(upload_to="qr_codes/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.unique_id})"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new or not self.qr_code:
            self.generate_qr_code()
            super().save(update_fields=["qr_code"])

    def generate_qr_code(self):
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(str(self.unique_id))
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        file_name = f"child_{self.unique_id}.png"
        self.qr_code.save(file_name, File(buffer), save=False)
        buffer.close()

    def get_profile_url(self):
        from django.urls import reverse
        return reverse("child_profile_public", args=[str(self.unique_id)])


class GrowthRecord(models.Model):
    child = models.ForeignKey(
        Child, on_delete=models.CASCADE, related_name="growth_records"
    )
    height_cm = models.DecimalField(max_digits=5, decimal_places=2)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    recorded_date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_date"]

    def __str__(self):
        return f"{self.child.name} - {self.recorded_date}"

    @property
    def bmi(self):
        if self.height_cm and self.weight_kg:
            height_m = float(self.height_cm) / 100
            return round(float(self.weight_kg) / (height_m * height_m), 2)
        return None
