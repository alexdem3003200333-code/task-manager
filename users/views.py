from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect("task_list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("task_list")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("home")
