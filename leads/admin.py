from django.contrib import admin
from .models import Lead, LeadActivity, LeadStatusHistory


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = [
        'first_name', 'last_name', 'email',
        'company', 'status', 'source',
        'assigned_to', 'portal_user', 'created_at'
    ]
    list_filter = ['status', 'source', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'company']
    ordering = ['-created_at']

    # This tells Django admin to show ALL fields
    # including portal_user in the edit form
    fields = [
        'first_name', 'last_name', 'email', 'phone',
        'company', 'status', 'source', 'notes',
        'assigned_to', 'portal_user',
    ]


@admin.register(LeadActivity)
class LeadActivityAdmin(admin.ModelAdmin):
    list_display = [
        'lead', 'activity_type', 'created_by', 'created_at'
    ]
    list_filter = ['activity_type', 'created_at']


@admin.register(LeadStatusHistory)
class LeadStatusHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'lead', 'old_status', 'new_status',
        'changed_by', 'changed_at'
    ]