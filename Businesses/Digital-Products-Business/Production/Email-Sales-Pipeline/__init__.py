"""Email & Sales Pipeline.

Layered architecture for transactional email sending and sales tracking:
  1. Email Client — Resend API wrapper with HTML templates
  2. Sales Tracker — Gumroad API sales fetching + local store
  3. Sequence Engine — Post-purchase & lead nurturing automation
  4. Lead Manager — Customer/lead list management
  5. Email & Sales Log — Event logging, stats, analytics export

Usage:
    # Send a transactional email
    from email_client import EmailClient
    client = EmailClient()
    result = client.send(
        to="customer@example.com",
        subject="Welcome!",
        template="post_purchase_welcome",
        template_data={"product_name": "NSR Toolkit"},
    )

    # Track sales
    from sales_tracker import SalesTracker
    tracker = SalesTracker()
    sales = tracker.fetch_recent_sales()

    # Register a post-purchase sequence
    from email_sequences import SequenceEngine
    engine = SequenceEngine()
    engine.register_post_purchase(email="customer@example.com", product_permalink="nsr-toolkit")

    # Process due sequence steps
    results = engine.process_due_steps()

    # View stats
    from email_log import EmailSalesLog
    log = EmailSalesLog()
    stats = log.get_email_stats(days=7)

    # CLI
    # python cli.py email --to user@example.com --template lead_magnet_delivery
    # python cli.py sales-summary
    # python cli.py sequences-process
    # python cli.py validate
"""

from .email_client import EmailClient, validate_email_config, TEMPLATE_LABELS
from .sales_tracker import SalesTracker, validate_gumroad_config
from .email_sequences import SequenceEngine
from .lead_manager import LeadManager
from .email_log import EmailSalesLog

__all__ = [
    "EmailClient",
    "validate_email_config",
    "TEMPLATE_LABELS",
    "SalesTracker",
    "validate_gumroad_config",
    "SequenceEngine",
    "LeadManager",
    "EmailSalesLog",
]
