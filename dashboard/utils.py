import logging

from wagtail_localize.models import TranslatableObject, Translation, TranslationSource


logger = logging.getLogger(__name__)


def get_translation_percentages_for_page(source_page, target_locale):
    try:
        # Find the translation source for the original page
        translation_source = TranslationSource.objects.get_for_instance(source_page)

        # Find the Translation record for this locale
        translation_record = Translation.objects.get(source=translation_source, target_locale=target_locale)

        # Get the actual translation progress using wagtail-localize logic
        total_segments, translated_segments = translation_record.get_progress()
        percent_translated = int((translated_segments / total_segments * 100)) if total_segments > 0 else 100
        return percent_translated
    except (TranslationSource.DoesNotExist, Translation.DoesNotExist, TranslatableObject.DoesNotExist):
        return None


def calculate_page_translation_data(source_page):
    """
    Args:
        page: A Page object
    """

    translations_data = []

    try:
        page_translations = source_page.get_translations()
        # Loop over all translations for this source_page, and get data for each of them.
        for translation in page_translations:
            # Get the translation data based on a translation from the source_page.
            percent_translated = get_translation_percentages_for_page(source_page, translation.locale)
            # Add the data to the translations_data.
            translations_data.append(
                {
                    "locale": translation.locale.language_code,
                    "edit_url": f"/django-admin/pages/{translation.id}/edit/",
                    "view_url": translation.get_url() if hasattr(translation, "get_url") else "#",
                    "percent_translated": percent_translated,
                }
            )

    except (ValueError, AttributeError) as error:
        # If there is an unexpected error, then log it.
        logger.exception(error, stack_info=True)

    return translations_data
