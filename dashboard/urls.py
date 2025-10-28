from django.urls import path

from .views import TranslationsListView

app_name = "dashboard"

urlpatterns = [
    path("pages-list/", TranslationsListView.as_view(), name="translations_list"),
]
