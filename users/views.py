from django.contrib.auth import login
from django.shortcuts import render, redirect
from .forms import RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect("jobs:list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("jobs:list")
    else:
        form = RegisterForm()

    return render(request, "users/register.html", {"form": form})