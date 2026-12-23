import datetime

from django.utils import timezone
from mt_economic_common.credit_institution.tests.factories.credit_institution_factories import (
    CreditInstitutionStaticSatelliteFactory,
)
from mt_economic_common.credit_institution import views
from testing.test_cases import view_test_cases as vtc


class TestCreditInstitutionOverview(vtc.MontrekListViewTestCase):
    viewname = "credit_institution"
    view_class = views.CreditInstitutionOverview
    expected_no_of_rows = 5

    def build_factories(self):
        CreditInstitutionStaticSatelliteFactory.create_batch(5)


class TestCreditInstitutionDetailView(vtc.MontrekDetailViewTestCase):
    viewname = "credit_institution_details"
    view_class = views.CreditIntitutionDetailView

    def build_factories(self):
        self.credit_institution = CreditInstitutionStaticSatelliteFactory()

    def url_kwargs(self) -> dict:
        return {"pk": self.credit_institution.hub_entity.get_hub_value_date().pk}


class TestCreditInstitutionCreateView(vtc.MontrekCreateViewTestCase):
    viewname = "credit_institution_create"
    view_class = views.CreditInstitutionCreate

    def creation_data(self) -> dict:
        return {
            "credit_institution_name": "Test Credit Institution",
            "credit_institution_bic": "TESTBIC",
            "account_upload_method": "none",
        }


class TestCreditInstitutionPageTitleAtTheReferenceDate(vtc.MontrekViewTestCase):
    viewname = "credit_institution_details"
    view_class = views.CreditIntitutionDetailView

    def build_factories(self):
        changed = timezone.make_aware(datetime.datetime(2020, 1, 1))
        first = CreditInstitutionStaticSatelliteFactory(
            credit_institution_name="Old name", state_date_end=changed
        )
        self.hub = first.hub_entity
        CreditInstitutionStaticSatelliteFactory(
            hub_entity=self.hub,
            credit_institution_name="New name",
            state_date_start=changed,
        )

    def url_kwargs(self) -> dict:
        return {"pk": self.hub.pk}

    def test_page_title_of_the_reference_date(self):
        response = self.client.get(self.url, {"reference_date": "2019-05-01"})

        self.assertEqual(response.context["page_title"], "Old name")
