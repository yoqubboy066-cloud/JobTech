from django.contrib import admin
from .models import Skill, Company, Vacancy, Resume, Application

admin.site.register(Skill)
admin.site.register(Company)
admin.site.register(Vacancy)
admin.site.register(Resume)
admin.site.register(Application)

# Register your models here.
