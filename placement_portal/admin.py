# placement_portal/admin.py
# Registers models with Django's built-in admin panel
# Access at: /admin/  with superuser credentials

from django.contrib import admin
from .models import Student, Company, Job, Application, Placement


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display  = ['full_name', 'roll_number', 'department', 'batch_year', 'cgpa', 'is_placed']
    list_filter   = ['department', 'batch_year', 'is_placed']
    search_fields = ['full_name', 'roll_number', 'user__email']
    ordering      = ['full_name']


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display  = ['company_name', 'industry', 'is_approved', 'created_at']
    list_filter   = ['is_approved', 'industry']
    search_fields = ['company_name']
    actions       = ['approve_companies']

    @admin.action(description='Approve selected companies')
    def approve_companies(self, request, queryset):
        queryset.update(is_approved=True)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display  = ['title', 'company', 'job_type', 'salary_lpa', 'status', 'posted_at']
    list_filter   = ['status', 'job_type']
    search_fields = ['title', 'company__company_name']
    actions       = ['approve_jobs', 'reject_jobs']

    @admin.action(description='Approve selected jobs')
    def approve_jobs(self, request, queryset):
        queryset.update(status='approved')

    @admin.action(description='Reject selected jobs')
    def reject_jobs(self, request, queryset):
        queryset.update(status='rejected')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display  = ['student', 'job', 'status', 'applied_at']
    list_filter   = ['status']
    search_fields = ['student__full_name', 'job__title']


@admin.register(Placement)
class PlacementAdmin(admin.ModelAdmin):
    list_display  = ['student', 'company', 'job', 'package_lpa', 'offer_date']
    search_fields = ['student__full_name', 'company__company_name']
    ordering      = ['-created_at']
