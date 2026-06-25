from django.shortcuts import render, redirect
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from leads.models import Lead
import json


@login_required
def dashboard(request):


     # Portal users should not see the dashboard
    # Redirect them to their portal page
    try:
        request.user.lead_portal
        return redirect('/portal/')
    except:
        pass

    # --- TOTAL COUNTS ---
    total_leads = Lead.objects.count()

    # --- STATUS BREAKDOWN ---
    status_counts = Lead.objects.values('status').annotate(
        count=Count('id')
    )
    status_data = {
        item['status']: item['count'] for item in status_counts
    }

    new_leads       = status_data.get('new', 0)
    contacted_leads = status_data.get('contacted', 0)
    qualified_leads = status_data.get('qualified', 0)
    converted_leads = status_data.get('converted', 0)
    lost_leads      = status_data.get('lost', 0)

    # --- CONVERSION RATE ---
    if total_leads > 0:
        conversion_rate = round(
            (converted_leads / total_leads) * 100, 1
        )
    else:
        conversion_rate = 0

    # --- SOURCE BREAKDOWN ---
    source_counts = Lead.objects.values('source').annotate(
        count=Count('id')
    ).order_by('-count')

    # --- RECENT LEADS ---
    recent_leads = Lead.objects.select_related(
        'assigned_to'
    ).order_by('-created_at')[:5]

    # --- CHART DATA ---
    # Bar chart — leads by status
    # We convert Python data into JSON so JavaScript can read it
    status_chart_labels = [
        'New', 'Contacted', 'Qualified', 'Converted', 'Lost'
    ]
    status_chart_data = [
        new_leads, contacted_leads, qualified_leads,
        converted_leads, lost_leads
    ]

    # Pie chart — leads by source
    source_chart_labels = []
    source_chart_data   = []
    for item in source_counts:
        # Make the label readable — 'social_media' becomes 'Social Media'
        label = item['source'].replace('_', ' ').title()
        source_chart_labels.append(label)
        source_chart_data.append(item['count'])

    context = {
        'total_leads':      total_leads,
        'new_leads':        new_leads,
        'contacted_leads':  contacted_leads,
        'qualified_leads':  qualified_leads,
        'converted_leads':  converted_leads,
        'lost_leads':       lost_leads,
        'conversion_rate':  conversion_rate,
        'source_counts':    source_counts,
        'recent_leads':     recent_leads,

        # Chart data as JSON strings
        'status_chart_labels': json.dumps(status_chart_labels),
        'status_chart_data':   json.dumps(status_chart_data),
        'source_chart_labels': json.dumps(source_chart_labels),
        'source_chart_data':   json.dumps(source_chart_data),
    }
    return render(request, 'dashboard/dashboard.html', context)