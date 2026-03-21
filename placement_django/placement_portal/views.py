# ============================================================
# placement_portal/views.py
# All views for the Placement Management System
# ============================================================

from django.shortcuts          import render, redirect, get_object_or_404
from django.contrib.auth       import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib            import messages
from django.db.models          import Count, Avg, Max, Min, Q
from django.utils              import timezone
from django.http               import HttpResponseForbidden
from django.conf               import settings
from functools                 import wraps
from datetime                  import date
import requests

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
        user = User.objects.create_user(
            username   = d['email'],
            email      = d['email'],
            password   = d['password'],
            first_name = d['full_name'].split()[0],
            last_name  = ' '.join(d['full_name'].split()[1:]) if len(d['full_name'].split()) > 1 else '',
        )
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
        student.user.delete()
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
    dept_stats = Placement.objects.values(
        'student__department'
    ).annotate(
        placed=Count('id'),
        avg_pkg=Avg('package_lpa')
    ).order_by('-placed')

    company_stats = Placement.objects.values(
        'company__company_name'
    ).annotate(
        hires=Count('id'),
        max_pkg=Max('package_lpa')
    ).order_by('-hires')[:10]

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


# ── Helper: Salary Format ────────────────────────────────────

def _format_salary(job):
    """JSearch API salary ko readable format mein convert karo."""
    min_s  = job.get('job_min_salary')
    max_s  = job.get('job_max_salary')
    period = job.get('job_salary_period') or ''

    if not min_s and not max_s:
        return 'Not Disclosed'

    if period == 'YEAR':
        if min_s and max_s:
            if min_s > 10000:
                min_l = round(min_s / 100000, 1)
                max_l = round(max_s / 100000, 1)
                return f"₹{min_l}–{max_l} LPA" if min_l >= 1 else f"${int(min_s):,}–${int(max_s):,}/yr"
            return f"${int(min_s):,}–${int(max_s):,}/yr"
        elif min_s:
            lpa = round(min_s / 100000, 1)
            return f"₹{lpa}+ LPA" if lpa >= 1 else f"${int(min_s):,}+/yr"

    elif period == 'MONTH':
        if min_s and max_s:
            return f"₹{int(min_s):,}–{int(max_s):,}/mo"
        return f"₹{int(min_s):,}+/mo" if min_s else 'Not Disclosed'

    elif period == 'HOUR':
        if min_s and max_s:
            return f"${min_s:.0f}–${max_s:.0f}/hr"
        return f"${min_s:.0f}+/hr" if min_s else 'Not Disclosed'

    return 'Not Disclosed'


# ── Student Jobs (College + API) ─────────────────────────────

