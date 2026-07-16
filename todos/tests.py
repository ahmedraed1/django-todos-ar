from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Todo

class TodoTests(TestCase):
    def setUp(self):
        self.todo = Todo.objects.create(title="Test Todo item")
        self.staff_user = User.objects.create_user(username="staff", password="password", is_staff=True)
        self.regular_user = User.objects.create_user(username="user", password="password", is_staff=False)
        self.superuser = User.objects.create_superuser(username="superuser", password="password")

    def test_todo_creation(self):
        self.assertEqual(self.todo.title, "Test Todo item")
        self.assertFalse(self.todo.completed)
        self.assertEqual(str(self.todo), "Test Todo item")

    def test_todo_list_view(self):
        response = self.client.get(reverse('todos:todo_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo item")

    def test_create_todo_via_post(self):
        response = self.client.post(reverse('todos:todo_list'), {'title': 'New POST Todo'})
        self.assertRedirects(response, reverse('todos:todo_list'))
        self.assertTrue(Todo.objects.filter(title='New POST Todo').exists())

    def test_todo_toggle_view(self):
        response = self.client.post(reverse('todos:todo_toggle', args=[self.todo.id]))
        self.assertRedirects(response, reverse('todos:todo_list'))
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.completed)

    def test_todo_toggle_view_dashboard(self):
        self.client.login(username="staff", password="password")
        response = self.client.post(reverse('todos:todo_toggle', args=[self.todo.id]), {'next': 'dashboard'})
        self.assertRedirects(response, reverse('todos:admin_dashboard'))

    def test_todo_delete_view(self):
        response = self.client.post(reverse('todos:todo_delete', args=[self.todo.id]))
        self.assertRedirects(response, reverse('todos:todo_list'))
        self.assertFalse(Todo.objects.filter(id=self.todo.id).exists())

    def test_todo_delete_view_dashboard(self):
        self.client.login(username="staff", password="password")
        response = self.client.post(reverse('todos:todo_delete', args=[self.todo.id]), {'next': 'dashboard'})
        self.assertRedirects(response, reverse('todos:admin_dashboard'))

    def test_dashboard_access_denied_for_anonymous_user(self):
        response = self.client.get(reverse('todos:admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

    def test_dashboard_access_denied_for_non_staff_user(self):
        self.client.login(username="user", password="password")
        response = self.client.get(reverse('todos:admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

    def test_dashboard_access_allowed_for_staff_user(self):
        self.client.login(username="staff", password="password")
        response = self.client.get(reverse('todos:admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo item")

    def test_dashboard_search_and_filters(self):
        self.client.login(username="staff", password="password")
        Todo.objects.create(title="Another Unique Task", completed=True)
        
        # Test search
        response = self.client.get(reverse('todos:admin_dashboard') + "?q=Unique")
        self.assertContains(response, "Another Unique Task")
        self.assertNotContains(response, "Test Todo item")

        # Test filter completed
        response = self.client.get(reverse('todos:admin_dashboard') + "?status=completed")
        self.assertContains(response, "Another Unique Task")
        self.assertNotContains(response, "Test Todo item")

        # Test filter pending
        response = self.client.get(reverse('todos:admin_dashboard') + "?status=pending")
        self.assertNotContains(response, "Another Unique Task")
        self.assertContains(response, "Test Todo item")

    def test_todo_edit_view(self):
        self.client.login(username="staff", password="password")
        response = self.client.post(reverse('todos:todo_edit', args=[self.todo.id]), {'title': 'Updated Title'})
        self.assertRedirects(response, reverse('todos:admin_dashboard'))
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Title')

    def test_user_management_access_denied_for_anonymous_user(self):
        response = self.client.get(reverse('todos:admin_users'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

    def test_user_management_access_denied_for_staff_user(self):
        self.client.login(username="staff", password="password")
        response = self.client.get(reverse('todos:admin_users'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

    def test_user_management_access_allowed_for_superuser(self):
        self.client.login(username="superuser", password="password")
        response = self.client.get(reverse('todos:admin_users'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "staff")
        self.assertContains(response, "superuser")

    def test_create_staff_user_via_post(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:admin_users'), {
            'username': 'new_staff',
            'email': 'staff@example.com',
            'password': 'password123',
            'role': 'staff'
        })
        self.assertRedirects(response, reverse('todos:admin_users'))
        new_user = User.objects.get(username='new_staff')
        self.assertTrue(new_user.is_staff)
        self.assertFalse(new_user.is_superuser)

    def test_create_superuser_via_post(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:admin_users'), {
            'username': 'new_super',
            'email': 'super@example.com',
            'password': 'password123',
            'role': 'superuser'
        })
        self.assertRedirects(response, reverse('todos:admin_users'))
        new_user = User.objects.get(username='new_super')
        self.assertTrue(new_user.is_staff)
        self.assertTrue(new_user.is_superuser)

    def test_toggle_user_staff_privilege(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:admin_user_toggle_staff', args=[self.regular_user.id]))
        self.assertRedirects(response, reverse('todos:admin_users'))
        self.regular_user.refresh_from_db()
        self.assertTrue(self.regular_user.is_staff)

    def test_toggle_user_superuser_privilege(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:admin_user_toggle_superuser', args=[self.staff_user.id]))
        self.assertRedirects(response, reverse('todos:admin_users'))
        self.staff_user.refresh_from_db()
        self.assertTrue(self.staff_user.is_superuser)
        self.assertTrue(self.staff_user.is_staff)

    def test_delete_user(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:admin_user_delete', args=[self.regular_user.id]))
        self.assertRedirects(response, reverse('todos:admin_users'))
        self.assertFalse(User.objects.filter(id=self.regular_user.id).exists())

    def test_cannot_delete_self(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:admin_user_delete', args=[self.superuser.id]))
        self.assertRedirects(response, reverse('todos:admin_users'))
        self.assertTrue(User.objects.filter(id=self.superuser.id).exists())

    def test_user_logout_via_post(self):
        self.client.login(username="superuser", password="password")
        response = self.client.post(reverse('todos:user_logout'))
        self.assertRedirects(response, reverse('todos:todo_list'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_user_logout_via_get(self):
        self.client.login(username="superuser", password="password")
        response = self.client.get(reverse('todos:user_logout'))
        self.assertEqual(response.status_code, 405)

    def test_dashboard_pagination(self):
        self.client.login(username="staff", password="password")
        # Create 7 additional todo items (total 8)
        for i in range(7):
            Todo.objects.create(title=f"Paginated task {i}")
        
        # Request page 1
        response = self.client.get(reverse('todos:admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Paginated task 6")
        
        # Request page 2
        response = self.client.get(reverse('todos:admin_dashboard') + "?page=2")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo item")



