import datetime

from django.urls import reverse
from django.utils import timezone
from django_pandas.io import read_frame
from testing.test_cases import view_test_cases as vtc

from mt_economic_common.country.views import country_views as views
from mt_economic_common.country.repositories.country_oecd_repository import (
    CountryOecdRepository,
)
from mt_economic_common.country.repositories.country_repository import CountryRepository
from mt_economic_common.country.tests.factories.country_factories import (
    CountryApiUploadRegistryStaticSatelliteFactory,
    CountryHubFactory,
    CountryHubValueDateFactory,
    CountryOecdFxAnnualTSSatelliteFactory,
    CountryOecdInflationTSSatelliteFactory,
    CountryStaticSatelliteFactory,
)
from mt_economic_common.country.tests.mocks import (
    MockUploadCountryApiView,
    MockUploadOECDCountryDataView,
)


class TestCountryOverview(vtc.MontrekListViewTestCase):
    viewname = "country"
    view_class = views.CountryOverview
    expected_no_of_rows = 5

    def build_factories(self):
        CountryStaticSatelliteFactory.create_batch(5)


class TestCountryCreateView(vtc.MontrekCreateViewTestCase):
    viewname = "country_create"
    view_class = views.CountryCreateView

    def creation_data(self) -> dict:
        return {
            "country_name": "Germany",
            "country_code": "DEU",
            "country_code_2": "DE",
        }


class TestCountryDetailsView(vtc.MontrekDetailViewTestCase):
    viewname = "country_details"
    view_class = views.CountryDetailsView

    def build_factories(self):
        self.country = CountryStaticSatelliteFactory()

    def url_kwargs(self) -> dict:
        return {"pk": self.country.hub_entity.id}


class TestCountryUpdateView(vtc.MontrekUpdateViewTestCase):
    viewname = "country_update"
    view_class = views.CountryUpdateView

    def build_factories(self):
        self.country = CountryStaticSatelliteFactory()

    def url_kwargs(self) -> dict:
        return {"pk": self.country.get_hub_value_date().id}


class TestUploadCountriesApiView(vtc.ProcessPipelineViewTestCase):
    viewname = "upload_countries_rest_countries"
    view_class = MockUploadCountryApiView
    real_view_class = views.UploadCountryApiView
    expected_message = "Successfully uploaded 2 countries"

    def expected_url(self) -> str:
        return reverse("country")

    def additional_assertions(self):
        countries = CountryRepository({}).receive()
        self.assertEqual(countries.count(), 2)


class TestUploadOecdCountryData(vtc.ProcessPipelineViewTestCase):
    viewname = "upload_oecd_country_data"
    view_class = MockUploadOECDCountryDataView
    real_view_class = views.UploadOecdCountryDataView
    expected_message = "Successfully uploaded 100 data points"
    expected_no_of_registries: int = 2
    additional_patched_view_attrs: list[str] = ["inflation_manager_class"]

    def expected_url(self) -> str:
        return reverse("country")

    def setUp(self):
        for country_code in ["AUS", "AUT", "BEL", "CAN"]:
            CountryStaticSatelliteFactory.create(country_code=country_code)
        super().setUp()

    def additional_assertions(self):
        oecd_data = CountryOecdRepository({}).receive()
        self.assertEqual(oecd_data.count(), 4)
        oecd_data_df = read_frame(oecd_data)
        self.assertAlmostEqual(oecd_data_df["annual_fx_average"].sum(), 4.732498)
        self.assertAlmostEqual(oecd_data_df["inflation"].sum(), 4.732498)


class TestCountryMapView(vtc.MontrekViewTestCase):
    viewname = "country_map"
    view_class = views.CountryMapView

    def build_factories(self):
        self.country_satellite = CountryStaticSatelliteFactory(
            country_google_maps_url="https://goo.gl/maps/g7QxxSFsWyTPKuzd7"
        )

    def url_kwargs(self) -> dict:
        return {"pk": self.country_satellite.get_hub_value_date().id}


class TestCountryOecdDataView(vtc.MontrekListViewTestCase):
    viewname = "country_oecd_data"
    view_class = views.CountryOecdDataView
    expected_no_of_rows = 5

    def build_factories(self):
        self.country = CountryHubFactory()
        for _ in range(5):
            CountryOecdFxAnnualTSSatelliteFactory(hub_value_date__hub=self.country)
        country_2 = CountryHubFactory()
        for _ in range(5):
            CountryOecdFxAnnualTSSatelliteFactory(hub_value_date__hub=country_2)

    def url_kwargs(self) -> dict:
        return {"pk": self.country.get_hub_value_date().pk}


