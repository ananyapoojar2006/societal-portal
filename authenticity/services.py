"""Image authenticity checks. Pure functions first, database wrapper at the end."""
import hashlib
import io
from datetime import datetime, timedelta
import numpy as np
from PIL import ExifTags, Image, ImageChops
from routing.geo import haversine_km
EDITORS = ("photoshop", "gimp", "canva", "snapseed", "picsart", "lightroom", "pixlr", "facetune")
PENALTY = {
    "exact_duplicate": 60, "near_duplicate": 40, "editor": 25, "old_photo": 25,
    "far_location": 30, "ela": 25, "ai": 40, "no_exif": 5,
}
VERIFIED_MIN = 80
REVIEW_MIN = 50
MAX_DISTANCE_KM = 1.0
MAX_AGE_DAYS = 7
NEAR_DUPLICATE_BITS = 8
AI_THRESHOLD = 0.80
EXIF_IFD = 0x8769
GPS_IFD = 0x8825
def sha256_of_path(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()
def dhash(img, size=8):
    """64-bit difference hash as 16 hex characters. Similar pictures give similar hashes."""
    gray = img.convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
    px = np.asarray(gray, dtype=int)
    bits = (px[:, 1:] > px[:, :-1]).flatten()
    value = int("".join("1" if b else "0" for b in bits), 2)
    return f"{value:016x}"
def hamming(hex_a, hex_b):
    return bin(int(hex_a, 16) ^ int(hex_b, 16)).count("1")
def read_exif(img):
    """Return (tags dict with readable names, gps dict with numeric keys)."""
    exif = img.getexif()
    tags = {ExifTags.TAGS.get(k, k): v for k, v in exif.items()}
    tags.update({ExifTags.TAGS.get(k, k): v for k, v in exif.get_ifd(EXIF_IFD).items()})
    return tags, dict(exif.get_ifd(GPS_IFD))
def gps_to_decimal(gps):
    """Convert EXIF GPS (degrees, minutes, seconds) to (lat, lon) decimals, or None."""
    try:
        def convert(value, ref):
            d, m, s = (float(x) for x in value)
            dec = d + m / 60 + s / 3600
            return -dec if ref in ("S", "W") else dec
        return convert(gps[2], gps[1]), convert(gps[4], gps[3])
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None
def ela_flag(img, quality=90, block=32):
    """Error Level Analysis (a weak signal). True when one block shows far more re-save error than
        the rest."""
    rgb = img.convert("RGB")
    buf = io.BytesIO()
    rgb.save(buf, "JPEG", quality=quality)
    buf.seek(0)
    diff = np.asarray(ImageChops.difference(rgb, Image.open(buf)), dtype=float).mean(axis=2)
    h, w = diff.shape
    means = [diff[y:y + block, x:x + block].mean()
             for y in range(0, h - block + 1, block) for x in range(0, w - block + 1, block)]
    if len(means) < 16:
        return False
    return max(means) > 1.0 and max(means) > 3.5 * np.median(means)
def verdict_for(score):
    if score >= VERIFIED_MIN:
       return "verified"
    return "review" if score >= REVIEW_MIN else "suspicious"
def score_image(path, reported=None, client_point=None, known=(), ai_probability=None):
    """
    path          : image file on disk
    reported      : (lat, lon) the citizen marked on the map, or None
    client_point  : (lat, lon) from the browser at upload time, or None
    known         : iterable of (sha256, phash) of earlier evidence
    ai_probability: optional float from an AI-image detector
    """
    score, reasons = 100, []
    try:
        img = Image.open(path)
        img.load()
    except (OSError, ValueError):
        return {"score": 0, "verdict": "suspicious", "reasons": ["File could not be read as an image"],
                "sha256": "", "phash": ""}
    digest = sha256_of_path(path)
    phash = dhash(img)
    # 1-2. Duplicates and reuse
    known = list(known)
    if any(digest == k_sha for k_sha, _ in known):
        score -= PENALTY["exact_duplicate"]
        reasons.append("Exact copy of an earlier upload")
    elif any(k_ph and hamming(phash, k_ph) <= NEAR_DUPLICATE_BITS for _, k_ph in known):
        score -= PENALTY["near_duplicate"]
        reasons.append("Looks like a reused, resized or re-saved earlier photo")
    # 3. Metadata
    
    # 3. Metadata
    tags, gps = read_exif(img)

    if not tags and not gps:
        score -= PENALTY["no_exif"]
        reasons.append("No metadata (some apps remove it from genuine photos)")

    software = str(tags.get("Software", "")).lower()

    if any(name in software for name in EDITORS):
        score -= PENALTY["editor"]
        reasons.append(f"Saved by editing software: {tags.get('Software')}")

    taken = tags.get("DateTimeOriginal") or tags.get("DateTime")

    if taken:
        try:
            when = datetime.strptime(
                str(taken).strip(), "%Y:%m:%d %H:%M:%S"
            )

            if datetime.now() - when > timedelta(days=MAX_AGE_DAYS):
                score -= PENALTY["old_photo"]
                reasons.append(
                    f"Photo was taken on {when:%d %b %Y}, "
                    f"more than {MAX_AGE_DAYS} days ago"
                )
        except ValueError:
            pass
    # 4. Location: photo GPS first, browser GPS as fallback
    point = gps_to_decimal(gps) if gps else None
    source = "photo GPS"
    if point is None and client_point is not None:
        point, source = client_point, "phone location at upload"
    if point is not None and reported is not None:
        km = haversine_km(point[0], point[1], reported[0], reported[1])
        if km > MAX_DISTANCE_KM:
            score -= PENALTY["far_location"]
            reasons.append(f"Location from {source} is {km:.1f} km from the reported place")
    # 5. Tampering (JPEG only)
    if img.format == "JPEG" and ela_flag(img):
        score -= PENALTY["ela"]
        reasons.append("Possible edited region found by error level analysis")
    # 6. AI-generated image detector (optional)
    if ai_probability is not None and ai_probability > AI_THRESHOLD:
        score -= PENALTY["ai"]
        reasons.append(f"AI-image detector probability {ai_probability:.2f}")
    score = max(score, 0)
    return {"score": score, "verdict": verdict_for(score), "reasons": reasons,
            "sha256": digest, "phash": phash}
def analyse(evidence, reported_lat, reported_lon):
    """Score one Evidence row and save the result."""
    from django.conf import settings
    from challenges.models import Evidence
    known = list(Evidence.objects.exclude(pk=evidence.pk).exclude(phash="")
                 .values_list("sha256", "phash"))
    client = None
    if evidence.client_lat is not None and evidence.client_lon is not None:
        client = (evidence.client_lat, evidence.client_lon)
    ai_prob = None
    if getattr(settings, "USE_AI_DETECTOR", False):
        from .ai_detector import ai_probability
        ai_prob = ai_probability(evidence.image.path, settings.AI_MODEL_ID)
    result = score_image(evidence.image.path, (reported_lat, reported_lon), client, known, ai_prob)
    evidence.sha256 = result["sha256"]
    evidence.phash = result["phash"]
    evidence.trust_score = result["score"]
    evidence.verdict = result["verdict"]
    evidence.reasons = result["reasons"]
    evidence.save()
    return evidence