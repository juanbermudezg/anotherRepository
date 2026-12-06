from datetime import date
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import GoalForm, CheckInForm, ReviewForm, SignupForm, AreaForm, ReminderForm
from .models import Goal, Review, Area, Reminder, create_default_areas

YEAR = 2027
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        create_default_areas(user)  # solo las áreas; los propósitos empiezan vacíos
        login(request, user)
        messages.success(request, "Cuenta creada. Empieza agregando tu primer propósito.")
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    goals = list(Goal.objects.filter(owner=request.user).select_related("area"))
    activas = [g for g in goals if g.status == "activo"]
    areas = []
    for a in Area.objects.filter(owner=request.user):
        gs = [g for g in activas if g.area_id == a.pk]
        areas.append({"pk": a.pk, "label": a.name, "n": len(gs),
                      "avg": round(sum(g.progress for g in gs) / len(gs)) if gs else 0})
    proximos = Reminder.objects.filter(goal__owner=request.user, sent=False).select_related("goal")[:5]
    return render(request, "metas/dashboard.html", {
        "areas": areas, "atrasadas": [g for g in activas if g.behind], "proximos": proximos,
        "logradas": sum(g.status == "logrado" for g in goals), "total": len(goals)})


@login_required
def areas(request):
    form = AreaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["name"].strip()
        if Area.objects.filter(owner=request.user, name__iexact=name).exists():
            form.add_error("name", "Ya tienes un área con ese nombre.")
        else:
            Area.objects.create(owner=request.user, name=name)
            return redirect("areas")
    return render(request, "metas/areas.html", {"form": form, "areas": Area.objects.filter(owner=request.user)})


@login_required
@require_POST
def area_delete(request, pk):
    area = get_object_or_404(Area, pk=pk, owner=request.user)
    try:
        area.delete()
    except ProtectedError:
        messages.error(request, "Esa área tiene propósitos. Muévelos a otra área o elimínalos primero.")
    return redirect("areas")


@login_required
def goal_list(request):
    area = request.GET.get("area", "")
    qs = Goal.objects.filter(owner=request.user).select_related("area")
    if area.isdigit():
        qs = qs.filter(area_id=int(area))
    return render(request, "metas/goal_list.html", {"goals": qs, "areas": Area.objects.filter(owner=request.user)})


@login_required
def goal_edit(request, pk=None):
    goal = get_object_or_404(Goal, pk=pk, owner=request.user) if pk else None
    form = GoalForm(request.POST or None, instance=goal, user=request.user)
    if request.method == "POST" and form.is_valid():
        g = form.save(commit=False)
        g.owner = request.user
        g.save()
        return redirect("goal_detail", pk=g.pk)
    return render(request, "metas/goal_form.html", {"form": form, "goal": goal,
                                                    "sin_areas": not Area.objects.filter(owner=request.user).exists()})


@login_required
def goal_delete(request, pk):
    goal = get_object_or_404(Goal, pk=pk, owner=request.user)
    if request.method == "POST":
        goal.delete()
        messages.success(request, "Propósito eliminado.")
        return redirect("goal_list")
    return render(request, "metas/goal_confirm_delete.html", {"goal": goal})


@login_required
def goal_detail(request, pk):
    goal = get_object_or_404(Goal, pk=pk, owner=request.user)
    form, rform = CheckInForm(), ReminderForm()
    if request.method == "POST":
        if "remind_on" in request.POST:
            rform = ReminderForm(request.POST)
            if rform.is_valid():
                r = rform.save(commit=False)
                r.goal = goal
                r.save()
                messages.success(request, "Recordatorio guardado." if request.user.email else "Guardado, pero tu cuenta no tiene correo: no se enviará.")
                return redirect("goal_detail", pk=pk)
        else:
            form = CheckInForm(request.POST)
            if form.is_valid():
                c = form.save(commit=False)
                c.goal = goal
                c.save()
                return redirect("goal_detail", pk=pk)
    return render(request, "metas/goal_detail.html", {
        "goal": goal, "form": form, "rform": rform,
        "checkins": goal.checkins.all()[:30], "reminders": goal.reminders.filter(sent=False)})


@login_required
@require_POST
def reminder_delete(request, pk):
    r = get_object_or_404(Reminder, pk=pk, goal__owner=request.user)
    goal_id = r.goal_id
    r.delete()
    return redirect("goal_detail", pk=goal_id)


@login_required
def timeline(request):
    rows = []
    for g in Goal.objects.filter(owner=request.user).exclude(status="abandonado").select_related("area"):
        cells = []
        for m in range(1, 13):
            first = date(YEAR, m, 1)
            last = date(YEAR + (m == 12), m % 12 + 1, 1)
            cells.append(g.start < last and g.due >= first)
        rows.append({"goal": g, "cells": cells})
    return render(request, "metas/timeline.html", {"rows": rows, "meses": MESES, "mes_actual": date.today().month if date.today().year == YEAR else 0})


@login_required
def audit(request):
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        r = form.save(commit=False)
        r.owner = request.user
        r.save()
        return redirect("audit")
    atrasadas = [g for g in Goal.objects.filter(owner=request.user, status="activo") if g.behind]
    return render(request, "metas/audit.html", {
        "form": form, "atrasadas": atrasadas, "reviews": Review.objects.filter(owner=request.user)})
