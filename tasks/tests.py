from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task

User = get_user_model()


class TaskBaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(username="owner", password="pass12345")
        cls.other = User.objects.create_user(username="other", password="pass12345")
        cls.task = Task.objects.create(owner=cls.owner, title="Задача владельца")


class LoginRequiredTests(TaskBaseTestCase):
    def test_list_requires_login(self):
        response = self.client.get(reverse("task_list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('task_list')}")

    def test_create_requires_login(self):
        response = self.client.get(reverse("task_create"))
        self.assertEqual(response.status_code, 302)

    def test_edit_requires_login(self):
        response = self.client.get(reverse("task_edit", args=[self.task.id]))
        self.assertEqual(response.status_code, 302)

    def test_delete_requires_login(self):
        response = self.client.get(reverse("task_delete", args=[self.task.id]))
        self.assertEqual(response.status_code, 302)

    def test_toggle_requires_login(self):
        response = self.client.post(reverse("task_toggle", args=[self.task.id]))
        self.assertEqual(response.status_code, 302)


class ListFilterTests(TaskBaseTestCase):
    def test_only_own_tasks_in_list(self):
        Task.objects.create(owner=self.other, title="Чужая задача")
        self.client.login(username="owner", password="pass12345")
        response = self.client.get(reverse("task_list"))
        titles = [t.title for t in response.context["tasks"]]
        self.assertIn("Задача владельца", titles)
        self.assertNotIn("Чужая задача", titles)

    def test_ordering_puts_active_high_priority_first(self):
        Task.objects.create(
            owner=self.owner, title="Высокий приоритет", priority=Task.Priority.HIGH
        )
        done = Task.objects.create(owner=self.owner, title="Выполненная", completed=True)
        self.client.login(username="owner", password="pass12345")
        response = self.client.get(reverse("task_list"))
        titles = [t.title for t in response.context["tasks"]]
        self.assertEqual(titles[0], "Высокий приоритет")
        self.assertEqual(titles[-1], done.title)


class CreateTests(TaskBaseTestCase):
    def test_owner_assigned_automatically(self):
        self.client.login(username="other", password="pass12345")
        response = self.client.post(
            reverse("task_create"),
            {"title": "Новая", "priority": Task.Priority.NORMAL},
        )
        self.assertEqual(response.status_code, 302)
        task = Task.objects.get(title="Новая")
        self.assertEqual(task.owner, self.other)

    def test_invalid_date_does_not_500(self):
        self.client.login(username="owner", password="pass12345")
        response = self.client.post(
            reverse("task_create"),
            {"title": "Кривая дата", "due_date": "не-дата", "priority": Task.Priority.LOW},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)


class ForeignObjectTests(TaskBaseTestCase):
    def test_cannot_edit_foreign_task(self):
        self.client.login(username="other", password="pass12345")
        response = self.client.get(reverse("task_edit", args=[self.task.id]))
        self.assertEqual(response.status_code, 404)

    def test_cannot_delete_foreign_task(self):
        self.client.login(username="other", password="pass12345")
        response = self.client.post(reverse("task_delete", args=[self.task.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_cannot_toggle_foreign_task(self):
        self.client.login(username="other", password="pass12345")
        response = self.client.post(reverse("task_toggle", args=[self.task.id]))
        self.assertEqual(response.status_code, 404)

    def test_missing_id_returns_404(self):
        self.client.login(username="owner", password="pass12345")
        for name in ("task_edit", "task_delete"):
            response = self.client.get(reverse(name, args=[999999]))
            self.assertEqual(response.status_code, 404)


class ToggleTests(TaskBaseTestCase):
    def test_toggle_switches_state(self):
        self.client.login(username="owner", password="pass12345")
        self.client.post(reverse("task_toggle", args=[self.task.id]))
        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)

        self.client.post(reverse("task_toggle", args=[self.task.id]))
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)

    def test_toggle_requires_post(self):
        self.client.login(username="owner", password="pass12345")
        response = self.client.get(reverse("task_toggle", args=[self.task.id]))
        self.assertEqual(response.status_code, 405)


class DeleteTests(TaskBaseTestCase):
    def test_get_does_not_delete(self):
        self.client.login(username="owner", password="pass12345")
        self.client.get(reverse("task_delete", args=[self.task.id]))
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_post_deletes(self):
        self.client.login(username="owner", password="pass12345")
        self.client.post(reverse("task_delete", args=[self.task.id]))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())


class OverdueTests(TaskBaseTestCase):
    def test_overdue_flag(self):
        task = Task.objects.create(
            owner=self.owner,
            title="Просроченная",
            due_date=timezone.now() - timedelta(days=1),
        )
        self.assertTrue(task.is_overdue)

    def test_completed_is_not_overdue(self):
        task = Task.objects.create(
            owner=self.owner,
            title="Закрытая",
            due_date=timezone.now() - timedelta(days=1),
            completed=True,
        )
        self.assertFalse(task.is_overdue)
