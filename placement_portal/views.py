# ============================================================
# placement_portal/views.py
# All views for the Placement Management System
# ============================================================

from django.shortcuts          import render, redirect, get_object_or_404
from django.contrib.auth       import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib            import messages
from django.db.models          import Count, Avg, Max, Min
from django.utils              import timezone
from django.http               import HttpResponseForbidden
from functools                 import wraps
from datetime                  import date

from .models  import Student, Company, Job, Application, Placement
from .forms   import (LoginForm, StudentRegistrationForm, CompanyRegistrationForm,
                      StudentProfileForm, JobPostForm, ApplicationStatusForm)


# ╔══════════════════════════════════════════════════════════╗
# ║                 ROLE DECORATORS                          ║
# ╚══════════════════════════════════════════════════════════╝

def student_required(f):
    @wraps(f)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, 'student'):
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return login_required(wrapper)

def company_required(f):
    @wraps(f)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, 'company'):
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return login_required(wrapper)

def admin_required(f):
    @wraps(f)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
        return f(request, *args, **kwargs)
    return login_required(wrapper)


# ╔══════════════════════════════════════════════════════════╗
# ║                  PUBLIC VIEWS                            ║
# ╚══════════════════════════════════════════════════════════╝

def index(request):
    """Landing page with live placement statistics."""
    context = {
        'total_students':  Student.objects.count(),
        'total_companies': Company.objects.filter(is_approved=True).count(),
        'total_placed':    Placement.objects.count(),
        'active_jobs':     Job.objects.filter(status='approved').count(),
    }
    return render(request, 'placement/index.html', context)


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email    = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        # Django uses username — we store email as username
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or email}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'placement/login.html')


def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('index')


def register_student(request):
    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        # Create Django User
        user = User.objects.create_user(
            username   = d['email'],
            email      = d['email'],
            password   = d['password'],
            first_name = d['full_name'].split()[0],
            last_name  = ' '.join(d['full_name'].split()[1:]) if len(d['full_name'].split()) > 1 else '',
        )
        # Create Student profile
        Student.objects.create(
            user        = user,
            full_name   = d['full_name'],
            roll_number = d['roll_number'],
            department  = d['department'],
            batch_year  = d['batch_year'],
            cgpa        = d['cgpa'],
            phone       = d['phone'],
        )
        messages.success(request, 'Registration successful! Please log in.')
        return redirect('login')

    return render(request, 'placement/register_student.html', {'form': form})


def register_company(request):
    form = CompanyRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        user = User.objects.create_user(
            username   = d['email'],
            email      = d['email'],
            password   = d['password'],
            first_name = d['company_name'],
        )
        Company.objects.create(
            user            = user,
            company_name    = d['company_name'],
            industry        = d['industry'],
            website         = d['website'],
            description     = d['description'],
            hr_contact_name = d['hr_contact_name'],
            hr_phone        = d['hr_phone'],
        )
        messages.success(request, 'Company registered! Await admin approval before posting jobs.')
        return redirect('login')

    return render(request, 'placement/register_company.html', {'form': form})


# ── Dashboard router ─────────────────────────────────────────

@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    elif hasattr(request.user, 'student'):
        return redirect('student_dashboard')
    elif hasattr(request.user, 'company'):
        return redirect('company_dashboard')
    return redirect('index')


# ╔══════════════════════════════════════════════════════════╗
# ║                   ADMIN VIEWS                            ║
# ╚══════════════════════════════════════════════════════════╝

@admin_required
def admin_dashboard(request):
    recent_placements = Placement.objects.select_related(
        'student', 'company', 'job'
    ).order_by('-created_at')[:5]

    context = {
        'total_students':    Student.objects.count(),
        'total_companies':   Company.objects.filter(is_approved=True).count(),
        'total_placed':      Placement.objects.count(),
        'pending_jobs':      Job.objects.filter(status='pending').count(),
        'pending_companies': Company.objects.filter(is_approved=False).count(),
        'recent_placements': recent_placements,
    }
    return render(request, 'placement/admin_dashboard.html', context)


