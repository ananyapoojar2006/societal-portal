from django.shortcuts import render
from accounts.decorators import role_required
@role_required("university")
def dashboard(request):
    university = getattr(request.user, "university", None)
    challenges = []
    if university:
        challenges = university.challenges.all()
    return render(request, "universities/dashboard.html",
                  {"university": university, "challenges": challenges})
