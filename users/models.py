from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db import models



class User(AbstractUser):
    class Role(models.TextChoices):
        JOB_SEEKER="job_seeker","Ish qidiruvchi"
        EMPLOYER="employer","Ish beruvchi"

    role=models.CharField(max_length=20,choices=Role.choices,default=Role.JOB_SEEKER)
    phone=models.CharField(max_length=20,blank=True,)

    def __str__(self):
        return self.username
# Create your models here.
