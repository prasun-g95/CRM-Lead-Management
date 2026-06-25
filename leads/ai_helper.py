import anthropic
from django.conf import settings


def get_lead_priority(lead):
    """
    Takes a Lead object and asks Claude AI to suggest
    a priority level and reason.
    Returns a dictionary with 'priority' and 'reason'.
    """

    # Build a clear description of the lead for the AI
    lead_info = f"""
    Lead Name: {lead.first_name} {lead.last_name}
    Company: {lead.company or 'Not provided'}
    Status: {lead.get_status_display()}
    Source: {lead.get_source_display()}
    Notes: {lead.notes or 'No notes available'}
    Created: {lead.created_at.strftime('%d %B %Y')}
    """

    # The instruction we give to Claude
    prompt = f"""
    You are a CRM assistant helping a sales team prioritise leads.

    Here is the information about a lead:
    {lead_info}

    Based on this information, suggest a priority level for following up
    with this lead.

    Reply in exactly this format and nothing else:
    PRIORITY: [High / Medium / Low]
    REASON: [One sentence explaining why]
    """

    try:
        # Create the Anthropic client
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

        # Send the request to Claude
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=150,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        # Get the text response from Claude
        response_text = message.content[0].text.strip()

        # Parse the response
        lines = response_text.split('\n')
        priority = 'Medium'
        reason = 'Unable to determine reason.'

        for line in lines:
            if line.startswith('PRIORITY:'):
                priority = line.replace('PRIORITY:', '').strip()
            elif line.startswith('REASON:'):
                reason = line.replace('REASON:', '').strip()

        return {
            'priority': priority,
            'reason': reason,
            'success': True
        }

    except Exception as e:
        # If anything goes wrong, return a safe default
        return {
            'priority': 'Unknown',
            'reason': 'AI analysis unavailable at this time.',
            'success': False,
            'error': str(e)
        }