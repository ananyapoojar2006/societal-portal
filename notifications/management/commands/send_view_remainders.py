from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.urls import reverse
from lifecycle.models import Milestone
from notifications.services import notify
class Command(BaseCommand):
    help = "Notify coordinators about milestones due within 2 days or overdue"
    def handle(self, *args, **options):
        limit = date.today() + timedelta(days=2)
        pending = (Milestone.objects.filter(done=False, due_date__lte=limit)
                   .select_related("challenge__assigned_university__coordinator"))
        sent = 0
        for m in pending:
            university = m.challenge.assigned_university
            if university and university.coordinator:
                notify(university.coordinator, f"Milestone due {m.due_date:%d %b}: {m.title}",
                       reverse("project", args=[m.challenge_id]))
                sent += 1
        self.stdout.write(self.style.SUCCESS(f"{sent} reminder(s) sent"))