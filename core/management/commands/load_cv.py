"""Fill the database with the content of the CV.

Runs automatically on container start. It does nothing if a profile already
exists, so edits made in the admin are kept. Use --force to reset the content
(contact messages are never touched).
"""

from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Education, Experience, Language, Profile, Project, Skill, SkillCategory

CV_PDF = Path(settings.BASE_DIR) / "Emmanouil-Korniotakis-CV.pdf"

PROFILE = {
    "full_name": "Emmanouil Korniotakis",
    "title": "DevOps / System Engineer",
    "typed_titles": "DevOps Engineer, System Engineer, Azure Cloud, CI/CD Automation, Linux Administration",
    "summary": (
        "DevOps / System Engineer with 6 years of experience in CI/CD automation and infrastructure "
        "reliability in enterprise environments. Strong background in Azure Cloud (last 3 years), Linux "
        "system administration and monitoring of production systems. Hands-on experience with CI/CD "
        "pipelines (Azure DevOps, Jenkins), troubleshooting and configuration management. Currently "
        "expanding expertise in Infrastructure as Code (Terraform) and container orchestration (Kubernetes)."
    ),
    "about": (
        "I keep enterprise applications running reliably: provisioning infrastructure with Terraform, "
        "automating deployments with Azure DevOps and Jenkins, and monitoring production systems with "
        "Grafana, Telegraf and InfluxDB.\n\n"
        "I have worked on the migration of ECHA's applications to the Azure Cloud Platform, managed Chef "
        "environments, and administered Linux and Windows virtual machines and application servers such as "
        "Apache Tomcat, WildFly (JBoss) and GlassFish.\n\n"
        "My background combines an MSc in Informatics and Telematics with an engineering degree, and I "
        "enjoy self-hosting: this site runs in Docker on my own server."
    ),
    "location": "Athens, Greece",
    "email": "manos.korniotakis@gmail.com",
    "years_experience": 6,
    "github_url": "https://github.com/mKorniotakis",
    "linkedin_url": "https://www.linkedin.com/in/manolis-korniotakis-8aa27916a",
    "military_service": (
        "Fulfilled (10/2018) – Hellenic Army General Staff, Army Corps Informatics R&D, Specialty: Software Analyst"
    ),
}

SKILLS = [
    ("Cloud & Infrastructure", "cloud", ["Azure DevOps Services", "Microsoft Azure", "Terraform", "Docker", "Chef"]),
    ("CI/CD Pipelines", "arrow-repeat", ["Azure Pipelines", "Jenkins"]),
    ("Scripting", "terminal", ["Bash", "Shell", "PowerShell", "Python", "Groovy", "Ruby"]),
    ("Monitoring", "graph-up", ["Grafana", "InfluxDB", "Telegraf"]),
    ("Version Control", "git", ["Git", "GitHub", "Bitbucket", "GitLab"]),
    ("Operating Systems", "pc-display", ["Linux (RHEL, Fedora, Debian, Arch)", "Windows", "Windows Server"]),
    ("Databases", "database", ["PostgreSQL", "Oracle", "MySQL", "MSSQL"]),
    ("Application Servers", "hdd-stack", ["Apache Tomcat", "WildFly (JBoss)", "GlassFish"]),
]

