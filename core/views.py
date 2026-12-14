import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.utils.text import slugify

from .forms import ContactForm
from .models import Education, Experience, Language, Profile, Project, SkillCategory

logger = logging.getLogger(__name__)


def home(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            if not form.is_spam():
                msg = form.save()
                notify_owner(msg)
            messages.success(request, "Thank you! Your message has been sent.")
            return redirect("/#contact")
    else:
        form = ContactForm()

    experience = Experience.objects.all()
    context = {
        "profile": Profile.objects.first(),
        "skill_categories": SkillCategory.objects.prefetch_related("skills"),
        "work": [e for e in experience if e.kind == Experience.Kind.WORK],
        "research": [e for e in experience if e.kind == Experience.Kind.RESEARCH],
        "education": Education.objects.all(),
        "languages": Language.objects.all(),
        "projects": Project.objects.all(),
        "form": form,
    }
    return render(request, "core/home.html", context)


def download_cv(request):
    profile = Profile.objects.first()
    if not profile or not profile.cv_file:
        raise Http404("No CV uploaded yet.")
    filename = f"{slugify(profile.full_name).title()}-CV.pdf"
    return FileResponse(profile.cv_file.open("rb"), as_attachment=True, filename=filename)


def notify_owner(msg):
    if not settings.EMAIL_NOTIFY_TO:
        return
    try:
        send_mail(
            subject=f"[Portfolio] {msg.subject}",
            message=f"From: {msg.name} <{msg.email}>\n\n{msg.message}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_NOTIFY_TO],
        )
    except Exception:
        # The message is already saved in the database; never fail the visitor's request.
        logger.exception("Could not send contact notification email")
