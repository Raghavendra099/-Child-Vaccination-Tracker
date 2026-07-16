from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("register/doctor/", views.doctor_register_view, name="register_doctor"),
    path("register/patient/", views.patient_register_view, name="register_patient"),
    path("login/", views.login_view, name="login"),
    path("dashboard/doctor/", views.doctor_dashboard, name="doctor_dashboard"),
    path("dashboard/patient/", views.patient_dashboard, name="patient_dashboard"),
    path("logout/", views.logout_view, name="logout"),
    path("admin_dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path(
        "admin/book-vaccination/",
        views.admin_book_vaccination,
        name="admin_book_vaccination",
    ),
    path("add-vaccination/", views.add_vaccination, name="add_vaccination"),
    path("vaccinations/", views.list_vaccinations, name="list_vaccinations"),
    path(
        "vaccination/edit/<int:vaccination_id>/",
        views.edit_vaccination,
        name="edit_vaccination",
    ),
    path(
        "vaccination/delete/<int:vaccination_id>/",
        views.delete_vaccination,
        name="delete_vaccination",
    ),
    path("book/", views.book_vaccination, name="book_vaccination"),
    path(
        "booking/<int:booking_id>/approve/",
        views.approve_booking,
        name="approve_booking",
    ),
    path(
        "booking/<int:booking_id>/reject/", views.reject_booking, name="reject_booking"
    ),
    path(
        "doctor/accept/<int:booking_id>/", views.accept_booking, name="accept_booking"
    ),
    path("my-bookings/", views.view_bookings, name="view_bookings"),
    path("ai-assistant/", views.ai_assistant, name="ai_assistant"),
    path("doctors/", views.doctors_list, name="doctors_list"),
    # Child management
    path("children/", views.child_list, name="child_list"),
    path("children/add/", views.child_add, name="child_add"),
    path("children/<int:child_id>/", views.child_profile, name="child_profile"),
    path("children/<int:child_id>/edit/", views.child_edit, name="child_edit"),
    path("children/<int:child_id>/delete/", views.child_delete, name="child_delete"),
    path(
        "children/<int:child_id>/growth/add/",
        views.growth_add,
        name="growth_add",
    ),
    path(
        "children/<int:child_id>/growth/chart/",
        views.growth_chart,
        name="growth_chart",
    ),
    # Public QR scan profile
    path(
        "health-card/<uuid:unique_id>/",
        views.child_profile_public,
        name="child_profile_public",
    ),
]
