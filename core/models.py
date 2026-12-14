from django.db import models


class Profile(models.Model):
    """The site owner. Only one row is used (the first one)."""

    full_name = models.CharField(max_length=120)
    title = models.CharField(max_length=120, help_text="e.g. DevOps / System Engineer")
    typed_titles = models.CharField(
        max_length=300,
        blank=True,
        help_text="Comma-separated phrases for the typing animation on the home section.",
    )
    summary = models.TextField(help_text="Short profile paragraph (shown in About and Resume).")
    about = models.TextField(blank=True, help_text="Longer About text. Blank lines start new paragraphs.")
    location = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    years_experience = models.PositiveSmallIntegerField(default=0)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    photo = models.ImageField(upload_to="profile/", blank=True)
    cv_file = models.FileField(upload_to="cv/", blank=True, help_text="PDF offered by the Download CV button.")
    military_service = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.full_name

    @property
    def initials(self):
        return "".join(part[0] for part in self.full_name.split()[:2]).upper()

    @property
    def typed_list(self):
        return [t.strip() for t in self.typed_titles.split(",") if t.strip()]

    @property
    def about_paragraphs(self):
        return [p.strip() for p in self.about.split("\n\n") if p.strip()]


class SkillCategory(models.Model):
    name = models.CharField(max_length=80)
    icon = models.CharField(
        max_length=40, blank=True, help_text="Bootstrap Icons name, e.g. cloud, terminal, database."
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name_plural = "skill categories"

    def __str__(self):
        return self.name


class Skill(models.Model):
    category = models.ForeignKey(SkillCategory, related_name="skills", on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class TimelineEntry(models.Model):
    """Shared fields for experience and education entries."""

    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True, help_text="Leave empty for 'Present'.")
    show_year_only = models.BooleanField(default=False, help_text="Show '2019' instead of 'Feb 2019'.")
    description = models.TextField(blank=True, help_text="One bullet point per line.")
    order = models.PositiveSmallIntegerField(default=0, help_text="Lower comes first; ties sort newest first.")

    class Meta:
        abstract = True
        ordering = ["order", "-start_date"]

    @property
    def bullets(self):
        return [line.strip(" -•\t") for line in self.description.splitlines() if line.strip(" -•\t")]

    def _fmt(self, value):
        return value.strftime("%Y" if self.show_year_only else "%b %Y")

    @property
    def period(self):
        end = self._fmt(self.end_date) if self.end_date else "Present"
        start = self._fmt(self.start_date)
        return start if start == end else f"{start} – {end}"


class Experience(TimelineEntry):
    class Kind(models.TextChoices):
        WORK = "work", "Work"
        RESEARCH = "research", "Research & training"

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.WORK)
    role = models.CharField(max_length=120)
    organization = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)

    class Meta(TimelineEntry.Meta):
        verbose_name_plural = "experience"

    def __str__(self):
        return f"{self.role} @ {self.organization}"


class Education(TimelineEntry):
    degree = models.CharField(max_length=200)
    institution = models.CharField(max_length=120)

    class Meta(TimelineEntry.Meta):
        verbose_name_plural = "education"

    def __str__(self):
        return f"{self.degree} – {self.institution}"


class Language(models.Model):
    name = models.CharField(max_length=40)
    level = models.CharField(max_length=40)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.name} ({self.level})"


class Project(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField()
    url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.subject}"
