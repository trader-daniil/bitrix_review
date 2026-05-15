from django import forms

from .models import EmployeeSettings


class EmployeeSettingsForm(forms.ModelForm):
    class Meta:
        model = EmployeeSettings
        fields = ["test_checkbox", "display_name"]
        labels = {
            "test_checkbox": "Тестовая галочка",
            "display_name": "Имя для проверки",
        }
        widgets = {
            "display_name": forms.TextInput(
                attrs={
                    "autocomplete": "name",
                    "placeholder": "Например, Даниил",
                }
            )
        }

