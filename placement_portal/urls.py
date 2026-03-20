# placement_portal/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # ── Public ──────────────────────────────────────────────
    path('',                        views.index,             name='index'),
    path('login/',                  views.user_login,        name='login'),
    path('logout/',                 views.user_logout,       name='logout'),
    path('register/student/',       views.register_student,  name='register_student'),
    path('register/company/',       views.register_company,  name='register_company'),

    # ── Dashboard router ─────────────────────────────────────
    path('dashboard/',              views.dashboard,         name='dashboard'),

    # ── Admin ────────────────────────────────────────────────
    path('admin-panel/',                         views.admin_dashboard,        name='admin_dashboard'),
    path('admin-panel/students/',                views.admin_students,         name='admin_students'),
    path('admin-panel/students/delete/<int:pk>/',views.admin_delete_student,   name='admin_delete_student'),
    path('admin-panel/companies/',               views.admin_companies,        name='admin_companies'),
    path('admin-panel/companies/approve/<int:pk>/', views.admin_approve_company, name='admin_approve_company'),
    path('admin-panel/companies/reject/<int:pk>/',  views.admin_reject_company,  name='admin_reject_company'),
    path('admin-panel/jobs/',                    views.admin_jobs,             name='admin_jobs'),
    path('admin-panel/jobs/approve/<int:pk>/',   views.admin_approve_job,      name='admin_approve_job'),
    path('admin-panel/jobs/reject/<int:pk>/',    views.admin_reject_job,       name='admin_reject_job'),
    path('admin-panel/report/',                  views.admin_report,           name='admin_report'),

    # ── Student ──────────────────────────────────────────────
    path('student/dashboard/',      views.student_dashboard,    name='student_dashboard'),
    path('student/profile/',        views.student_profile,      name='student_profile'),
    path('student/jobs/',           views.student_jobs,         name='student_jobs'),
    path('student/apply/<int:pk>/', views.student_apply,        name='student_apply'),
    path('student/applications/',   views.student_applications, name='student_applications'),

    # ── Company ──────────────────────────────────────────────
    path('company/dashboard/',                       views.company_dashboard,          name='company_dashboard'),
    path('company/jobs/',                            views.company_jobs,               name='company_jobs'),
    path('company/jobs/post/',                       views.company_post_job,           name='company_post_job'),
    path('company/applications/<int:pk>/',           views.company_applications,       name='company_applications'),
    path('company/applications/update/<int:pk>/',    views.company_update_application, name='company_update_application'),
]
