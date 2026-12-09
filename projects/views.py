from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProjectForm
from .models import Project


def project_list_view(request):
    projects = (
        Project.objects.select_related("owner")
        .prefetch_related("participants")
        .order_by("-created_at")
    )
    paginator = Paginator(projects, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "projects/project_list.html",
        {"projects": projects, "page_obj": page_obj},
    )


@login_required
def favorite_projects_view(request):
    projects = (
        request.user.favorites.select_related("owner")
        .prefetch_related("participants")
        .order_by("-created_at")
    )
    return render(request, "projects/favorite_projects.html", {"projects": projects})


def project_detail_view(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants"),
        id=project_id,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def create_project_view(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
            return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm()
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": False},
    )


@login_required
def edit_project_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.owner != request.user and not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав для редактирования этого проекта.")

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm(instance=project)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": True},
    )


def toggle_favorite_view(request, project_id):
    if request.method != "POST":
        return JsonResponse({"status": "error"}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({"status": "error", "message": "Unauthorized"}, status=401)

    project = get_object_or_404(Project, id=project_id)
    if request.user.favorites.filter(id=project.id).exists():
        request.user.favorites.remove(project)
        favorited = False
    else:
        request.user.favorites.add(project)
        favorited = True

    return JsonResponse({"status": "ok", "favorited": favorited})


def complete_project_view(request, project_id):
    if request.method != "POST":
        return JsonResponse({"status": "error"}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({"status": "error"}, status=401)

    project = get_object_or_404(Project, id=project_id)
    if (project.owner != request.user and not request.user.is_staff) or project.status != "open":
        return JsonResponse({"status": "error"}, status=403)

    project.status = "closed"
    project.save()
    return JsonResponse({"status": "ok", "project_status": "closed"})


def toggle_participate_view(request, project_id):
    if request.method != "POST":
        return JsonResponse({"status": "error"}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({"status": "error"}, status=401)

    project = get_object_or_404(Project, id=project_id)
    if project.participants.filter(id=request.user.id).exists():
        project.participants.remove(request.user)
        is_participant = False
    else:
        project.participants.add(request.user)
        is_participant = True

    return JsonResponse({"status": "ok", "participant": is_participant})