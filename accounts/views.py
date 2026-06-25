from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from leads.models import Lead
from django.db.models import Count


def is_portal_user(user):
    """
    Returns True if this user is a lead portal user.
    Returns False if they are admin or salesperson.
    """
    try:
        user.lead_portal
        return True
    except Exception:
        return False


def login_view(request):
    if request.user.is_authenticated:
        if is_portal_user(request.user):
            return redirect('/portal/')
        return redirect('/')

    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(
                request,
                username=username,
                password=password
            )
            if user is not None:
                login(request, user)

                # Portal user goes to portal page
                if is_portal_user(user):
                    messages.success(
                        request,
                        f'Welcome, {user.lead_portal.first_name}!'
                    )
                    return redirect('/portal/')

                # Admin or salesperson goes to dashboard
                messages.success(
                    request,
                    f'Welcome back, {username}!'
                )
                return redirect('/')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(
        request,
        'You have been logged out successfully.'
    )
    return redirect('/accounts/login/')


@login_required
def profile_view(request):

    # Portal users should not access profile page
    if is_portal_user(request.user):
        return redirect('/portal/')

    my_leads = Lead.objects.filter(assigned_to=request.user)
    total_assigned  = my_leads.count()
    new_count       = my_leads.filter(status='new').count()
    contacted_count = my_leads.filter(status='contacted').count()
    qualified_count = my_leads.filter(status='qualified').count()
    converted_count = my_leads.filter(status='converted').count()
    lost_count      = my_leads.filter(status='lost').count()

    if total_assigned > 0:
        personal_conversion = round(
            (converted_count / total_assigned) * 100, 1
        )
    else:
        personal_conversion = 0

    recent_my_leads = my_leads.order_by('-created_at')[:5]

    context = {
        'total_assigned':      total_assigned,
        'new_count':           new_count,
        'contacted_count':     contacted_count,
        'qualified_count':     qualified_count,
        'converted_count':     converted_count,
        'lost_count':          lost_count,
        'personal_conversion': personal_conversion,
        'recent_my_leads':     recent_my_leads,
    }
    return render(request, 'accounts/profile.html', context)