from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.core.mail import send_mail
from django.conf import settings as django_settings

import csv
import json

from .models import Lead, LeadActivity, LeadStatusHistory
from .forms import LeadForm, LeadActivityForm, LeadEmailForm
from .ai_helper import get_lead_priority


# ─────────────────────────────────────────
# HELPER — Block portal users from CRM
# ─────────────────────────────────────────

def block_portal_users(view_func):
    """
    Decorator that blocks portal/lead users
    from accessing CRM views.
    Redirects them to /portal/ instead.
    """
    def wrapper(request, *args, **kwargs):
        try:
            request.user.lead_portal
            messages.error(
                request,
                'You do not have permission to access this page.'
            )
            return redirect('/portal/')
        except Exception:
            pass
        return view_func(request, *args, **kwargs)
    return wrapper


# ─────────────────────────────────────────
# LEAD LIST
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_list(request):

    # Role based — admin sees all, salesperson sees own
    if request.user.is_staff:
        leads = Lead.objects.all()
    else:
        leads = Lead.objects.filter(assigned_to=request.user)

    # Search
    search_query = request.GET.get('search', '').strip()
    if search_query:
        leads = leads.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)  |
            Q(email__icontains=search_query)      |
            Q(phone__icontains=search_query)      |
            Q(company__icontains=search_query)
        )

    # Status filter
    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        leads = leads.filter(status=status_filter)

    # Source filter
    source_filter = request.GET.get('source', '').strip()
    if source_filter:
        leads = leads.filter(source=source_filter)

    # Assigned filter — admin only
    assigned_filter = request.GET.get('assigned', '').strip()
    if assigned_filter and request.user.is_staff:
        if assigned_filter == 'unassigned':
            leads = leads.filter(assigned_to=None)
        else:
            leads = leads.filter(assigned_to__id=assigned_filter)

    # Pagination
    paginator = Paginator(leads, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # All users for assignment filter — admin only
    from django.contrib.auth.models import User
    all_users = User.objects.filter(
        is_active=True
    ).order_by('username') if request.user.is_staff else None

    context = {
        'leads':           page_obj,
        'search_query':    search_query,
        'status_filter':   status_filter,
        'source_filter':   source_filter,
        'assigned_filter': assigned_filter,
        'total_leads':     leads.count(),
        'status_choices':  Lead.STATUS_CHOICES,
        'source_choices':  Lead.SOURCE_CHOICES,
        'all_users':       all_users,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(
            request,
            'leads/lead_table_partial.html',
            context
        )

    return render(request, 'leads/lead_list.html', context)


# ─────────────────────────────────────────
# LEAD ADD
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_add(request):
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lead added successfully.')
            return redirect('leads:lead_list')
    else:
        form = LeadForm()

    return render(request, 'leads/lead_add.html', {'form': form})


# ─────────────────────────────────────────
# LEAD DETAIL
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_detail(request, pk):
    lead = get_object_or_404(Lead, pk=pk)

    # Normal user cannot view other people's leads
    if not request.user.is_staff and lead.assigned_to != request.user:
        messages.error(
            request,
            'You do not have permission to view this lead.'
        )
        return redirect('leads:lead_list')

    # Handle activity form
    if request.method == 'POST':
        activity_form = LeadActivityForm(request.POST)
        if activity_form.is_valid():
            activity = activity_form.save(commit=False)
            activity.lead = lead
            activity.created_by = request.user
            activity.save()
            messages.success(request, 'Activity added successfully!')
            return redirect('leads:lead_detail', pk=lead.pk)
    else:
        activity_form = LeadActivityForm()

    activities = lead.activities.select_related('created_by').all()
    status_history = lead.status_history.select_related('changed_by').all()

    context = {
        'lead':           lead,
        'activity_form':  activity_form,
        'activities':     activities,
        'status_history': status_history,
    }
    return render(request, 'leads/lead_detail.html', context)


# ─────────────────────────────────────────
# LEAD EDIT
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_edit(request, pk):
    lead = get_object_or_404(Lead, pk=pk)

    if not request.user.is_staff and lead.assigned_to != request.user:
        messages.error(
            request,
            'You do not have permission to edit this lead.'
        )
        return redirect('leads:lead_list')

    if request.method == 'POST':
        form = LeadForm(request.POST, instance=lead)
        if form.is_valid():
            updated_lead = form.save()

            if getattr(updated_lead, '_status_changed', False):
                LeadStatusHistory.objects.create(
                    lead=updated_lead,
                    old_status=updated_lead._old_status,
                    new_status=updated_lead.status,
                    changed_by=request.user
                )

            messages.success(
                request,
                f'Lead "{lead.first_name} {lead.last_name}" '
                f'updated successfully!'
            )
            return redirect('leads:lead_detail', pk=lead.pk)
    else:
        form = LeadForm(instance=lead)

    context = {'form': form, 'lead': lead}
    return render(request, 'leads/lead_edit.html', context)


# ─────────────────────────────────────────
# LEAD DELETE
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_delete(request, pk):
    lead = get_object_or_404(Lead, pk=pk)

    if not request.user.is_staff:
        messages.error(
            request,
            'Only administrators can delete leads.'
        )
        return redirect('leads:lead_list')

    if request.method == 'POST':
        name = f"{lead.first_name} {lead.last_name}"
        lead.delete()
        messages.success(request, f'Lead "{name}" has been deleted.')
        return redirect('leads:lead_list')

    return render(
        request,
        'leads/lead_confirm_delete.html',
        {'lead': lead}
    )


# ─────────────────────────────────────────
# LEAD DELETE — AJAX
# ─────────────────────────────────────────

@login_required
def lead_delete_ajax(request, pk):

    if not request.user.is_staff:
        return JsonResponse(
            {'success': False, 'message': 'Permission denied.'},
            status=403
        )

    if request.method == 'POST':
        lead = get_object_or_404(Lead, pk=pk)
        name = f"{lead.first_name} {lead.last_name}"
        lead.delete()
        return JsonResponse({
            'success': True,
            'message': f'Lead "{name}" deleted successfully.'
        })

    return JsonResponse({'success': False}, status=400)


# ─────────────────────────────────────────
# LEAD AI PRIORITY
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_ai_priority(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    ai_result = get_lead_priority(lead)
    context = {
        'lead':      lead,
        'ai_result': ai_result,
    }
    return render(request, 'leads/lead_ai_priority.html', context)


# ─────────────────────────────────────────
# EXPORT CSV
# ─────────────────────────────────────────

@login_required
@block_portal_users
def export_leads_csv(request):

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="leads.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'First Name', 'Last Name', 'Email', 'Phone',
        'Company', 'Status', 'Source', 'Assigned To',
        'Notes', 'Created Date',
    ])

    if request.user.is_staff:
        leads = Lead.objects.all()
    else:
        leads = Lead.objects.filter(assigned_to=request.user)

    search_query = request.GET.get('search', '').strip()
    if search_query:
        leads = leads.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)  |
            Q(email__icontains=search_query)      |
            Q(phone__icontains=search_query)      |
            Q(company__icontains=search_query)
        )

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        leads = leads.filter(status=status_filter)

    source_filter = request.GET.get('source', '').strip()
    if source_filter:
        leads = leads.filter(source=source_filter)

    assigned_filter = request.GET.get('assigned', '').strip()
    if assigned_filter and request.user.is_staff:
        if assigned_filter == 'unassigned':
            leads = leads.filter(assigned_to=None)
        else:
            leads = leads.filter(assigned_to__id=assigned_filter)

    for lead in leads:
        writer.writerow([
            lead.first_name,
            lead.last_name,
            lead.email,
            lead.phone or '',
            lead.company or '',
            lead.get_status_display(),
            lead.get_source_display(),
            lead.assigned_to.username if lead.assigned_to else 'Unassigned',
            lead.notes or '',
            lead.created_at.strftime('%d %b %Y'),
        ])

    return response


