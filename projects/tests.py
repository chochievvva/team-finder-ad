import shutil
import tempfile
from django.test import TestCase, override_settings
from users.models import User
from .models import Project

TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class ProjectsTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com",
            name="Алексей",
            surname="Соколов",
            password="password123",
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            name="Мария",
            surname="Петрова",
            password="password123",
        )
        self.project = Project.objects.create(
            name="Открытый проект",
            description="Ищем разработчиков",
            owner=self.owner,
            status="open",
        )
        self.project.participants.add(self.owner)

    def test_home_redirects_to_projects_list(self):
        response = self.client.get("/")
        self.assertRedirects(response, "/projects/list/")

    def test_create_project_sets_owner_and_participant(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            "/projects/create-project/",
            {
                "name": "Новый проект",
                "description": "Описание проекта",
                "github_url": "https://github.com/test/repo",
                "status": "open",
            },
        )
        new_project = Project.objects.get(name="Новый проект")
        self.assertRedirects(response, f"/projects/{new_project.id}/")
        self.assertEqual(new_project.owner, self.owner)
        self.assertIn(self.owner, new_project.participants.all())

    def test_only_owner_can_edit_or_complete_project(self):
        self.client.force_login(self.other_user)
        resp_edit = self.client.get(f"/projects/{self.project.id}/edit/")
        self.assertEqual(resp_edit.status_code, 403)

        resp_complete_forbidden = self.client.post(f"/projects/{self.project.id}/complete/")
        self.assertEqual(resp_complete_forbidden.status_code, 403)

        self.client.force_login(self.owner)
        resp_complete_ok = self.client.post(f"/projects/{self.project.id}/complete/")
        self.assertEqual(resp_complete_ok.status_code, 200)
        self.assertEqual(resp_complete_ok.json(), {"status": "ok", "project_status": "closed"})
        self.project.refresh_from_db()
        self.assertEqual(self.project.status, "closed")

    def test_toggle_favorite_and_favorites_page(self):
        # Аноним не может добавить в избранное
        resp_anon = self.client.post(f"/projects/{self.project.id}/toggle-favorite/")
        self.assertEqual(resp_anon.status_code, 401)

        # Авторизованный пользователь добавляет и удаляет
        self.client.force_login(self.other_user)
        resp_add = self.client.post(f"/projects/{self.project.id}/toggle-favorite/")
        self.assertEqual(resp_add.status_code, 200)
        self.assertEqual(resp_add.json(), {"status": "ok", "favorited": True})

        fav_page = self.client.get("/projects/favorites/")
        self.assertEqual(fav_page.status_code, 200)
        self.assertContains(fav_page, "Открытый проект")

        resp_remove = self.client.post(f"/projects/{self.project.id}/toggle-favorite/")
        self.assertEqual(resp_remove.json(), {"status": "ok", "favorited": False})

    def test_toggle_participate(self):
        self.client.force_login(self.other_user)
        resp_join = self.client.post(f"/projects/{self.project.id}/toggle-participate/")
        self.assertEqual(resp_join.status_code, 200)
        self.assertEqual(resp_join.json(), {"status": "ok", "participant": True})
        self.assertIn(self.other_user, self.project.participants.all())

        resp_leave = self.client.post(f"/projects/{self.project.id}/toggle-participate/")
        self.assertEqual(resp_leave.json(), {"status": "ok", "participant": False})
        self.assertNotIn(self.other_user, self.project.participants.all())