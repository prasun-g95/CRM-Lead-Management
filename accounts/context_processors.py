def portal_user_check(request):
    """
    Makes is_portal_user available in every template.
    True = customer/lead user
    False = admin or salesperson
    """
    is_portal = False

    if request.user.is_authenticated:
        try:
            request.user.lead_portal
            is_portal = True
        except Exception:
            is_portal = False

    return {
        'is_portal_user': is_portal
    }