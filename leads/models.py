from django.db import models
from django.contrib.auth.models import User


class Lead(models.Model):

    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('qualified', 'Qualified'),
        ('lost', 'Lost'),
        ('converted', 'Converted'),
    ]

    SOURCE_CHOICES = [
        ('website', 'Website'),
        ('referral', 'Referral'),
        ('social_media', 'Social Media'),
        ('cold_call', 'Cold Call'),
        ('email_campaign', 'Email Campaign'),
        ('other', 'Other'),
    ]

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=200, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new'
    )
    source = models.CharField(
        max_length=50,
        choices=SOURCE_CHOICES,
        default='website'
    )
    notes = models.TextField(blank=True)
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='leads'
    )

    portal_user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='lead_portal')



    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if self.pk:
            try:
                old_lead = Lead.objects.get(pk=self.pk)
                if old_lead.status != self.status:
                    self._status_changed = True
                    self._old_status = old_lead.status
                else:
                    self._status_changed = False
            except Lead.DoesNotExist:
                self._status_changed = False
        else:
            self._status_changed = False

        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Lead'
        verbose_name_plural = 'Leads'

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.company}"
     
class LeadActivity(models.Model):

    ACTIVITY_TYPES = [
        ('note', 'Note Added'),
        ('call', 'Call Made'),
        ('email', 'Email Sent'),
        ('meeting', 'Meeting Scheduled'),
        ('status', 'Status Changed'),
        ('follow_up', 'Follow Up'),
    ]

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='activities')

    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES, default='note')
    description = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activities')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.activity_type} on {self.lead} by {self.created_by}"
    

class LeadStatusHistory(models.Model):

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='status_changes')
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']

    def __str__(self):
        return f"{self.lead} - {self.old_status} - {self.new_status}"