# ─────────────────────────────────────────
# EMAIL LEAD
# ─────────────────────────────────────────

@login_required
@block_portal_users
def lead_email(request, pk):
    lead = get_object_or_404(Lead, pk=pk)

    if not request.user.is_staff and lead.assigned_to != request.user:
        messages.error(
            request,
            'You do not have permission to email this lead.'
        )
        return redirect('leads:lead_list')

    if request.method == 'POST':
        form = LeadEmailForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=django_settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[lead.email],
                    fail_silently=False,
                )

                LeadActivity.objects.create(
                    lead=lead,
                    activity_type='email',
                    description=f'Email sent — Subject: {subject}',
                    created_by=request.user
                )

                messages.success(
                    request,
                    f'Email sent to {lead.email} successfully!'
                )
                return redirect('leads:lead_detail', pk=lead.pk)

            except Exception as e:
                messages.error(
                    request,
                    f'Failed to send email. Error: {str(e)}'
                )
    else:
        form = LeadEmailForm(initial={
            'subject': f'Following up — {lead.first_name} {lead.last_name}'
        })

    context = {
        'lead': lead,
        'form': form,
    }
    return render(request, 'leads/lead_email.html', context)


# ─────────────────────────────────────────
# LEAD ASSIGN — AJAX
# ─────────────────────────────────────────

@login_required
def lead_assign(request, pk):

    if not request.user.is_staff:
        return JsonResponse(
            {'success': False, 'message': 'Permission denied.'},
            status=403
        )

    if request.method == 'POST':
        lead = get_object_or_404(Lead, pk=pk)

        from django.contrib.auth.models import User

        data = json.loads(request.body)
        user_id = data.get('user_id')

        if user_id == 'unassigned' or not user_id:
            lead.assigned_to = None
            assigned_name = 'Unassigned'
        else:
            try:
                user = User.objects.get(id=user_id)
                lead.assigned_to = user
                assigned_name = user.username
            except User.DoesNotExist:
                return JsonResponse(
                    {'success': False, 'message': 'User not found.'},
                    status=404
                )

        lead.save()

        LeadActivity.objects.create(
            lead=lead,
            activity_type='note',
            description=f'Lead assigned to {assigned_name}',
            created_by=request.user
        )

        return JsonResponse({
            'success':       True,
            'message':       f'Lead assigned to {assigned_name}',
            'assigned_name': assigned_name
        })

    return JsonResponse({'success': False}, status=400)