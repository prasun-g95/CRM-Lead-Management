from django import forms
from .models import Lead, LeadActivity


class LeadForm(forms.ModelForm):

    class Meta:
        model = Lead
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'company', 'status', 'source', 'notes', 'assigned_to'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter first name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter last name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number'
            }),
            'company': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter company name'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'source': forms.Select(attrs={
                'class': 'form-select'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Add any notes about this lead...'
            }),
            'assigned_to': forms.Select(attrs={
                'class': 'form-select'
            }),
        }


class LeadActivityForm(forms.ModelForm):

    class Meta:
        model = LeadActivity
        fields = ['activity_type', 'description']
        widgets = {
            'activity_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describe what happened — e.g. Called the client, they are interested in Q3...'
            }),
        }



class LeadEmailForm(forms.Form):

    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email subject...'
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 6,
            'placeholder': 'Write your message here...'
        })
    )