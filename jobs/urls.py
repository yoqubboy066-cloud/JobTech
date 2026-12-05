from django.urls import path
from . import views

app_name = "jobs"

urlpatterns = [
    path("", views.vacancy_list, name="list"),
    path("vacancies/<int:pk>/", views.vacancy_detail, name="detail"),
    path("vacancies/<int:pk>/apply/", views.vacancy_apply, name="vacancy_apply"),

    # Ish beruvchi
    path("vacancies/new/", views.vacancy_create, name="vacancy_create"),
    path("vacancies/<int:pk>/edit/", views.vacancy_edit, name="vacancy_edit"),
    path("vacancies/<int:pk>/applications/", views.vacancy_applications, name="vacancy_applications"),
    path("applications/<int:pk>/status/", views.application_status, name="application_status"),
    path("my/vacancies/", views.my_vacancies, name="my_vacancies"),
    path("company/", views.company_edit, name="company_edit"),

    # Ish qidiruvchi
    path("resume/", views.resume_edit, name="resume_edit"),
    path("my/applications/", views.my_applications, name="my_applications"),
]