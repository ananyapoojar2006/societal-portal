from .models import StatusLog
ALLOWED = {
    "submitted": {"review", "routed", "rejected"},
    "review": {"submitted", "rejected"},
    "routed": {"in_progress", "rejected"},
    "in_progress": {"pilot", "rejected"},
    "pilot": {"implemented", "in_progress"},
    "implemented": set(),
    "rejected": set(),
}
def start_log(challenge, user=None):
    """First log line, written when a challenge is created."""
    return StatusLog.objects.create(
        challenge=challenge, from_status="", to_status=challenge.status,
        changed_by=user, note="Challenge reported")
def change_status(challenge, new_status, user=None, note=""):
    """Move a challenge to new_status if the rules allow it, and log the change."""
    old = challenge.status
    if new_status not in ALLOWED.get(old, set()):
        raise ValueError(f"Cannot move a challenge from {old} to {new_status}")
    challenge.status = new_status
    challenge.save(update_fields=["status"])
    StatusLog.objects.create(challenge=challenge, from_status=old, to_status=new_status,
                             changed_by=user, note=note)
    return challenge