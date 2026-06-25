from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages


@login_required
def portal_home(request):

    # Make sure this user is actually a portal user
    try:
        lead = request.user.lead_portal
    except Exception:
        messages.error(
            request,
            'You do not have a portal account.'
        )
        return redirect('/accounts/login/')

    context = {
        'lead': lead,
    }
    return render(request, 'portal/portal_home.html', context)