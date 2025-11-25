from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Task


class TaskModelTest(TestCase):
    """Test the Task model."""
    
    def setUp(self):
        """Set up test data."""
        self.task = Task.objects.create(
            title="Test Task",
            description="Test Description",
            priority="high"
        )
    
    def test_task_creation(self):
        """Test creating a task with all fields."""
        self.assertEqual(self.task.title, "Test Task")
        self.assertEqual(self.task.description, "Test Description")
        self.assertEqual(self.task.priority, "high")
        self.assertFalse(self.task.completed)
    
    def test_task_string_representation(self):
        """Test the string representation of a task."""
        self.assertEqual(str(self.task), "Test Task")
    
    def test_task_default_values(self):
        """Test default values for task fields."""
        task = Task.objects.create(title="Default Task")
        self.assertFalse(task.completed)
        self.assertEqual(task.priority, "medium")
        self.assertEqual(task.description, "")
    
    def test_task_ordering(self):
        """Test that tasks are ordered by creation date (newest first)."""
        task1 = Task.objects.create(title="First Task")
        task2 = Task.objects.create(title="Second Task")
        task3 = Task.objects.create(title="Third Task")
        
        tasks = Task.objects.all()
        self.assertEqual(tasks[0], task3)
        self.assertEqual(tasks[1], task2)
        self.assertEqual(tasks[2], task1)


class TaskViewTest(TestCase):
    """Test the Task views."""
    
    def setUp(self):
        """Set up test client and data."""
        self.client = Client()
        self.task1 = Task.objects.create(
            title="Task 1",
            description="Description 1",
            completed=False
        )
        self.task2 = Task.objects.create(
            title="Task 2",
            description="Description 2",
            completed=True
        )
    
    def test_task_list_view(self):
        """Test the task list view displays all tasks."""
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Task 1")
        self.assertContains(response, "Task 2")
        self.assertEqual(len(response.context['tasks']), 2)
    
    def test_task_list_filter_pending(self):
        """Test filtering tasks by pending status."""
        response = self.client.get(reverse('task-list') + '?filter=pending')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Task 1")
        self.assertNotContains(response, "Task 2")
        self.assertEqual(len(response.context['tasks']), 1)
    
    def test_task_list_filter_completed(self):
        """Test filtering tasks by completed status."""
        response = self.client.get(reverse('task-list') + '?filter=completed')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Task 1")
        self.assertContains(response, "Task 2")
        self.assertEqual(len(response.context['tasks']), 1)
    
    def test_task_create_view_get(self):
        """Test the task create view GET request."""
        response = self.client.get(reverse('task-create'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create New Task")
    
    def test_task_create_view_post(self):
        """Test creating a new task via POST request."""
        data = {
            'title': 'New Task',
            'description': 'New Description',
            'priority': 'low',
        }
        response = self.client.post(reverse('task-create'), data)
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertEqual(Task.objects.count(), 3)
        new_task = Task.objects.get(title='New Task')
        self.assertEqual(new_task.description, 'New Description')
        self.assertEqual(new_task.priority, 'low')
    
    def test_task_update_view_get(self):
        """Test the task update view GET request."""
        response = self.client.get(reverse('task-update', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Edit Task")
        self.assertContains(response, "Task 1")
    
    def test_task_update_view_post(self):
        """Test updating a task via POST request."""
        data = {
            'title': 'Updated Task',
            'description': 'Updated Description',
            'priority': 'high',
            'completed': True,
        }
        response = self.client.post(reverse('task-update', args=[self.task1.pk]), data)
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.title, 'Updated Task')
        self.assertEqual(self.task1.description, 'Updated Description')
        self.assertTrue(self.task1.completed)
    
    def test_task_delete_view_get(self):
        """Test the task delete view GET request."""
        response = self.client.get(reverse('task-delete', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Delete Task")
        self.assertContains(response, "Task 1")
    
    def test_task_delete_view_post(self):
        """Test deleting a task via POST request."""
        response = self.client.post(reverse('task-delete', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Task.objects.count(), 1)
        self.assertFalse(Task.objects.filter(pk=self.task1.pk).exists())
    
    def test_toggle_task(self):
        """Test toggling task completion status."""
        # Toggle from incomplete to complete
        self.assertFalse(self.task1.completed)
        response = self.client.get(reverse('task-toggle', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertTrue(self.task1.completed)
        
        # Toggle back to incomplete
        response = self.client.get(reverse('task-toggle', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertFalse(self.task1.completed)


class TaskURLTest(TestCase):
    """Test URL patterns."""
    
    def test_task_list_url(self):
        """Test task list URL resolves correctly."""
        url = reverse('task-list')
        self.assertEqual(url, '/')
    
    def test_task_create_url(self):
        """Test task create URL resolves correctly."""
        url = reverse('task-create')
        self.assertEqual(url, '/create/')
    
    def test_task_update_url(self):
        """Test task update URL resolves correctly."""
        url = reverse('task-update', args=[1])
        self.assertEqual(url, '/update/1/')
    
    def test_task_delete_url(self):
        """Test task delete URL resolves correctly."""
        url = reverse('task-delete', args=[1])
        self.assertEqual(url, '/delete/1/')
    
    def test_task_toggle_url(self):
        """Test task toggle URL resolves correctly."""
        url = reverse('task-toggle', args=[1])
        self.assertEqual(url, '/toggle/1/')