@admin_required
def admin_students(request):
    search   = request.GET.get('search', '')
    students = Student.objects.select_related('user').all()
    if search:
        students = students.filter(
            full_name__icontains=search
        ) | students.filter(
            roll_number__icontains=search
        ) | students.filter(
            department__icontains=search
        )
    return render(request, 'placement/admin_students.html',
                  {'students': students, 'search': search})


@admin_required
def admin_delete_student(request, pk):
    if request.method == 'POST':
        student = get_object_or_404(Student, pk=pk)
        student.user.delete()   # cascades to student
        messages.success(request, 'Student deleted.')
    return redirect('admin_students')


@admin_required
def admin_companies(request):
    companies = Company.objects.select_related('user').all().order_by('-created_at')
    return render(request, 'placement/admin_companies.html', {'companies': companies})


@admin_required
def admin_approve_company(request, pk):
    if request.method == 'POST':
        company = get_object_or_404(Company, pk=pk)
        company.is_approved = True
        company.save()
        messages.success(request, f'{company.company_name} approved.')
    return redirect('admin_companies')


@admin_required
def admin_reject_company(request, pk):
    if request.method == 'POST':
        company = get_object_or_404(Company, pk=pk)
        company.is_approved = False
        company.save()
        messages.warning(request, f'{company.company_name} access revoked.')
    return redirect('admin_companies')


@admin_required
def admin_jobs(request):
    jobs = Job.objects.select_related('company').all()
    return render(request, 'placement/admin_jobs.html',
                  {'jobs': jobs, 'today': date.today()})


@admin_required
def admin_approve_job(request, pk):
    if request.method == 'POST':
        job = get_object_or_404(Job, pk=pk)
        job.status = 'approved'
        job.save()
        messages.success(request, 'Job approved and visible to students.')
    return redirect('admin_jobs')


@admin_required
def admin_reject_job(request, pk):
    if request.method == 'POST':
        job = get_object_or_404(Job, pk=pk)
        job.status = 'rejected'
        job.save()
        messages.warning(request, 'Job posting rejected.')
    return redirect('admin_jobs')


@admin_required
def admin_report(request):
    # Placements by department
    dept_stats = Placement.objects.values(
        'student__department'
    ).annotate(
        placed=Count('id'),
        avg_pkg=Avg('package_lpa')
    ).order_by('-placed')

    # Top companies
    company_stats = Placement.objects.values(
        'company__company_name'
    ).annotate(
        hires=Count('id'),
        max_pkg=Max('package_lpa')
    ).order_by('-hires')[:10]

    # Overall summary
    summary = Placement.objects.aggregate(
        total=Count('id'),
        avg_pkg=Avg('package_lpa'),
        max_pkg=Max('package_lpa'),
        min_pkg=Min('package_lpa'),
    )

    context = {
        'dept_stats':    list(dept_stats),
        'company_stats': list(company_stats),
        'summary':       summary,
    }
    return render(request, 'placement/admin_report.html', context)


# ╔══════════════════════════════════════════════════════════╗
# ║                  STUDENT VIEWS                           ║
# ╚══════════════════════════════════════════════════════════╝

@student_required
def student_dashboard(request):
    student = request.user.student
    apps    = Application.objects.filter(student=student)

    app_summary = {
        'applied':     apps.filter(status='applied').count(),
        'shortlisted': apps.filter(status='shortlisted').count(),
        'selected':    apps.filter(status='selected').count(),
        'rejected':    apps.filter(status='rejected').count(),
    }
    recent_apps = apps.select_related('job__company').order_by('-applied_at')[:5]
    placement   = Placement.objects.filter(student=student).select_related('company', 'job').first()

    return render(request, 'placement/student_dashboard.html', {
        'student':     student,
        'app_summary': app_summary,
        'recent_apps': recent_apps,
        'placement':   placement,
    })


@student_required
def student_profile(request):
    student = request.user.student
    form    = StudentProfileForm(request.POST or None, request.FILES or None, instance=student)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('student_profile')

    return render(request, 'placement/student_profile.html',
                  {'student': student, 'form': form})


