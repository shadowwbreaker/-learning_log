from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username='owner')
        cls.other = get_user_model().objects.create_user(username='other')
        cls.task = Task.objects.create(owner=cls.owner, title='Private task')

    def test_guest_requires_login(self):
        for name in ('list', 'new', 'edit', 'delete', 'toggle'):
            args = [self.task.pk] if name in ('edit', 'delete', 'toggle') else []
            self.assertEqual(self.client.get(reverse(f'tasks:{name}', args=args)).status_code, 302)

    def test_list_hides_foreign_tasks(self):
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(reverse('tasks:list')), self.task.title)

    def test_create_and_edit_with_server_assigned_owner(self):
        self.client.force_login(self.owner)
        data = {'title': 'New task', 'priority': 'high', 'due_date': '2030-01-02T10:30', 'owner': self.other.pk}
        self.assertRedirects(self.client.post(reverse('tasks:new'), data), reverse('tasks:list'))
        task = Task.objects.get(title='New task')
        self.assertEqual(task.owner, self.owner)
        self.assertIsNotNone(task.due_date)
        data.update(title='Edited task', priority='low')
        self.assertRedirects(self.client.post(reverse('tasks:edit', args=[task.pk]), data), reverse('tasks:list'))
        task.refresh_from_db()
        self.assertEqual((task.title, task.priority, task.owner), ('Edited task', 'low', self.owner))

    def test_invalid_date(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse('tasks:new'), {'title': 'Invalid', 'priority': 'normal', 'due_date': 'yesterday'})
        self.assertIn('due_date', response.context['form'].errors)
        self.assertFalse(Task.objects.filter(title='Invalid').exists())

    def test_foreign_and_missing_objects(self):
        self.client.force_login(self.other)
        for name in ('edit', 'delete', 'toggle'):
            for pk in (self.task.pk, self.task.pk + 100):
                url = reverse(f'tasks:{name}', args=[pk])
                self.assertEqual(self.client.post(url, {'title': 'Changed', 'priority': 'low'}).status_code, 404)
                if name != 'toggle':
                    self.assertEqual(self.client.get(url).status_code, 404)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Private task')
        self.assertFalse(self.task.completed)

    def test_toggle_only_post(self):
        self.client.force_login(self.owner)
        url = reverse('tasks:toggle', args=[self.task.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        for expected in (True, False):
            self.assertRedirects(self.client.post(url), reverse('tasks:list'))
            self.task.refresh_from_db()
            self.assertEqual(self.task.completed, expected)

    def test_delete_requires_post(self):
        self.client.force_login(self.owner)
        url = reverse('tasks:delete', args=[self.task.pk])
        self.assertContains(self.client.get(url), 'Удалить задачу?')
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())
        self.assertRedirects(self.client.post(url), reverse('tasks:list'))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())
