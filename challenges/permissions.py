def can_view(user, challenge):
    """Owner and admin always; other roles only after the challenge passed review."""
    if user.is_superuser or user.role == "admin":
        return True
    if challenge.submitted_by_id == user.id:
        return True
    if user.role in ("university", "industry", "local_body"):
        return challenge.status not in ("submitted", "review", "rejected")
    return False