@student_required
def student_jobs(request):
    student = request.user.student
    today   = date.today()

    # Jobs student is eligible for (deadline is null OR in the future)
    from django.db.models import Q
    jobs = Job.objects.filter(
        status='approved',
        min_cgpa__lte=student.cgpa,
    ).filter(
        Q(deadline__isnull=True) | Q(deadline__gte=today)
    ).select_related('company').order_by('-posted_at')

    # Mark which ones the student already applied for
    applied_ids = set(
        Application.objects.filter(student=student).values_list('job_id', flat=True)
    )

    return render(request, 'placement/student_jobs.html', {
        'jobs':        jobs,
        'student':     student,
        'applied_ids': applied_ids,
    })


@student_required
def student_apply(request, pk):
    if request.method == 'POST':
        student = request.user.student
        job     = get_object_or_404(Job, pk=pk, status='approved')

        # Check eligibility
        if float(student.cgpa) < float(job.min_cgpa):
            messages.error(request, 'You are not eligible for this job.')
            return redirect('student_jobs')

        # Prevent duplicate application
        if Application.objects.filter(job=job, student=student).exists():
            messages.warning(request, 'You have already applied for this job.')
            return redirect('student_jobs')

        Application.objects.create(job=job, student=student)
        messages.success(request, f'Application submitted for {job.title}!')

    return redirect('student_jobs')


@student_required
def student_applications(request):
    student = request.user.student
    apps = Application.objects.filter(student=student).select_related(
        'job__company'
    ).order_by('-applied_at')
    return render(request, 'placement/student_applications.html', {'apps': apps})


# ╔══════════════════════════════════════════════════════════╗
# ║                  COMPANY VIEWS                           ║
# ╚══════════════════════════════════════════════════════════╝

@company_required
def company_dashboard(request):
    company = request.user.company
    jobs    = Job.objects.filter(company=company).annotate(app_count=Count('applications'))

    context = {
        'company':        company,
        'total_jobs':     jobs.count(),
        'total_apps':     Application.objects.filter(job__company=company).count(),
        'total_selected': Application.objects.filter(job__company=company, status='selected').count(),
        'recent_jobs':    jobs.order_by('-posted_at')[:5],
    }
    return render(request, 'placement/company_dashboard.html', context)


@company_required
def company_post_job(request):
    company = request.user.company
    if not company.is_approved:
        messages.warning(request, 'Your company is pending admin approval.')
        return redirect('company_dashboard')

    form = JobPostForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        job = form.save(commit=False)
        job.company = company
        job.save()
        messages.success(request, 'Job posted! Awaiting admin approval.')
        return redirect('company_jobs')

    return render(request, 'placement/company_post_job.html',
                  {'form': form, 'company': company})


@company_required
def company_jobs(request):
    company = request.user.company
    jobs = Job.objects.filter(company=company).annotate(
        app_count=Count('applications')
    ).order_by('-posted_at')
    return render(request, 'placement/company_jobs.html',
                  {'jobs': jobs, 'company': company})


@company_required
def company_applications(request, pk):
    company = request.user.company
    job     = get_object_or_404(Job, pk=pk, company=company)

    applications = Application.objects.filter(job=job).select_related(
        'student__user'
    ).order_by('-student__cgpa')

    forms_map = {app.pk: ApplicationStatusForm(instance=app) for app in applications}

    return render(request, 'placement/company_applications.html', {
        'job':          job,
        'applications': applications,
        'forms_map':    forms_map,
        'company':      company,
    })


@company_required
def company_update_application(request, pk):
    application = get_object_or_404(Application, pk=pk)

    # Verify this application belongs to the company
    if application.job.company != request.user.company:
        return HttpResponseForbidden()

    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, instance=application)
        if form.is_valid():
            app = form.save()

            # If selected → create placement record
            if app.status == 'selected':
                package = request.POST.get('package_lpa') or None
                Placement.objects.get_or_create(
                    application=app,
                    defaults={
                        'student':    app.student,
                        'company':    app.job.company,
                        'job':        app.job,
                        'package_lpa': package,
                        'offer_date':  date.today(),
                    }
                )
                app.student.is_placed = True
                app.student.save()

            messages.success(request, 'Application status updated.')

    return redirect('company_applications', pk=application.job.pk)


# ── 404 handler ──────────────────────────────────────────────
def custom_404(request, exception):
    return render(request, 'placement/404.html', status=404)
