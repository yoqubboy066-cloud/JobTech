from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from users.models import User

from .forms import ApplicationForm, CompanyForm, ResumeForm, VacancyForm
from .models import Application, Company, Resume, Vacancy


def role_required(role, message):
    """Faqat kirgan va roli mos foydalanuvchilar uchun."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.role != role:
                messages.error(request, message)
                return redirect("jobs:list")
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


employer_required = role_required(
    User.Role.EMPLOYER, "Bu sahifa faqat ish beruvchilar uchun."
)
seeker_required = role_required(
    User.Role.JOB_SEEKER, "Bu sahifa faqat ish qidiruvchilar uchun."
)




def vacancy_list(request):
    vacancies = Vacancy.objects.filter(is_active=True).select_related("company")
    return render(request, "jobs/vacancy_list.html", {"vacancies": vacancies})


def vacancy_detail(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk, is_active=True)
    context = {"vacancy": vacancy}

    user = request.user
    if user.is_authenticated and user.role == User.Role.JOB_SEEKER:
        context["has_resume"] = Resume.objects.filter(user=user).exists()
        context["already_applied"] = Application.objects.filter(
            vacancy=vacancy, applicant=user
        ).exists()
        context["form"] = ApplicationForm()

    return render(request, "jobs/vacancy_detail.html", context)




@employer_required
def company_edit(request):
    company = Company.objects.filter(owner=request.user).first()

    if request.method == "POST":
        form = CompanyForm(request.POST, instance=company)
        if form.is_valid():
            company = form.save(commit=False)
            company.owner = request.user
            company.save()
            messages.success(request, "Kompaniya profili saqlandi.")
            return redirect("jobs:my_vacancies")
    else:
        form = CompanyForm(instance=company)

    return render(
        request, "jobs/form.html", {"form": form, "page_title": "Kompaniya profili"}
    )


@employer_required
def my_vacancies(request):
    company = Company.objects.filter(owner=request.user).first()
    vacancies = Vacancy.objects.filter(company__owner=request.user).annotate(
        app_count=Count("applications")
    )
    return render(
        request,
        "jobs/my_vacancies.html",
        {"company": company, "vacancies": vacancies},
    )


@employer_required
def vacancy_create(request):
    company = Company.objects.filter(owner=request.user).first()
    if company is None:
        messages.info(
            request, "Vakansiya joylashdan oldin kompaniya profilini to'ldiring."
        )
        return redirect("jobs:company_edit")

    if request.method == "POST":
        form = VacancyForm(request.POST)
        if form.is_valid():
            vacancy = form.save(commit=False)
            vacancy.company = company
            vacancy.save()
            form.save_m2m()
            messages.success(request, "Vakansiya joylandi.")
            return redirect("jobs:my_vacancies")
    else:
        form = VacancyForm()

    return render(
        request, "jobs/form.html", {"form": form, "page_title": "Yangi vakansiya"}
    )


@employer_required
def vacancy_edit(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk, company__owner=request.user)

    if request.method == "POST":
        form = VacancyForm(request.POST, instance=vacancy)
        if form.is_valid():
            form.save()
            messages.success(request, "O'zgarishlar saqlandi.")
            return redirect("jobs:my_vacancies")
    else:
        form = VacancyForm(instance=vacancy)

    return render(
        request,
        "jobs/form.html",
        {"form": form, "page_title": "Vakansiyani tahrirlash"},
    )


@employer_required
def vacancy_applications(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk, company__owner=request.user)
    applications = vacancy.applications.select_related(
        "applicant", "applicant__resume"
    ).order_by("-created_at")
    return render(
        request,
        "jobs/vacancy_applications.html",
        {
            "vacancy": vacancy,
            "applications": applications,
            "statuses": Application.Status.choices,
        },
    )


@employer_required
@require_POST
def application_status(request, pk):
    application = get_object_or_404(
        Application, pk=pk, vacancy__company__owner=request.user
    )
    status = request.POST.get("status")
    if status in Application.Status.values:
        application.status = status
        application.save(update_fields=["status"])
        messages.success(request, "Holat yangilandi.")
    return redirect("jobs:vacancy_applications", pk=application.vacancy_id)


@seeker_required
def resume_edit(request):
    resume = Resume.objects.filter(user=request.user).first()

    if request.method == "POST":
        form = ResumeForm(request.POST, instance=resume)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            form.save_m2m()
            messages.success(request, "Rezyume saqlandi.")
            return redirect("jobs:list")
    else:
        form = ResumeForm(instance=resume)

    return render(request, "jobs/form.html", {"form": form, "page_title": "Mening rezyumem"})


@seeker_required
@require_POST
def vacancy_apply(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk, is_active=True)

    if not Resume.objects.filter(user=request.user).exists():
        messages.info(request, "Ariza topshirishdan oldin rezyume yarating.")
        return redirect("jobs:resume_edit")

    form = ApplicationForm(request.POST)
    if form.is_valid():
        _, created = Application.objects.get_or_create(
            vacancy=vacancy,
            applicant=request.user,
            defaults={"cover_letter": form.cleaned_data["cover_letter"]},
        )
        if created:
            messages.success(request, "Arizangiz yuborildi.")
        else:
            messages.info(request, "Siz bu vakansiyaga allaqachon ariza topshirgansiz.")

    return redirect("jobs:detail", pk=pk)


@seeker_required
def my_applications(request):
    applications = Application.objects.filter(applicant=request.user).select_related(
        "vacancy", "vacancy__company"
    ).order_by("-created_at")
    return render(
        request, "jobs/my_applications.html", {"applications": applications}
    )