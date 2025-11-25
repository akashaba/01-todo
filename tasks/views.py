from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Task


class TaskListView(ListView):
    """Display list of all tasks."""
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    
    def get_queryset(self):
        """Return tasks, optionally filtered by completion status."""
        queryset = Task.objects.all()
        filter_status = self.request.GET.get('filter')
        
        if filter_status == 'completed':
            queryset = queryset.filter(completed=True)
        elif filter_status == 'pending':
            queryset = queryset.filter(completed=False)
            
        return queryset


class TaskCreateView(CreateView):
    """Create a new task."""
    model = Task
    template_name = 'tasks/task_form.html'
    fields = ['title', 'description', 'priority', 'due_date']
    success_url = reverse_lazy('task-list')


class TaskUpdateView(UpdateView):
    """Update an existing task."""
    model = Task
    template_name = 'tasks/task_form.html'
    fields = ['title', 'description', 'priority', 'due_date', 'completed']
    success_url = reverse_lazy('task-list')


class TaskDeleteView(DeleteView):
    """Delete a task."""
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('task-list')


def toggle_task(request, pk):
    """Toggle the completion status of a task."""
    task = get_object_or_404(Task, pk=pk)
    task.completed = not task.completed
    task.save()
    return redirect('task-list')
