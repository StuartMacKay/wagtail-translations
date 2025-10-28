from django import forms
from django.conf import settings


class TranslationsFilterForm(forms.Form):
    original_language = forms.ChoiceField(
        choices=[("", "All languages")] + list(settings.WAGTAIL_CONTENT_LANGUAGES),
        required=False,
        label="Original Language",
        widget=forms.Select(attrs={"class": "w-field__input"}),
    )

    translation_key = forms.UUIDField(
        required=False,
        label="Translation Key",
        widget=forms.TextInput(
            attrs={
                "class": "w-field__input",
                "placeholder": "Filter by translation key...",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure choices are always up to date
        self.fields["original_language"].choices = [("", "All languages")] + list(settings.WAGTAIL_CONTENT_LANGUAGES)

