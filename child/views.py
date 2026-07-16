from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from django.http import HttpResponse
from django.utils.translation import gettext as _
from django.conf import settings
import google.generativeai as genai

from .models import CustomUser, Vaccination, VaccinationBooking, Child, GrowthRecord

User = get_user_model()


def index(request):
    vaccination_records = Vaccination.objects.order_by("-created_at")
    context = {
        "vaccination_records": vaccination_records,
    }
    return render(request, "index.html", context)


def doctor_register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        city = request.POST.get("city", "")
        mobile_no = request.POST.get("mobile_no", "")

        if password != confirm_password:
            messages.error(request, _("Passwords do not match."))
            return redirect("register_doctor")

        if User.objects.filter(username=username).exists():
            messages.error(request, _("Username already exists."))
            return redirect("register_doctor")

        User.objects.create(
            username=username,
            email=email,
            role="doctor",
            city=city,
            mobile_no=mobile_no,
            password=make_password(password),
        )
        messages.success(request, _("Doctor registered successfully."))
        return redirect("login")

    return render(request, "register_doctor.html")


def patient_register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        city = request.POST.get("city", "")
        mobile_no = request.POST.get("mobile_no", "")

        if password != confirm_password:
            messages.error(request, _("Passwords do not match."))
            return redirect("register_patient")

        if User.objects.filter(username=username).exists():
            messages.error(request, _("Username already exists."))
            return redirect("register_patient")

        User.objects.create(
            username=username,
            email=email,
            role="patient",
            city=city,
            mobile_no=mobile_no,
            password=make_password(password),
        )
        messages.success(request, _("Patient registered successfully."))
        return redirect("login")

    return render(request, "register_patient.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.role == "admin":
                return redirect("admin_dashboard")
            elif user.role == "doctor":
                return redirect("doctor_dashboard")
            elif user.role == "patient":
                return redirect("patient_dashboard")
            else:
                messages.error(request, _("Invalid role."))
                return redirect("login")
        else:
            messages.error(request, _("Invalid credentials."))
            return redirect("login")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def admin_dashboard(request):
    if request.user.role != "admin":
        return render(request, "unauthorized.html")

    doctors = CustomUser.objects.filter(role="doctor")
    patients = CustomUser.objects.filter(role="patient")
    vaccinations = Vaccination.objects.all().order_by("-created_at")
    pending_bookings = VaccinationBooking.objects.filter(
        status="pending", assigned_doctor__isnull=True
    )
    all_bookings = VaccinationBooking.objects.all().order_by("-created_at")
    children = Child.objects.all().order_by("-created_at")

    if request.method == "POST":
        booking_id = request.POST.get("booking_id")
        doctor_id = request.POST.get("doctor_id")
        booking = get_object_or_404(VaccinationBooking, id=booking_id)
        doctor = get_object_or_404(CustomUser, id=doctor_id)
        booking.assigned_doctor = doctor
        booking.save()
        return redirect("admin_dashboard")

    context = {
        "pending_bookings": pending_bookings,
        "all_bookings": all_bookings,
        "total_doctors": doctors.count(),
        "total_patients": patients.count(),
        "total_children": children.count(),
        "doctors": doctors,
        "patients": patients,
        "vaccinations": vaccinations,
        "children": children,
    }
    return render(request, "admin_dashboard.html", context)


@login_required
def doctor_dashboard(request):
    if request.user.role != "doctor":
        return render(request, "unauthorized.html")

    patients = CustomUser.objects.filter(role="patient")
    assigned_bookings = VaccinationBooking.objects.filter(assigned_doctor=request.user)
    pending_bookings = assigned_bookings.filter(status="pending")
    approved_bookings = assigned_bookings.filter(status="approved")

    context = {
        "doctor": request.user,
        "patients": patients,
        "assigned_bookings": assigned_bookings,
        "pending_bookings": pending_bookings,
        "approved_bookings": approved_bookings,
    }
    return render(request, "doctor_dashboard.html", context)


genai.configure(api_key="AIzaSyCexAEgLZC0Qx_lccU429M5XC2nxjo4MhE")


def ask_gemini(question):
    try:
        model = genai.GenerativeModel("models/gemini-2.5-flash")
        response = model.generate_content(question)
        return response.text.strip()
    except Exception as e:
        return f"Error: Unable to get AI response. Please check your API key or try again later. ({str(e)})"



@login_required
def patient_dashboard(request):
    patient = request.user
    all_bookings = VaccinationBooking.objects.filter(patient=request.user).order_by(
        "-created_at"
    )
    pending_bookings = all_bookings.filter(status="pending")
    approved_bookings = all_bookings.filter(status="approved")
    children = Child.objects.filter(parent=request.user).order_by("-created_at")

    ai_response = None
    if request.method == "POST":
        question = request.POST.get("question", "")
        if question:
            ai_response = ask_gemini(question)

    context = {
        "bookings": all_bookings,
        "pending_bookings": pending_bookings,
        "approved_bookings": approved_bookings,
        "patient": patient,
        "children": children,
        "ai_response": ai_response,
    }
    return render(request, "patient_dashboard.html", context)


@login_required
def add_vaccination(request):
    if request.user.role != "admin":
        return render(request, "unauthorized.html")

    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")
        dosage = request.POST.get("dosage")
        Vaccination.objects.create(name=name, description=description, dosage=dosage)
        messages.success(request, _("Vaccination added successfully."))
        return redirect("list_vaccinations")

    return render(request, "add_vaccination.html")


@login_required
def list_vaccinations(request):
    if request.user.role != "admin":
        return render(request, "unauthorized.html")

    vaccinations = Vaccination.objects.all().order_by("-created_at")
    return render(request, "list_vaccinations.html", {"vaccinations": vaccinations})


@login_required
def edit_vaccination(request, vaccination_id):
    if request.user.role != "admin":
        return render(request, "unauthorized.html")

    vaccination = get_object_or_404(Vaccination, id=vaccination_id)

    if request.method == "POST":
        vaccination.name = request.POST.get("name")
        vaccination.description = request.POST.get("description")
        vaccination.dosage = request.POST.get("dosage")
        vaccination.save()
        messages.success(request, _("Vaccination updated successfully."))
        return redirect("list_vaccinations")

    return render(request, "edit_vaccination.html", {"vaccination": vaccination})


@login_required
def delete_vaccination(request, vaccination_id):
    if request.user.role != "admin":
        return render(request, "unauthorized.html")

    vaccination = get_object_or_404(Vaccination, id=vaccination_id)
    vaccination.delete()
    messages.success(request, _("Vaccination deleted successfully."))
    return redirect("list_vaccinations")


@login_required
def book_vaccination(request):
    vaccinations = Vaccination.objects.all()

    if request.method == "POST":
        vaccination_id = request.POST.get("vaccination_id")
        booking_date = request.POST.get("booking_date")
        child_age = request.POST.get("child_age", "")
        appointment_details = request.POST.get("appointment_details", "")
        polio_last_6_months = request.POST.get("polio_last_6_months") == "on"

        VaccinationBooking.objects.create(
            patient=request.user,
            vaccination_id=vaccination_id,
            booking_date=booking_date,
            child_age=child_age,
            appointment_details=appointment_details,
            polio_last_6_months=polio_last_6_months,
        )
        messages.success(
            request,
            _("Vaccination booked successfully! Your appointment is pending approval."),
        )
        return redirect("view_bookings")

    return render(request, "book_vaccination.html", {"vaccinations": vaccinations})


@login_required
def approve_booking(request, booking_id):
    booking = get_object_or_404(
        VaccinationBooking, id=booking_id, assigned_doctor=request.user
    )
    booking.status = "approved"
    booking.save()
    messages.success(request, _("Booking approved successfully."))
    return redirect("doctor_dashboard")


@login_required
def reject_booking(request, booking_id):
    booking = get_object_or_404(
        VaccinationBooking, id=booking_id, assigned_doctor=request.user
    )
    booking.status = "rejected"
    booking.save()
    messages.success(request, _("Booking rejected successfully."))
    return redirect("doctor_dashboard")


@login_required
def accept_booking(request, booking_id):
    booking = get_object_or_404(
        VaccinationBooking, id=booking_id, assigned_doctor=request.user
    )

    if booking.status == "pending":
        booking.status = "approved"
        booking.save()
        messages.success(request, _("Booking accepted successfully."))
    else:
        messages.warning(request, _("This booking is already processed."))

    return redirect("doctor_dashboard")


@login_required
def admin_book_vaccination(request):
    if request.user.role != "admin":
        return render(request, "unauthorized.html")

    patients = CustomUser.objects.filter(role="patient")
    vaccinations = Vaccination.objects.all()

    if request.method == "POST":
        patient_id = request.POST.get("patient_id")
        vaccination_id = request.POST.get("vaccination_id")
        booking_date = request.POST.get("booking_date")

        VaccinationBooking.objects.create(
            patient_id=patient_id,
            vaccination_id=vaccination_id,
            booking_date=booking_date,
        )
        messages.success(request, _("Vaccination booked successfully for patient!"))
        return redirect("admin_dashboard")

    return render(
        request,
        "admin_book_vaccination.html",
        {"patients": patients, "vaccinations": vaccinations},
    )


@login_required
def view_bookings(request):
    all_bookings = VaccinationBooking.objects.filter(patient=request.user).order_by(
        "-created_at"
    )
    pending_bookings = all_bookings.filter(status="pending")
    approved_bookings = all_bookings.filter(status="approved")
    completed_bookings = all_bookings.filter(status="completed")

    return render(
        request,
        "booking_history.html",
        {
            "bookings": all_bookings,
            "pending_bookings": pending_bookings,
            "approved_bookings": approved_bookings,
            "completed_bookings": completed_bookings,
            "patient": request.user,
        },
    )


@login_required
def ai_assistant(request):
    if request.user.role != "patient":
        return render(request, "unauthorized.html")

    ai_response = None
    if request.method == "POST":
        question = request.POST.get("question", "")
        if question:
            ai_response = ask_gemini(question)
            if ai_response.startswith("Error:"):
                messages.error(request, ai_response)
                ai_response = None

    return render(request, "ai_assistant.html", {"ai_response": ai_response})


def doctors_list(request):
    doctors = CustomUser.objects.filter(role="doctor").order_by("username")
    return render(request, "doctors_list.html", {"doctors": doctors})


# ==================== CHILD MANAGEMENT VIEWS ====================

@login_required
def child_list(request):
    if request.user.role == "patient":
        children = Child.objects.filter(parent=request.user).order_by("-created_at")
    elif request.user.role in ["admin", "doctor"]:
        children = Child.objects.all().order_by("-created_at")
    else:
        return render(request, "unauthorized.html")

    return render(request, "child_list.html", {"children": children})


@login_required
def child_add(request):
    if request.user.role != "patient":
        return render(request, "unauthorized.html")

    if request.method == "POST":
        name = request.POST.get("name")
        date_of_birth = request.POST.get("date_of_birth")
        gender = request.POST.get("gender")
        blood_group = request.POST.get("blood_group")

        Child.objects.create(
            name=name,
            date_of_birth=date_of_birth,
            gender=gender,
            blood_group=blood_group,
            parent=request.user,
        )
        messages.success(request, _("Child added successfully. Digital Health Card generated."))
        return redirect("child_list")

    return render(request, "child_add.html")


@login_required
def child_profile(request, child_id):
    if request.user.role == "patient":
        child = get_object_or_404(Child, id=child_id, parent=request.user)
    else:
        child = get_object_or_404(Child, id=child_id)

    growth_records = child.growth_records.all()
    bookings = VaccinationBooking.objects.filter(patient=child.parent).order_by("-created_at")

    context = {
        "child": child,
        "growth_records": growth_records,
        "bookings": bookings,
    }
    return render(request, "child_profile.html", context)


def child_profile_public(request, unique_id):
    child = get_object_or_404(Child, unique_id=unique_id)
    growth_records = child.growth_records.all()
    bookings = VaccinationBooking.objects.filter(patient=child.parent).order_by("-created_at")

    context = {
        "child": child,
        "growth_records": growth_records,
        "bookings": bookings,
    }
    return render(request, "child_profile_public.html", context)


@login_required
def child_edit(request, child_id):
    if request.user.role != "patient":
        return render(request, "unauthorized.html")

    child = get_object_or_404(Child, id=child_id, parent=request.user)

    if request.method == "POST":
        child.name = request.POST.get("name")
        child.date_of_birth = request.POST.get("date_of_birth")
        child.gender = request.POST.get("gender")
        child.blood_group = request.POST.get("blood_group")
        child.save()
        messages.success(request, _("Child profile updated successfully."))
        return redirect("child_profile", child_id=child.id)

    return render(request, "child_edit.html", {"child": child})


@login_required
def child_delete(request, child_id):
    if request.user.role != "patient":
        return render(request, "unauthorized.html")

    child = get_object_or_404(Child, id=child_id, parent=request.user)
    child.delete()
    messages.success(request, _("Child profile deleted successfully."))
    return redirect("child_list")


# ==================== GROWTH TRACKING VIEWS ====================

@login_required
def growth_add(request, child_id):
    if request.user.role == "patient":
        child = get_object_or_404(Child, id=child_id, parent=request.user)
    elif request.user.role in ["admin", "doctor"]:
        child = get_object_or_404(Child, id=child_id)
    else:
        return render(request, "unauthorized.html")

    if request.method == "POST":
        height_cm = request.POST.get("height_cm")
        weight_kg = request.POST.get("weight_kg")
        recorded_date = request.POST.get("recorded_date")
        notes = request.POST.get("notes", "")

        GrowthRecord.objects.create(
            child=child,
            height_cm=height_cm,
            weight_kg=weight_kg,
            recorded_date=recorded_date,
            notes=notes,
        )
        messages.success(request, _("Growth record added successfully."))
        return redirect("child_profile", child_id=child.id)

    return render(request, "growth_add.html", {"child": child})


@login_required
def growth_chart(request, child_id):
    if request.user.role == "patient":
        child = get_object_or_404(Child, id=child_id, parent=request.user)
    elif request.user.role in ["admin", "doctor"]:
        child = get_object_or_404(Child, id=child_id)
    else:
        return render(request, "unauthorized.html")

    growth_records = child.growth_records.all()
    dates = [gr.recorded_date.strftime("%Y-%m-%d") for gr in growth_records]
    heights = [float(gr.height_cm) for gr in growth_records]
    weights = [float(gr.weight_kg) for gr in growth_records]
    bmis = [gr.bmi for gr in growth_records if gr.bmi]

    context = {
        "child": child,
        "growth_records": growth_records,
        "dates": dates,
        "heights": heights,
        "weights": weights,
        "bmis": bmis,
    }
    return render(request, "growth_chart.html", context)
