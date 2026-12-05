from django import forms
from .models import Application, Company, Resume, Vacancy


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ("name", "description", "city", "website")
        labels = {
            "name": "Kompaniya nomi",
            "description": "Kompaniya haqida",
            "city": "Shahar",
            "website": "Veb-sayt",
        }
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class VacancyForm(forms.ModelForm):
    class Meta:
        model = Vacancy
        fields = (
            "title",
            "description",
            "requirements",
            "city",
            "salary_min",
            "salary_max",
            "skills",
            "is_active",
        )
        labels = {
            "title": "Lavozim nomi",
            "description": "Tavsif",
            "requirements": "Talablar",
            "city": "Shahar",
            "salary_min": "Maosh (dan), so'm",
            "salary_max": "Maosh (gacha), so'm",
            "skills": "Ko'nikmalar",
            "is_active": "Vakansiya faol (saytda ko'rinadi)",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "requirements": forms.Textarea(attrs={"rows": 4}),
            "skills": forms.CheckboxSelectMultiple,
        }

    def clean(self):
        data = super().clean()
        smin = data.get("salary_min")
        smax = data.get("salary_max")
        if smin and smax and smin > smax:
            raise forms.ValidationError(
                "Minimal maosh maksimal maoshdan katta bo'lmasligi kerak."
            )
        return data


class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ("title", "about", "city", "experience_years", "skills", "is_public")
        labels = {
            "title": "Mutaxassislik (masalan: Python dasturchi)",
            "about": "O'zim haqimda",
            "city": "Shahar",
            "experience_years": "Tajriba (yil)",
            "skills": "Ko'nikmalar",
            "is_public": "Rezyume ochiq (ish beruvchilar ko'ra oladi)",
        }
        widgets = {
            "about": forms.Textarea(attrs={"rows": 5}),
            "skills": forms.CheckboxSelectMultiple,
        }


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ("cover_letter",)
        labels = {"cover_letter": "Qisqa xat (ixtiyoriy)"}
        widgets = {"cover_letter": forms.Textarea(attrs={"rows": 4})}