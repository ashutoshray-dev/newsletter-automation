"""Centralised configuration for the newsletter pipeline.

All values that are currently hard‑coded in *app.py* live here so the
module stays tidy and tests can import the same constants.
"""

# YouTube channel from which videos are scraped
YOUTUBE_CHANNEL_ID: str = "UCLKPca3kwwd-B59HNr-_lvA"

# Email campaign details (used by SendNode)
SENDER_NAME: str = "PersonalLabs"
SENDER_EMAIL: str = "krupque@gmail.com"
CAMPAIGN_SUBJECT: str = "Today's AI Insights"
MAIL_LIST_IDS = [2]  # Brevo list IDs – keep as a list for future expansion

# Default reference time used by the scraper tests – the live code prints
# the current time, but tests pin a deterministic reference.
DEFAULT_REFERENCE_TIME: str = "2026-10-09 21:00:00"