class TestCountryApiRegistryListView(vtc.MontrekListViewTestCase):
    viewname = "country_api_registry_list"
    view_class = views.CountryApiUploadRegistryListView
    expected_no_of_rows = 5

    def build_factories(self):
        CountryApiUploadRegistryStaticSatelliteFactory.create_batch(5)


class TestCountryReportView(vtc.MontrekViewTestCase):
    viewname = "country_report"
    view_class = views.CountryReportView

    def build_factories(self):
        self.country = CountryStaticSatelliteFactory(country_name="Test Country")

    def url_kwargs(self) -> dict:
        return {"pk": self.country.get_hub_value_date().id}

    def test_report_html_output(self):
        html_output = self.response.content.decode("utf-8")
        self.assertIn("<h2>Country Report: Test Country</h2>", html_output)


class TestCountryOecdDataApi(vtc.MontrekRestApiViewTestCase):
    viewname = "country_oecd_data_api"
    view_class = views.CountryOecdDataApiView

    TEST_VALUE_DATES: list[str] = ["2023-01-01", "2024-01-01"]

    def build_factories(self):
        country_hub_value_date_1_1 = CountryHubValueDateFactory.create(
            value_date=self.TEST_VALUE_DATES[0]
        )
        country_hub_value_date_1_2 = CountryHubValueDateFactory.create(
            value_date=self.TEST_VALUE_DATES[1], hub=country_hub_value_date_1_1.hub
        )

        self.country_static_1 = CountryStaticSatelliteFactory(
            hub_entity=country_hub_value_date_1_1.hub, country_code_2="C1"
        )
        self._country_oecd_fx_1_1 = CountryOecdFxAnnualTSSatelliteFactory(
            hub_value_date=country_hub_value_date_1_1,
            annual_fx_average=1.0,
            year=2023,
        )
        self._country_oecd_fx_1_2 = CountryOecdFxAnnualTSSatelliteFactory(
            hub_value_date=country_hub_value_date_1_2,
            annual_fx_average=2.0,
            year=2024,
        )
        self._country_oecd_inflation_1_1 = CountryOecdInflationTSSatelliteFactory(
            hub_value_date=country_hub_value_date_1_1,
            inflation=100.0,
            year=2023,
        )
        self._country_oecd_inflation_1_2 = CountryOecdInflationTSSatelliteFactory(
            hub_value_date=country_hub_value_date_1_2,
            inflation=200.0,
            year=2024,
        )
        country_hub_value_date_2_1 = CountryHubValueDateFactory.create(
            value_date=self.TEST_VALUE_DATES[0]
        )
        self.country_static_2 = CountryStaticSatelliteFactory(
            hub_entity=country_hub_value_date_2_1.hub, country_code_2="C2"
        )
        self._country_oecd_fx_2_1 = CountryOecdFxAnnualTSSatelliteFactory(
            hub_value_date=country_hub_value_date_2_1,
            annual_fx_average=3.0,
            year=2023,
        )
        self._country_oecd_inflation_2_1 = CountryOecdInflationTSSatelliteFactory(
            hub_value_date=country_hub_value_date_2_1,
            inflation=400.0,
            year=2023,
        )

    def expected_json(self) -> list:
        return [
            {
                "country_code_2": "C1",
                "year": 2023,
                "annual_fx_average": 1.0,
                "inflation": 100.0,
            },
            {
                "country_code_2": "C1",
                "year": 2024,
                "annual_fx_average": 2.0,
                "inflation": 200.0,
            },
            {
                "country_code_2": "C2",
                "year": 2023,
                "annual_fx_average": 3.0,
                "inflation": 400.0,
            },
        ]


class TestCountryPageTitleAtTheReferenceDate(vtc.MontrekViewTestCase):
    viewname = "country_details"
    view_class = views.CountryDetailsView

    def build_factories(self):
        changed = timezone.make_aware(datetime.datetime(2020, 1, 1))
        first = CountryStaticSatelliteFactory(
            country_name="Old name", state_date_end=changed
        )
        self.hub = first.hub_entity
        CountryStaticSatelliteFactory(
            hub_entity=self.hub, country_name="New name", state_date_start=changed
        )

    def url_kwargs(self) -> dict:
        return {"pk": self.hub.pk}

    def test_page_title_of_the_reference_date(self):
        response = self.client.get(self.url, {"reference_date": "2019-05-01"})

        self.assertEqual(response.context["page_title"], "Old name")
