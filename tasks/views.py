from django.contrib.auth.decorators import login_required
from django.db.models import Case, F, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import TaskForm
from .models import Task


def home(request):
    return render(request, 'tasks/home.html')


@login_required
def task_list(request):
    priority = Case(
        When(priority=Task.Priority.HIGH, then=Value(0)),
        When(priority=Task.Priority.NORMAL, then=Value(1)),
        default=Value(2),
    )
    tasks = Task.objects.filter(owner=request.user).order_by(
        'completed', priority, F('due_date').asc(nulls_last=True), 'id'
    )
    return render(request, 'tasks/list.html', {'tasks': tasks})


@login_required
@require_http_methods(['GET', 'POST'])
def task_form(request, task_id=None):
    task = get_object_or_404(Task, pk=task_id, owner=request.user) if task_id is not None else None
    form = TaskForm(request.POST if request.method == 'POST' else None, instance=task)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.owner = request.user
        task.save()
        return redirect('tasks:list')
    return render(request, 'tasks/form.html', {'form': form, 'editing': task_id is not None})


@login_required
@require_http_methods(['GET', 'POST'])
def delete(request, task_id):
    task = get_object_or_404(Task, pk=task_id, owner=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('tasks:list')
    return render(request, 'tasks/delete.html', {'task': task})


@login_required
@require_POST
def toggle(request, task_id):
    get_object_or_404(Task, pk=task_id, owner=request.user)
    Task.objects.filter(pk=task_id, owner=request.user).update(completed=~F('completed'))
    return redirect('tasks:list')
