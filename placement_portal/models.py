# ============================================================
# placement_portal/models.py
# All database models for the Placement Management System
# Django ORM replaces raw SQL — no database.sql needed!
# ============================================================

from django.db import models
from django.contrib.auth.models import User   # Django's built-in User model


# ─────────────────────────────────────────────────────────────
# Student Profile
# Linked 1-to-1 with Django's built-in User
# ─────────────────────────────────────────────────────────────
class Student(models.Model):
    DEPARTMENT_CHOICES = [
        ('MCA',         'MCA'),
        ('MBA',         'MBA'),
        ('B.Tech CSE',  'B.Tech CSE'),
        ('B.Tech IT',   'B.Tech IT'),
        ('B.Tech ECE',  'B.Tech ECE'),
        ('B.Tech EEE',  'B.Tech EEE'),
        ('B.Tech Mech', 'B.Tech Mech'),
        ('B.Sc CS',     'B.Sc CS'),
        ('BCA',         'BCA'),
    ]

    user        = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student')
    full_name   = models.CharField(max_length=150)
    roll_number = models.CharField(max_length=50, unique=True)
    department  = models.CharField(max_length=100, choices=DEPARTMENT_CHOICES)
    batch_year  = models.IntegerField()
    cgpa        = models.DecimalField(max_digits=4, decimal_places=2, default=0.00)
    skills      = models.TextField(blank=True, null=True)
    resume      = models.FileField(upload_to='resumes/', blank=True, null=True)
    phone       = models.CharField(max_length=20, blank=True, null=True)
    address     = models.TextField(blank=True, null=True)
    is_placed   = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.roll_number})"

    class Meta:
        ordering = ['full_name']


# ─────────────────────────────────────────────────────────────
# Company Profile
# ─────────────────────────────────────────────────────────────
class Company(models.Model):
    INDUSTRY_CHOICES = [
        ('Information Technology', 'Information Technology'),
        ('Software Products',      'Software Products'),
        ('Banking & Finance',      'Banking & Finance'),
        ('E-Commerce',             'E-Commerce'),
        ('Manufacturing',          'Manufacturing'),
        ('Consulting',             'Consulting'),
        ('Healthcare',             'Healthcare'),
        ('Education',              'Education'),
        ('Other',                  'Other'),
    ]

    user            = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company')
    company_name    = models.CharField(max_length=200)
    industry        = models.CharField(max_length=100, choices=INDUSTRY_CHOICES, blank=True)
    website         = models.URLField(blank=True, null=True)
    description     = models.TextField(blank=True, null=True)
    hr_contact_name = models.CharField(max_length=150, blank=True, null=True)
    hr_phone        = models.CharField(max_length=20, blank=True, null=True)
    is_approved     = models.BooleanField(default=False)   # admin must approve
    created_at      = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name

    class Meta:
        verbose_name_plural = 'Companies'
        ordering = ['company_name']


# ─────────────────────────────────────────────────────────────
# Job Posting
# ─────────────────────────────────────────────────────────────
class Job(models.Model):
    JOB_TYPE_CHOICES = [
        ('Full-Time',  'Full-Time'),
        ('Internship', 'Internship'),
        ('Contract',   'Contract'),
    ]
    STATUS_CHOICES = [
        ('pending',  'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('closed',   'Closed'),
    ]

    company              = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    title                = models.CharField(max_length=200)
    description          = models.TextField(blank=True, null=True)
    job_type             = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='Full-Time')
    location             = models.CharField(max_length=150, blank=True, null=True)
    salary_lpa           = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    min_cgpa             = models.DecimalField(max_digits=4, decimal_places=2, default=0.00)
    allowed_departments  = models.TextField(blank=True, null=True, help_text='Comma-separated. Leave blank for all.')
    deadline             = models.DateField(blank=True, null=True)
    openings             = models.IntegerField(default=1)
    status               = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    posted_at            = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} @ {self.company.company_name}"

    class Meta:
        ordering = ['-posted_at']


# ─────────────────────────────────────────────────────────────
# Job Application
# ─────────────────────────────────────────────────────────────
class Application(models.Model):
    STATUS_CHOICES = [
        ('applied',      'Applied'),
        ('shortlisted',  'Shortlisted'),
        ('selected',     'Selected'),
        ('rejected',     'Rejected'),
    ]

    job        = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    student    = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='applications')
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_at = models.DateTimeField(auto_now_add=True)
    remarks    = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.student.full_name} → {self.job.title}"

    class Meta:
        unique_together = ('job', 'student')   # prevent duplicate applications
        ordering = ['-applied_at']


# ─────────────────────────────────────────────────────────────
# Placement (confirmed offer)
# ─────────────────────────────────────────────────────────────
class Placement(models.Model):
    application  = models.OneToOneField(Application, on_delete=models.CASCADE)
    student      = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='placements')
    company      = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='placements')
    job          = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='placements')
    package_lpa  = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    offer_date   = models.DateField(blank=True, null=True)
    joining_date = models.DateField(blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.full_name} placed at {self.company.company_name}"

    class Meta:
        ordering = ['-created_at']
