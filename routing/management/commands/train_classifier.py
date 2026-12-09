from django.core.management.base import BaseCommand
from routing.ml import train
class Command(BaseCommand):
    help = "Train the complaint category classifier from routing/data/training.csv"
    def handle(self, *args, **options):
        accuracy = train()
        self.stdout.write(self.style.SUCCESS(f"Model saved. Held-out accuracy: {accuracy:.2f}"))