@student_required
def student_jobs(request):
    student  = request.user.student
    today    = date.today()
    search_q = request.GET.get('q', '').strip()
    job_type = request.GET.get('type', '').strip()

    # ── 1. College Portal Jobs ───────────────────────────────
    college_jobs = Job.objects.filter(
        status='approved',
        min_cgpa__lte=student.cgpa,
    ).filter(
        Q(deadline__isnull=True) | Q(deadline__gte=today)
    ).select_related('company').order_by('-posted_at')

    # Search filter
    if search_q:
        college_jobs = college_jobs.filter(
            Q(title__icontains=search_q) |
            Q(company__company_name__icontains=search_q) |
            Q(location__icontains=search_q)
        )

    # Job type filter
    if job_type:
        college_jobs = college_jobs.filter(job_type=job_type)

    # Applied job IDs
    applied_ids = set(
        Application.objects.filter(student=student).values_list('job_id', flat=True)
    )

    # ── 2. JSearch API — Real World Jobs ────────────────────
    external_jobs = []
    api_error     = None

    try:
        # Smart query banao
        if search_q:
            query = f"{search_q} jobs India"
        elif student.skills:
            top_skill = student.skills.split(',')[0].strip()
            query = f"{top_skill} {student.department} jobs India"
        else:
            query = f"{student.department} fresher jobs India"

        # Employment type map
        emp_map  = {'Full-Time': 'FULLTIME', 'Internship': 'INTERN'}
        emp_type = emp_map.get(job_type, '')

        headers = {
            "X-RapidAPI-Key":  getattr(settings, 'JSEARCH_API_KEY', ''),
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
        }
        params = {
            "query":       query,
            "page":        "1",
            "num_pages":   "1",
            "country":     "in",
            "date_posted": "month",
        }
        if emp_type:
            params["employment_types"] = emp_type

        resp = requests.get(
            "https://jsearch.p.rapidapi.com/search",
            headers=headers,
            params=params,
            timeout=8
        )

        if resp.status_code == 200:
            for job in resp.json().get('data', [])[:12]:
                # Job type display
                emp_types = job.get('job_employment_types', [])
                if   'FULLTIME'    in emp_types: disp_type = 'Full-Time'
                elif 'INTERN'      in emp_types: disp_type = 'Internship'
                elif 'PARTTIME'    in emp_types: disp_type = 'Part-Time'
                elif 'CONTRACTOR'  in emp_types: disp_type = 'Contract'
                else: disp_type = job.get('job_employment_type', 'Full-Time')

                # Location
                city  = job.get('job_city') or ''
                state = job.get('job_state') or ''
                loc   = f"{city}, {state}" if city and state else city or job.get('job_country', 'India')

                # Description — clean
                desc = (job.get('job_description') or '').replace('\n', ' ').strip()
                desc = desc[:250] + '...' if len(desc) > 250 else desc

                external_jobs.append({
                    'title':       job.get('job_title', 'N/A'),
                    'company':     job.get('employer_name', 'N/A'),
                    'logo':        job.get('employer_logo', ''),
                    'location':    loc,
                    'job_type':    disp_type,
                    'salary':      _format_salary(job),
                    'description': desc,
                    'apply_link':  job.get('job_apply_link', '#'),
                    'posted_at':   job.get('job_posted_at', ''),
                    'is_remote':   job.get('job_is_remote', False),
                    'publisher':   job.get('job_publisher', ''),
                    'benefits':    job.get('job_benefits') or [],
                })

        elif resp.status_code == 429:
            api_error = "API daily limit khatam. Kal dobara try karo."
        elif resp.status_code == 403:
            api_error = "API Key galat hai. settings.py mein JSEARCH_API_KEY check karo."
        else:
            api_error = f"API Error {resp.status_code}. College jobs dekho abhi."

    except requests.exceptions.Timeout:
        api_error = "External jobs timeout. College jobs dekho."
    except requests.exceptions.ConnectionError:
        api_error = "Connection issue. College jobs dekho."
    except Exception:
        api_error = "External jobs abhi available nahi hain."

    return render(request, 'placement/student_jobs.html', {
        'college_jobs':   college_jobs,
        'external_jobs':  external_jobs,
        'student':        student,
        'applied_ids':    applied_ids,
        'search_q':       search_q,
        'job_type':       job_type,
        'api_error':      api_error,
        'total_college':  college_jobs.count(),
        'total_external': len(external_jobs),
    })


@student_required
def student_apply(request, pk):
    if request.method == 'POST':
        student = request.user.student
        job     = get_object_or_404(Job, pk=pk, status='approved')

        if float(student.cgpa) < float(job.min_cgpa):
            messages.error(request, 'You are not eligible for this job.')
            return redirect('student_jobs')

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

    if application.job.company != request.user.company:
        return HttpResponseForbidden()

    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, instance=application)
        if form.is_valid():
            app = form.save()

            if app.status == 'selected':
                package = request.POST.get('package_lpa') or None
                Placement.objects.get_or_create(
                    application=app,
                    defaults={
                        'student':     app.student,
                        'company':     app.job.company,
                        'job':         app.job,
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