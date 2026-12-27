"""API tests. Run from the repository root:  python backend/manage.py test"""
from django.test import SimpleTestCase
from rest_framework.test import APIClient

VALID = {"Theft": 30, "Burglary": 10, "Assault": 15, "Road accident": 55, "Fire": 6, "Vandalism": 9}


class ApiTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def post(self, body):
        return self.client.post("/api/predict/", body, format="json")

    def test_health(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_info_describes_the_expected_fields(self):
        data = self.client.get("/api/info/").json()
        self.assertEqual(set(data["expected_fields"]), set(VALID))
        self.assertEqual(len(data["known_neighbourhoods"]), 12)

    def test_map_endpoint(self):
        data = self.client.get("/api/map/").json()
        self.assertEqual(len(data["neighbourhoods"]), 12)
        self.assertEqual(len(data["incident_types"]), 6)

    def test_predict_road_accident_profile(self):
        response = self.post(VALID)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["prediction"], "Road accident")
        self.assertEqual(len(data["coordinates"]), 5)
        self.assertIn("explanation", data)

    def test_predict_accepts_numbers_sent_as_text(self):
        response = self.post({k: str(v) for k, v in VALID.items()})
        self.assertEqual(response.status_code, 200)

    def test_missing_field(self):
        body = dict(VALID)
        del body["Fire"]
        self.assertEqual(self.post(body).status_code, 400)

    def test_negative_value(self):
        self.assertEqual(self.post({**VALID, "Theft": -5}).status_code, 400)

    def test_text_instead_of_number(self):
        self.assertEqual(self.post({**VALID, "Theft": "abc"}).status_code, 400)

    def test_boolean_instead_of_number(self):
        self.assertEqual(self.post({**VALID, "Theft": True}).status_code, 400)

    def test_all_zero(self):
        response = self.post({k: 0 for k in VALID})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_unknown_incident_type(self):
        self.assertEqual(self.post({**VALID, "Robbery": 3}).status_code, 400)

    def test_body_is_not_json(self):
        response = self.client.post("/api/predict/", "not json", content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_json_list_instead_of_object(self):
        self.assertEqual(self.post([1, 2, 3]).status_code, 400)

    def test_wrong_method(self):
        self.assertEqual(self.client.get("/api/predict/").status_code, 405)

    def test_client_page_is_served(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Predict")
