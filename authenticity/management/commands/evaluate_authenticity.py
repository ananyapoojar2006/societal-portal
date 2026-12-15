from collections import Counter
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from authenticity.services import score_image
GROUPS = ["real", "edited", "web", "ai"]
EXTENSIONS = (".jpg", ".jpeg", ".png")
class Command(BaseCommand):
    help = "Score the images in eval_images/<group>/ and print detection rates"
    def add_arguments(self, parser):
        parser.add_argument("folder", nargs="?", default="eval_images")
    def handle(self, *args, **options):
        root = Path(options["folder"])
        detector = None
        if getattr(settings, "USE_AI_DETECTOR", False):
            from authenticity.ai_detector import ai_probability as detector
        self.stdout.write(f"{'group':8}{'images':>8}{'verified':>10}{'review':>8}{'suspicious':>12} rate")
        for group in GROUPS:
            files = sorted(p for p in (root / group).glob("*") if p.suffix.lower() in EXTENSIONS)
            if not files:
                self.stdout.write(f"{group:8}{0:>8}   (no images found)")
                continue
            verdicts = Counter()
            for path in files:
                prob = detector(str(path), settings.AI_MODEL_ID) if detector else None
                verdicts[score_image(str(path), None, None, [], prob)["verdict"]] += 1
            total = len(files)
            if group == "real":
                rate = f"{100 * verdicts['verified'] / total:.0f}% passed (false-alarm rate "
                rate += f"{100 * (total - verdicts['verified']) / total:.0f}%)"
            else:
                rate = f"{100 * (total - verdicts['verified']) / total:.0f}% flagged"
            self.stdout.write(f"{group:8}{total:>8}{verdicts['verified']:>10}{verdicts['review']:>8}"f"{verdicts['suspicious']:>12}  {rate}")
            self.stdout.write("Reuse and location checks need the database;test them with the uploadscenarios in Week 4.")