EXPERIENCE = [
    {
        "kind": "work",
        "role": "DevOps Engineer",
        "organization": "Trasys / KEYES Greece",
        "start_date": date(2022, 5, 1),
        "end_date": None,
        "description": (
            "Azure DevOps operations: VM provisioning with Terraform (IaC), VM metrics, incident analysis, "
            "cost analysis, disk management and SKU utilization\n"
            "CI/CD deployments with Azure DevOps and Jenkins across multiple projects "
            "(BIDI, SDAP, REACH-IT, IUCLID, R4BP, Text Analytics)\n"
            "Application and VM monitoring with Grafana and Telegraf with InfluxDB\n"
            "Infrastructure automation: creating and managing Chef environments and roles\n"
            "Application server management: setup, configuration, troubleshooting and incident management "
            "of Apache Tomcat, WildFly (JBoss) and GlassFish\n"
            "System administration of Linux and Windows virtual machines, log analysis and troubleshooting\n"
            "Contributed to migrating ECHA's applications to the Azure Cloud Platform, improving operational "
            "efficiency and scalability"
        ),
    },
    {
        "kind": "work",
        "role": "Junior DevOps Engineer",
        "organization": "Unisystems",
        "start_date": date(2019, 2, 1),
        "end_date": date(2022, 5, 1),
        "description": (
            "Incident management of multi-tier web applications on Linux virtual machines under SLA policies: "
            "performance monitoring and troubleshooting of network (TCP/IP) and infrastructure issues\n"
            "Collaborated with other contractors to deliver permanent, reliable solutions\n"
            "Application management tasks with technical expertise in systems administration\n"
            "Worked with the development team on automation and continuous integration of the supported systems\n"
            "Wrote Chef recipes for onboarding virtual machines to the Azure Cloud Platform\n"
            "Developed Jenkins pipelines and scripts that automate patching and updates of all ECHA VMs"
        ),
    },
    {
        "kind": "research",
        "role": "Internet of Things II",
        "organization": "Open Source Software (ELLAK)",
        "start_date": date(2015, 3, 1),
        "end_date": date(2015, 6, 1),
        "description": "Arduino, Raspberry Pi, pattern recognition, machine learning",
    },
    {
        "kind": "research",
        "role": "Assistant, Research Program Archimedes III",
        "organization": "University of West Attica",
        "start_date": date(2014, 10, 1),
        "end_date": date(2015, 6, 1),
        "description": (
            "A system for diagnosis, assistance and evaluation in theoretical and laboratory education "
            "using artificial intelligence"
        ),
    },
    {
        "kind": "research",
        "role": "Workshop",
        "organization": "University of West Attica",
        "start_date": date(2014, 3, 1),
        "end_date": date(2014, 8, 1),
        "description": "Education, research and development in the Electric Machines and Drives laboratories",
    },
]

EDUCATION = [
    {
        "degree": "Master of Science (MSc), Informatics and Telematics",
        "institution": "Harokopio University of Athens",
        "start_date": date(2019, 1, 1),
        "end_date": date(2019, 1, 1),
        "show_year_only": True,
    },
    {
        "degree": "Energy Technology Engineering – Mechanical and Electrical Engineering, Sustainable Energy",
        "institution": "University of West Attica",
        "start_date": date(2014, 1, 1),
        "end_date": date(2014, 1, 1),
        "show_year_only": True,
    },
]

LANGUAGES = [("Greek", "Native"), ("English", "Fluent"), ("German", "Basic")]

PROJECTS = [
    (
        "mkocloud",
        "A personal cloud using the ownCloud application, running in a Docker container.",
        "http://mkocloud.ddns.net:8080/login",
    ),
    ("Django-Bootstrap Integration", "Integrating the Django framework with Bootstrap.", "https://mkocloud.ddns.net:8000/"),
    (
        "Parking lot",
        "Parking lot automation project with Arduino and C.",
        "https://www.tinkercad.com/things/3kjIcTO2cnJ-parking-lot-2/editel",
    ),
]


class Command(BaseCommand):
    help = "Load the CV content into the database (skipped if a profile already exists)."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Delete existing content and reload it.")

    @transaction.atomic
    def handle(self, *args, force=False, **options):
        if Profile.objects.exists() and not force:
            self.stdout.write("Profile already exists; nothing to do (use --force to reload).")
            return

        for model in (Profile, SkillCategory, Experience, Education, Language, Project):
            model.objects.all().delete()

        profile = Profile.objects.create(**PROFILE)
        if CV_PDF.exists():
            with CV_PDF.open("rb") as fh:
                profile.cv_file.save(CV_PDF.name, File(fh), save=True)

        for i, (name, icon, skills) in enumerate(SKILLS):
            category = SkillCategory.objects.create(name=name, icon=icon, order=i)
            Skill.objects.bulk_create(Skill(category=category, name=s, order=j) for j, s in enumerate(skills))

        Experience.objects.bulk_create(Experience(order=i, **e) for i, e in enumerate(EXPERIENCE))
        Education.objects.bulk_create(Education(order=i, **e) for i, e in enumerate(EDUCATION))
        Language.objects.bulk_create(Language(name=n, level=l, order=i) for i, (n, l) in enumerate(LANGUAGES))
        Project.objects.bulk_create(Project(name=n, description=d, url=u, order=i) for i, (n, d, u) in enumerate(PROJECTS))

        self.stdout.write(self.style.SUCCESS("CV content loaded."))
