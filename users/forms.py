import re
from urllib.parse import urlparse
from django import forms
from .models import User


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(),
    )

    class Meta:
        model = User
        fields = ("name", "surname", "email", "password")
        labels = {
            "name": "Имя",
            "surname": "Фамилия",
            "email": "Email",
        }

    def save(self, commit=True):
        user = User.objects.create_user(
            email=self.cleaned_data["email"],
            name=self.cleaned_data["name"],
            surname=self.cleaned_data["surname"],
            password=self.cleaned_data["password"],
        )
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput())


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "surname", "avatar", "about", "phone", "github_url")
        labels = {
            "name": "Имя",
            "surname": "Фамилия",
            "avatar": "Аватар",
            "about": "О себе",
            "phone": "Телефон",
            "github_url": "GitHub",
        }
        widgets = {
            "avatar": forms.FileInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["avatar"].required = False
        self.fields["phone"].required = True

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()
        if not re.match(r"^(8\d{10}|\+7\d{10})$", phone):
            raise forms.ValidationError(
                "Номер телефона должен быть в формате 8XXXXXXXXXX или +7XXXXXXXXXX"
            )

        # Приводим к единому формату +7XXXXXXXXXX
        normalized = "+7" + phone[1:] if phone.startswith("8") else phone
        alt_format = "8" + normalized[2:]

        exists = (
            User.objects.exclude(pk=self.instance.pk)
            .filter(phone__in=[normalized, alt_format])
            .exists()
        )
        if exists:
            raise forms.ValidationError(
                "Пользователь с таким номером телефона уже существует"
            )
        return normalized

    def clean_github_url(self):
        url = self.cleaned_data.get("github_url")
        if not url:
            return url
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in (
            "github.com",
            "www.github.com",
        ):
            raise forms.ValidationError(
                "Ссылка должна вести на GitHub (например, https://github.com/username)"
            )
        return url