from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('available-dates/', views.available_dates, name='available_dates'),
    path('available-times/', views.available_times, name='available_times'),
    path('book-appointment/', views.book_appointment, name='book_appointment'),
    path('doctor-profile/<int:doctor_id>/', views.doctor_profile_partial, name='doctor_profile'),
    path('generate-slots/', views.generate_time_slots, name='generate_time_slots'),
]
