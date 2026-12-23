from django.urls import reverse
from baseclasses.dataclasses.view_classes import TabElement
from baseclasses.pages import MontrekDetailsPage, MontrekPage
from mt_economic_common.credit_institution.repositories.credit_institution_repository import (
    CreditInstitutionRepository,
)


class CreditInstitutionAppPage(MontrekPage):
    page_title = "Credit Institutions"

    def get_tabs(self):
        overview_tab = TabElement(
            name="Overview",
            link=reverse("credit_institution"),
            html_id="tab_overview",
        )
        return (overview_tab,)


class CreditInstitutionPage(MontrekDetailsPage):
    repository_class = CreditInstitutionRepository
    title_field = "credit_institution_name"

    def get_tabs(self):
        view_tab = TabElement(
            name="Details",
            link=reverse("credit_institution_details", args=[self.obj.id]),
            html_id="tab_details",
        )
        return (view_tab,)
