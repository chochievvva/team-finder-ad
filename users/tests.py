import shutil
import tempfile
from django.test import TestCase, override_settings
from projects.models import Project
from .models import User

TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class UsersTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user1 = User.objects.create_user(
            email="user1@example.com",
            name="Иван",
            surname="Иванов",
            password="password123",
            phone="+79991112233",
        )
        self.user2 = User.objects.create_user(
            email="user2@example.com",
            name="Анна",
            surname="Смирнова",
            password="password123",
        )
        self.project1 = Project.objects.create(
            name="Проект Ивана",
            description="Описание",
            owner=self.user1,
        )
        self.project2 = Project.objects.create(
            name="Проект Анны",
            description="Описание",
            owner=self.user2,
        )

    def test_register_creates_user_with_avatar(self):
        response = self.client.post(
            "/users/register/",
            {
                "name": "Пётр",
                "surname": "Петров",
                "email": "petr@example.com",
                "password": "password123",
            },
        )
        self.assertRedirects(response, "/users/login/")
        new_user = User.objects.get(email="petr@example.com")
        self.assertTrue(bool(new_user.avatar))

    def test_login_and_invalid_login(self):
        bad_resp = self.client.post(
            "/users/login/",
            {"email": "user1@example.com", "password": "wrong"},
        )
        self.assertEqual(bad_resp.status_code, 200)
        self.assertContains(bad_resp, "Неверный имейл или пароль")

        ok_resp = self.client.post(
            "/users/login/",
            {"email": "user1@example.com", "password": "password123"},
        )
        self.assertRedirects(ok_resp, "/projects/list/")

    def test_edit_profile_phone_and_github_validation(self):
        self.client.force_login(self.user2)

        # Попытка указать тот же номер в формате 8... вместо +7...
        resp_dup = self.client.post(
            "/users/edit-profile/",
            {
                "name": "Анна",
                "surname": "Смирнова",
                "about": "Дизайнер",
                "phone": "89991112233",
                "github_url": "https://github.com/anna",
            },
        )
        self.assertEqual(resp_dup.status_code, 200)
        self.assertFormError(
            resp_dup.context["form"],
            "phone",
            "Пользователь с таким номером телефона уже существует",
        )

        # Попытка указать ссылку не на GitHub
        resp_bad_git = self.client.post(
            "/users/edit-profile/",
            {
                "name": "Анна",
                "surname": "Смирнова",
                "about": "Дизайнер",
                "phone": "89994445566",
                "github_url": "https://google.com/anna",
            },
        )
        self.assertEqual(resp_bad_git.status_code, 200)
        self.assertTrue(resp_bad_git.context["form"].errors.get("github_url"))

        # Корректное сохранение с нормализацией 8... -> +7...
        resp_ok = self.client.post(
            "/users/edit-profile/",
            {
                "name": "Анна",
                "surname": "Смирнова",
                "about": "Дизайнер",
                "phone": "89994445566",
                "github_url": "https://github.com/anna",
            },
        )
        self.assertRedirects(resp_ok, f"/users/{self.user2.id}/")
        self.user2.refresh_from_db()
        self.assertEqual(self.user2.phone, "+79994445566")

    def test_user_filters_variant1(self):
        self.user1.favorites.add(self.project2)
        self.project2.participants.add(self.user1)

        self.client.force_login(self.user1)
        resp_fav_owners = self.client.get("/users/list/?filter=owners-of-favorite-projects")
        self.assertEqual(list(resp_fav_owners.context["participants"]), [self.user2])

        resp_part_owners = self.client.get("/users/list/?filter=owners-of-participating-projects")
        self.assertEqual(list(resp_part_owners.context["participants"]), [self.user2])