import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import create_app


class AppSmokeTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True}).test_client()

    def test_home_page_renders(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_home_page_pins_external_browser_dependencies(self):
        page = self.client.get("/").get_data(as_text=True)

        self.assertIn(
            "https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.30.1/moment.min.js",
            page,
        )
        self.assertIn(
            "sha384-KIix3a0qkeD2RPwPvpkJ+Knc91vkmDI+i2c7phIO+EfV3dpfDXIGSqQjpIaJXlR9",
            page,
        )
        self.assertIn(
            "https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js",
            page,
        )
        self.assertIn(
            "sha384-CjloA8y00+1SDAUkjs099PVfnY2KmDC2BZnws9kh8D/lX1s46w6EPhpXdqMfjK6i",
            page,
        )
        self.assertIn("https://cdn.plot.ly/plotly-1.58.5.min.js", page)
        self.assertIn(
            "sha384-W7FXNbEY44RgDK8MunBe4gETSKi3Qo2bJAXX3PH8v5l3hdabFb9dbCIn3X69OFjX",
            page,
        )
        self.assertNotIn("plotly-latest.min.js", page)

    def test_archive_links_to_the_walkthrough_without_camera_controls(self):
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn('href="/features" id="button">Explore the prototype</a>', page)
        self.assertIn('id="video-booth"', page)
        self.assertNotIn("webcam.js", page)
        self.assertNotIn("/photo_capture", page)

    def test_walkthrough_serves_both_original_diagrams(self):
        walkthrough = self.client.get("/features")
        self.assertEqual(walkthrough.status_code, 200)
        page = walkthrough.get_data(as_text=True)
        for filename in ("ML_Project_Overview.png", "CNN_architecture.png"):
            with self.subTest(filename=filename):
                path = f"/static/img/{filename}"
                self.assertIn(f'src="{path}"', page)
                self.assertIn(f'href="{path}"', page)
                with self.client.get(path) as diagram:
                    self.assertEqual(diagram.status_code, 200)
                    self.assertEqual(diagram.mimetype, "image/png")
                    self.assertTrue(diagram.data.startswith(bytes.fromhex("89504e470d0a1a0a")))

    def test_retired_capture_returns_walkthrough_and_leaves_storage_empty(self):
        with TemporaryDirectory() as folder:
            client = create_app({"TESTING": True, "IMAGE_UPLOADS": folder}).test_client()
            for request in ({}, {"json": {"photo_cap": "data:image/jpeg;base64,dGVzdA=="}}):
                with self.subTest(request=request):
                    response = client.post("/photo_capture", **request)
                    self.assertEqual(response.status_code, 410)
                    self.assertEqual(response.get_json()["walkthrough"], "/features")
                    self.assertEqual(list(Path(folder).iterdir()), [])

    def test_historical_capture_is_outside_both_static_routes(self):
        for path in ("/static/img/captures/capture.jpeg", "/img/captures/capture.jpeg"):
            with self.subTest(path=path), self.client.get(path) as response:
                self.assertEqual(response.status_code, 404)

    def test_api_index_responds(self):
        response = self.client.get("/index")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": 200})


if __name__ == "__main__":
    unittest.main()
