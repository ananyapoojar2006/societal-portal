import os
import tempfile
import unittest
from datetime import datetime, timedelta
import numpy as np
from PIL import Image
from . import services
TMP = tempfile.mkdtemp()
NOW = datetime.now()
PLACE = (12.9716, 77.5946)          # reported location used in the tests
def natural(seed, size=(640, 480)):
    """A smooth, noisy picture that behaves like a camera photo."""
    rng = np.random.default_rng(seed)
    base = rng.normal(128, 40, (size[1] // 16 + 1, size[0] // 16 + 1, 3))
    img = Image.fromarray(np.clip(base, 0, 255).astype("uint8")).resize(size,
        Image.Resampling.BICUBIC)
    arr = np.asarray(img).astype(float) + rng.normal(0, 6, (size[1], size[0], 3))
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
def dms(value):
    d = int(value)
    m = int((value - d) * 60)
    return (d, m, round(((value - d) * 60 - m) * 60, 2))
def save_jpeg(img, name, software=None, taken=None, gps=None, quality=92):
    exif = Image.Exif()
    if software:
        exif[305] = software
    if taken:
        exif[0x8769] = {36867: taken.strftime("%Y:%m:%d %H:%M:%S")}
    if gps:
        exif[0x8825] = {1: "N", 2: dms(gps[0]), 3: "E", 4: dms(gps[1])}
    path = os.path.join(TMP, name)
    img.save(path, "JPEG", quality=quality, exif=exif)
    return path
class ScoreImageTests(unittest.TestCase):
    def test_clean_photo_with_matching_gps_is_verified(self):
        path = save_jpeg(natural(1), "ok.jpg", taken=NOW, gps=(12.9720, 77.5950))
        result = services.score_image(path, PLACE)
        self.assertEqual(result["verdict"], "verified")
        self.assertEqual(result["score"], 100)
    def test_missing_metadata_costs_only_five_points(self):
        result = services.score_image(save_jpeg(natural(2), "noexif.jpg"), PLACE)
        self.assertEqual(result["score"], 95)
        self.assertEqual(result["verdict"], "verified")
    def test_editing_software_needs_review(self):
        path = save_jpeg(natural(3), "ps.jpg", software="Adobe Photoshop 25", taken=NOW)
        result = services.score_image(path, PLACE)
        self.assertEqual(result["verdict"], "review")
        self.assertTrue(any("editing software" in r for r in result["reasons"]))
    def test_old_photo_needs_review(self):
        path = save_jpeg(natural(4), "old.jpg", taken=NOW - timedelta(days=60))
        self.assertEqual(services.score_image(path, PLACE)["verdict"], "review")
    def test_photo_gps_far_from_reported_place(self):
        path = save_jpeg(natural(5), "far.jpg", taken=NOW, gps=(13.5, 77.5))
        result = services.score_image(path, PLACE)
        self.assertEqual(result["verdict"], "review")
        self.assertTrue(any("km from the reported place" in r for r in result["reasons"]))
    def test_browser_location_is_used_when_photo_has_no_gps(self):
        path = save_jpeg(natural(6), "client.jpg", taken=NOW)
        result = services.score_image(path, PLACE, client_point=(13.5, 77.5))
        self.assertEqual(result["verdict"], "review")
    def test_exact_duplicate_is_suspicious(self):
        path = save_jpeg(natural(7), "dup.jpg", taken=NOW)
        first = services.score_image(path, PLACE)
        again = services.score_image(path, PLACE, known=[(first["sha256"], first["phash"])])
        self.assertEqual(again["verdict"], "suspicious")
    def test_resized_copy_is_detected(self):
        original = natural(8)
        first = services.score_image(save_jpeg(original, "orig.jpg", taken=NOW), PLACE)
        small = save_jpeg(original.resize((320, 240)), "small.jpg", taken=NOW, quality=70)
        again = services.score_image(small, PLACE, known=[(first["sha256"], first["phash"])])
        self.assertEqual(again["verdict"], "review")
        self.assertTrue(any("reused" in r for r in again["reasons"]))
    def test_different_photo_is_not_a_duplicate(self):
        first = services.score_image(save_jpeg(natural(9), "a.jpg", taken=NOW), PLACE)
        other = save_jpeg(natural(99), "b.jpg", taken=NOW)
        again = services.score_image(other, PLACE, known=[(first["sha256"], first["phash"])])
        self.assertEqual(again["verdict"], "verified")
    def test_pasted_region_is_flagged_by_ela(self):
        buf_path = save_jpeg(natural(10), "cam.jpg", taken=NOW, quality=75)
        photo = Image.open(buf_path).convert("RGB")
        photo.paste(natural(11, (160, 160)), (200, 150))
        edited = save_jpeg(photo, "pasted.jpg", taken=NOW, quality=90)
        self.assertTrue(services.ela_flag(Image.open(edited)))
    def test_unedited_photo_is_not_flagged_by_ela(self):
        path = save_jpeg(natural(12), "clean.jpg", taken=NOW, quality=90)
        self.assertFalse(services.ela_flag(Image.open(path)))
    def test_ai_probability_lowers_score(self):
        path = save_jpeg(natural(13), "ai.jpg", taken=NOW)
        result = services.score_image(path, PLACE, ai_probability=0.95)
        self.assertEqual(result["verdict"], "review")
    def test_unreadable_file_is_suspicious(self):
        path = os.path.join(TMP, "bad.jpg")
        with open(path, "wb") as f:
            f.write(b"this is not an image")
        self.assertEqual(services.score_image(path)["verdict"], "suspicious")
class HelperTests(unittest.TestCase):
    def test_hash_distance_zero_for_same_image(self):
        img = natural(20)
        self.assertEqual(services.hamming(services.dhash(img), services.dhash(img)), 0)
    def test_gps_conversion(self):
        gps = {1: "N", 2: (12, 58, 0), 3: "E", 4: (77, 35, 0)}
        lat, lon = services.gps_to_decimal(gps)
        self.assertAlmostEqual(lat, 12.9667, places=3)
        self.assertAlmostEqual(lon, 77.5833, places=3)
    def test_gps_missing_returns_none(self):
        self.assertIsNone(services.gps_to_decimal({}))
