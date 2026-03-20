# ============================================================
# placement_portal/forms.py
# All Django Forms for the Placement Management System
# ============================================================

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import Student, Company, Job, Application


# ─────────────────────────────────────────────────────────────
# Custom Login Form (Bootstrap styled)
# ─────────────────────────────────────────────────────────────
class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'you@university.edu',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '••••••••',
        })
    )


# ─────────────────────────────────────────────────────────────
# Student Registration Form
# ─────────────────────────────────────────────────────────────
class StudentRegistrationForm(forms.Form):
    # User fields
    email    = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ravi@university.edu'}))
    password = forms.CharField(min_length=6, widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Min 6 characters'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repeat password'}))

    # Student profile fields
    full_name   = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ravi Kumar'}))
    roll_number = forms.CharField(max_length=50,  widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'MCA2024001'}))
    department  = forms.ChoiceField(choices=Student.DEPARTMENT_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    batch_year  = forms.ChoiceField(
        choices=[(y, y) for y in range(2022, 2029)],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    cgpa  = forms.DecimalField(max_digits=4, decimal_places=2, min_value=0, max_value=10,
                                widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '8.5', 'step': '0.01'}))
    phone = forms.CharField(max_length=20, required=False,
                             widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}))

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return cleaned

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean_roll_number(self):
        roll = self.cleaned_data['roll_number']
        if Student.objects.filter(roll_number=roll).exists():
            raise forms.ValidationError('This roll number is already registered.')
        return roll


# ─────────────────────────────────────────────────────────────
# Company Registration Form
# ─────────────────────────────────────────────────────────────
class CompanyRegistrationForm(forms.Form):
    # User fields
    email    = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'hr@company.com'}))
    password = forms.CharField(min_length=6, widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Min 6 characters'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repeat password'}))

    # Company fields
    company_name = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'TechCorp India Pvt. Ltd.'}))
    industry     = forms.ChoiceField(choices=[('', 'Select Industry')] + Company.INDUSTRY_CHOICES,
                                      widget=forms.Select(attrs={'class': 'form-select'}))
    website      = forms.URLField(required=False, widget=forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://company.com'}))
    hr_contact_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Anita Sharma'}))
    hr_phone        = forms.CharField(max_length=20,  required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}))
    description     = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief company description…'}))

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return cleaned

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email


# ─────────────────────────────────────────────────────────────
# Student Profile Update Form
# ─────────────────────────────────────────────────────────────
class StudentProfileForm(forms.ModelForm):
    class Meta:
        model  = Student
        fields = ['cgpa', 'skills', 'phone', 'address', 'resume']
        widgets = {
            'cgpa':    forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'max': '10'}),
            'skills':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Python, Java, SQL, React…'}),
            'phone':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'resume':  forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx'}),
        }


# ─────────────────────────────────────────────────────────────
# Job Posting Form (Company)
# ─────────────────────────────────────────────────────────────
class JobPostForm(forms.ModelForm):
    class Meta:
        model  = Job
        fields = ['title', 'description', 'job_type', 'location',
                  'salary_lpa', 'min_cgpa', 'allowed_departments', 'deadline', 'openings']
        widgets = {
            'title':               forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'e.g. Software Engineer'}),
            'description':         forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Role, responsibilities, skills required…'}),
            'job_type':            forms.Select(attrs={'class': 'form-select'}),
            'location':            forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Bengaluru, Remote, Hybrid…'}),
            'salary_lpa':          forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': '0', 'placeholder': '12.00'}),
            'min_cgpa':            forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0', 'max': '10', 'value': '6.0'}),
            'allowed_departments': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'MCA, B.Tech CSE (blank = all)'}),
            'deadline':            forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'openings':            forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }


# ─────────────────────────────────────────────────────────────
# Application Status Update Form (Company)
# ─────────────────────────────────────────────────────────────
class ApplicationStatusForm(forms.ModelForm):
    package_lpa = forms.DecimalField(
        required=False, max_digits=8, decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'step': '0.5', 'min': '0', 'placeholder': '12.0'})
    )

    class Meta:
        model  = Application
        fields = ['status', 'remarks']
        widgets = {
            'status':  forms.Select(attrs={'class': 'form-select form-select-sm'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'placeholder': 'Optional remarks…'}),
        }
