from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Min
from django.utils.decorators import method_decorator
from django.views.generic import ListView

from wagtail.admin.views.generic.base import BaseListingView
from wagtail.models import Page

from .forms import TranslationsFilterForm
from .utils import calculate_page_translation_data


@method_decorator(staff_member_required, name="dispatch")
class TranslationsListView(ListView, BaseListingView):
    """A view that shows a list of pages with their translations."""

    model = Page
    template_name = "dashboard/translations_list.html"
    context_object_name = "pages"
    paginate_by = 50

    def get_queryset(self):
        """Get original pages only, excluding root pages and translations of pages."""

        # Get all pages (live and draft), excluding root pages
        # all_pages = Page.objects.filter(depth__gt=2).select_related("locale")  # Exclude root page (depth=1) and locale root pages (depth=2)
        # Get all pages (live and draft), including root pages
        all_pages = Page.objects.all().select_related("locale")

        # All translations of a page should have the same translation_key, so we
        # get the ids of the original translations by using the minimum ID for
        # each unique translation_key.
        min_ids_by_translation_key = (
            all_pages.order_by("translation_key").values("translation_key").annotate(min_id=Min("id")).values_list("min_id", flat=True)
        )

        # Get the original pages (not any of their translations).
        pages_qs = Page.objects.filter(id__in=min_ids_by_translation_key).order_by("title")

        # Filter by original language (if specified).
        form = TranslationsFilterForm(self.request.GET)
        if not form.is_valid():
            pages_qs = pages_qs.none()
        else:
            # Filter by translation key.
            translation_key = form.cleaned_data.get("translation_key")
            if translation_key:
                pages_qs = pages_qs.filter(translation_key=translation_key)

            # Filter by original language.
            if form.cleaned_data.get("original_language"):
                pages_qs = pages_qs.filter(locale__language_code=form.cleaned_data["original_language"])

        return pages_qs

    def get_context_data(self, **kwargs):
        """Add translation data to the context."""
        context = super().get_context_data(**kwargs)

        # Add translation data for each page
        pages_with_translations = []
        for page in context["pages"]:
            translations = calculate_page_translation_data(page)

            try:
                # Get all translations for this page
                for translation in page.get_translations():
                    translations.append(
                        {
                            "locale": translation.locale.language_code,
                            "edit_url": f"/django-admin/pages/{translation.id}/edit/",
                            "view_url": translation.get_url() if hasattr(translation, "get_url") else "#",
                        }
                    )
            except (ValueError, AttributeError):
                # Handle cases where translations might not be available
                pass

            pages_with_translations.append(
                {
                    "page": page,
                    "translations": translations,
                    "edit_url": f"/django-admin/pages/{page.id}/edit/",
                    "view_url": page.get_url() if hasattr(page, "get_url") else "#",
                }
            )

        context["pages_with_translations"] = pages_with_translations
        context["filter_form"] = TranslationsFilterForm(self.request.GET)

        return context

