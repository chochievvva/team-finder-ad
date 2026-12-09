from urllib.parse import urlparse
from django import forms
from .models import Project


class ProjectForm(forms.ModelForm):
    status = forms.ChoiceField(
        label="Статус",
        choices=[("open", "Открыт"), ("closed", "Закрыт")],
    )

    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
        labels = {
            "name": "Название проекта",
            "description": "Описание проекта",
            "github_url": "Ссылка на GitHub репозиторий",
        }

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
                "Ссылка должна вести на GitHub (например, https://github.com/username/repository)"
            )
        return url