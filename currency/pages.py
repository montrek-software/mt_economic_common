from django.urls import reverse

from baseclasses.dataclasses.view_classes import TabElement
from baseclasses.pages import MontrekDetailsPage, MontrekPage
from mt_economic_common.currency.repositories.currency_repository import (
    CurrencyRepository,
)


class CurrencyAppPage(MontrekPage):
    page_title = "Currencies"
    show_date_range_selector = True

    def get_tabs(self):
        return [
            TabElement(
                html_id="tab_overview",
                name="Overview",
                link=reverse("currency"),
            ),
            TabElement(
                html_id="tab_fx_rate_import_registry",
                name="FX Rate Imports",
                link=reverse("fx_rate_import_registry"),
            ),
        ]


class CurrencyPage(MontrekDetailsPage):
    repository_class = CurrencyRepository
    title_field = "ccy_name"
    show_date_range_selector = True

    def get_tabs(self):
        details_tab = TabElement(
            name="Details",
            link=reverse("currency_details", args=[self.obj.hub_entity_id]),
            html_id="tab_details",
        )
        report_tab = TabElement(
            name="FX Rates",
            link=reverse("currency_report", args=[self.obj.id]),
            html_id="tab_report",
        )
        return [details_tab, report_tab]
