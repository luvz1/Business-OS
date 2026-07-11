"""CLI — Unified command-line interface for Email & Sales Pipeline.

Provides 9 subcommands covering email sending, sales tracking, sequences,
lead management, logging, and analytics export.

Usage:
    python cli.py email --to user@example.com --template lead_magnet_delivery
    python cli.py sales-summary
    python cli.py sequences-process
    python cli.py leads-list
    python cli.py stats --days 7
    python cli.py export
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# Load environment variables from project .env
_ENV_PATH = Path(__file__).resolve().parent.parent.parent.parent.parent / ".env"
try:
    from dotenv import load_dotenv
    if _ENV_PATH.exists():
        load_dotenv(str(_ENV_PATH))
except ImportError:
    pass

# Ensure package can resolve sibling imports
PM_DIR = Path(__file__).resolve().parent
if str(PM_DIR) not in sys.path:
    sys.path.insert(0, str(PM_DIR))

from email_client import EmailClient, validate_email_config, TEMPLATE_LABELS
from sales_tracker import SalesTracker, validate_gumroad_config
from email_sequences import SequenceEngine
from lead_manager import LeadManager
from email_log import EmailSalesLog


def _json_output(data: Any, indent: int = 2) -> str:
    """Format data as JSON string."""
    return json.dumps(data, indent=indent, default=str)


def cmd_email(args: argparse.Namespace) -> dict:
    """Send or preview a transactional email."""
    client = EmailClient()

    template_data = {}
    if args.to_name:
        template_data["customer_name"] = args.to_name
    if args.product:
        template_data["product_name"] = args.product.replace("-", " ").title()
        template_data["download_link"] = f"https://blueprintstudios.gumroad.com/l/{args.product}"
        template_data["checkout_link"] = f"https://blueprintstudios.gumroad.com/l/{args.product}"

    if args.preview:
        html = client.preview(args.template, template_data)
        print(html)
        return {"status": "preview", "template": args.template}

    if not args.to:
        return {"status": "error", "message": "--to is required for sending (use --preview to preview without sending)"}

    result = client.send(
        to=args.to,
        subject=args.subject or "",
        template=args.template or "generic",
        template_data=template_data,
    )

    if args.json:
        print(_json_output(result))
    else:
        status_icon = "[SENT]" if result.get("status") == "sent" else "[FAILED]"
        print(f"  {status_icon} Email to {args.to}")
        print(f"         Subject: {args.subject}")
        if result.get("message_id"):
            print(f"         ID:      {result['message_id']}")
        if result.get("error"):
            print(f"         Error:   {result['error']}")

    return result


def cmd_templates(args: argparse.Namespace) -> dict:
    """List available email templates."""
    templates = EmailClient.list_templates()
    if args.json:
        print(_json_output(templates))
    else:
        print("  Available Email Templates:")
        print()
        for key, label in templates.items():
            print(f"    {key:30s}  {label}")
    return {"templates": templates}


def cmd_sales_summary(args: argparse.Namespace) -> dict:
    """Fetch and display sales summary."""
    tracker = SalesTracker()

    if args.fetch:
        sales = tracker.fetch_recent_sales(limit=args.limit)
        print(f"  Fetched {len(sales)} recent sales from Gumroad")
        if args.json:
            print(_json_output(sales))
        return {"fetched": len(sales), "sales": sales}

    summary = tracker.get_summary()
    if args.json:
        print(_json_output(summary))
    else:
        print(f"  Sales Summary")
        print(f"  {'=' * 40}")
        print(f"  Total Sales:       {summary['total_sales']}")
        print(f"  Total Revenue:     ${summary['total_revenue']:.2f}")
        print(f"  Unique Customers:  {summary['total_unique_customers']}")
        print(f"  Paid Revenue:      ${summary['paid_revenue']:.2f}")
        print(f"  Free Downloads:    {summary['free_downloads']}")
        print()
        for permalink, prod in summary.get("products", {}).items():
            revenue = prod.get("total_revenue", 0)
            sales = prod.get("paid_sales", 0)
            customers = prod.get("unique_customers", 0)
            print(f"    {prod['name']:35s}  ${revenue:<7.2f}  {sales:3d} sales  {customers:2d} customers")

    return summary


def cmd_sales_daily(args: argparse.Namespace) -> dict:
    """Show daily sales breakdown."""
    tracker = SalesTracker()
    daily = tracker.get_daily_sales(days=args.days)

    if args.json:
        print(_json_output(daily))
    else:
        print(f"  Daily Sales (last {args.days} days)")
        print(f"  {'=' * 50}")
        total_rev = 0.0
        total_count = 0
        for d in daily:
            print(f"    {d['date']:12s}  ${d['revenue']:<7.2f}  {d['sales']:3d} sales  ({d['refunds']} refunds)")
            total_rev += d["revenue"]
            total_count += d["sales"]
        print(f"  {'-' * 50}")
        print(f"    {'Total':12s}  ${total_rev:<7.2f}  {total_count} sales")

    return {"daily": daily}


def cmd_sequences_register(args: argparse.Namespace) -> dict:
    """Register a new email sequence."""
    engine = SequenceEngine()

    if args.type == "post_purchase":
        seq_id = engine.register_post_purchase(
            email=args.email,
            product_permalink=args.product,
            customer_name=args.name or "",
        )
    elif args.type == "lead_magnet":
        seq_id = engine.register_lead_magnet(
            email=args.email,
            resource_permalink=args.product,
            customer_name=args.name or "",
        )
    elif args.type == "abandoned":
        seq_id = engine.register_abandoned_checkout(
            email=args.email,
            product_permalink=args.product,
            customer_name=args.name or "",
        )
    else:
        return {"status": "error", "message": f"Unknown sequence type: {args.type}"}

    result = {"status": "registered", "sequence_id": seq_id, "type": args.type, "email": args.email}

    if args.json:
        print(_json_output(result))
    else:
        print(f"  [REGISTERED] Sequence {seq_id} ({args.type}) for {args.email}")

    return result


def cmd_sequences_list(args: argparse.Namespace) -> dict:
    """List registered sequences."""
    engine = SequenceEngine()
    sequences = engine.list_sequences(
        status=args.status,
        seq_type=args.type,
        email=args.email,
        limit=args.limit,
    )

    if args.json:
        print(_json_output(sequences))
    else:
        print(f"  Sequences ({len(sequences)} found)")
        print(f"  {'=' * 60}")
        for seq in sequences:
            sent = seq.get("steps_sent", 0)
            total = seq.get("steps_total", 0)
            status = seq.get("status", "?")
            print(f"    #{seq['id']:4s}  {seq['type']:18s}  {status:10s}  {sent}/{total} steps  {seq['email']}")
            if seq.get("product_name"):
                print(f"               Product: {seq['product_name']}")

    return {"sequences": sequences, "count": len(sequences)}


def cmd_sequences_process(args: argparse.Namespace) -> dict:
    """Process all due sequence steps."""
    engine = SequenceEngine()
    results = engine.process_due_steps()

    sent = [r for r in results if r.get("status") == "sent"]
    failed = [r for r in results if r.get("status") == "failed"]

    if args.json:
        print(_json_output({"processed": len(results), "sent": len(sent), "failed": len(failed), "results": results}))
    else:
        print(f"  Processed {len(results)} due steps: {len(sent)} sent, {len(failed)} failed")
        for r in results:
            icon = "[SENT]" if r.get("status") == "sent" else "[FAIL]"
            print(f"    {icon} Step {r.get('step_id', '?')} -> {r.get('to', '?')}")

    return {"processed": len(results), "sent": len(sent), "failed": len(failed), "results": results}


def cmd_leads_add(args: argparse.Namespace) -> dict:
    """Add a new lead."""
    manager = LeadManager()
    lead = manager.add_lead(
        email=args.email,
        source=args.source or "manual",
        product=args.product or "",
        name=args.name or "",
        status=args.status or "lead",
        tags=args.tags.split(",") if args.tags else [],
    )

    if args.json:
        print(_json_output(lead))
    else:
        print(f"  [ADDED] {lead['email']} ({lead['status']})")

    return lead


def cmd_leads_list(args: argparse.Namespace) -> dict:
    """List leads with optional filters."""
    manager = LeadManager()
    leads = manager.list_leads(
        status=args.status,
        source=args.source,
        product=args.product,
        tag=args.tag,
        limit=args.limit,
    )

    if args.json:
        print(_json_output(leads))
    else:
        print(f"  Leads ({len(leads)} shown)")
        print(f"  {'=' * 60}")
        for lead in leads:
            products = ", ".join(lead.get("products", [])[:3])
            tags = ", ".join(lead.get("tags", [])[:3])
            eng = lead.get("engagement_score", 0)
            print(f"    {lead['email']:30s}  {lead['status']:12s}  eng:{eng:2d}  {products}")

    return {"leads": leads, "count": len(leads)}


def cmd_leads_stats(args: argparse.Namespace) -> dict:
    """Show lead statistics."""
    manager = LeadManager()
    stats = manager.get_stats()

    if args.json:
        print(_json_output(stats))
    else:
        print(f"  Lead Database Stats")
        print(f"  {'=' * 40}")
        print(f"  Total Leads:      {stats['total_leads']}")
        print(f"  Customers:        {stats['total_customers']}")
        print(f"  Subscribers:      {stats['total_subscribers']}")
        print(f"  Pure Leads:       {stats['total_leads_pure']}")
        print(f"  Avg Engagement:   {stats['avg_engagement']}")
        print()
        print(f"  By Source:")
        for source, count in sorted(stats.get("by_source", {}).items(), key=lambda x: -x[1]):
            print(f"    {source:25s}  {count}")
        print()
        print(f"  By Product:")
        for product, count in sorted(stats.get("by_product", {}).items(), key=lambda x: -x[1]):
            print(f"    {product:30s}  {count}")

    return stats


def cmd_stats(args: argparse.Namespace) -> dict:
    """Show email and sales statistics."""
    log = EmailSalesLog()

    email_stats = log.get_email_stats(days=args.days)
    sales_stats = log.get_sales_stats(days=args.days)
    errors = log.get_error_report(days=args.days)

    combined = {
        "email": email_stats,
        "sales": sales_stats,
        "errors_last_7d": len(errors),
    }

    if args.json:
        print(_json_output(combined))
    else:
        print(f"  Email & Sales Stats (last {args.days} days)")
        print(f"  {'=' * 50}")
        print(f"  Emails Sent:      {email_stats.get('sent', 0)}")
        print(f"  Emails Failed:    {email_stats.get('failed', 0)}")
        print(f"  Success Rate:     {email_stats.get('success_rate', 0)}%")
        print(f"  Sales:            {sales_stats.get('total_sales', 0)}")
        print(f"  Revenue:          ${sales_stats.get('total_revenue', 0.0):.2f}")
        print(f"  Refunds:          {sales_stats.get('refunds', 0)}")
        print(f"  Errors (7d):      {len(errors)}")
        print()
        print(f"  Email Templates:")
        for tmpl, count in sorted(email_stats.get("by_template", {}).items(), key=lambda x: -x[1]):
            print(f"    {tmpl:30s}  {count}")

    return combined


def cmd_export(args: argparse.Namespace) -> dict:
    """Export stats to Analytics directory."""
    log = EmailSalesLog()
    result = log.export_to_analytics(days=args.days or 30)

    if args.json:
        print(_json_output(result))
    else:
        print(f"  [EXPORTED] {result.get('path', '?')}")
        print(f"  Emails: {result.get('emails_exported', 0)}")
        print(f"  Sales:  {result.get('sales_exported', 0)}")

    return result


def cmd_validate(args: argparse.Namespace) -> dict:
    """Validate email and Gumroad configuration."""
    email_status = validate_email_config()
    gumroad_status = validate_gumroad_config()

    result = {
        "email": email_status,
        "gumroad": gumroad_status,
        "all_configured": email_status.get("configured", False) and gumroad_status.get("configured", False),
    }

    if args.json:
        print(_json_output(result))
    else:
        print(f"  Configuration Validation")
        print(f"  {'=' * 40}")
        print(f"  Email Client:")
        print(f"    Configured:     {email_status.get('configured', False)}")
        print(f"    From:           {email_status.get('from_name', '')} <{email_status.get('from_email', '')}>")
        print(f"    Templates:      {email_status.get('templates_available', 0)} available")
        print()
        print(f"  Gumroad:")
        print(f"    Configured:     {gumroad_status.get('configured', False)}")
        print(f"    API Reachable:  {gumroad_status.get('api_reachable', False)}")
        print(f"    Products:       {gumroad_status.get('products_available', 0)} ({gumroad_status.get('paid_products', 0)} paid, {gumroad_status.get('free_products', 0)} free)")
        print()
        api_icon = "[OK]" if email_status.get("configured") else "[MISSING]"
        gum_icon = "[OK]" if gumroad_status.get("configured") else "[MISSING]"
        print(f"  Overall: {api_icon} Email  {gum_icon} Gumroad")

    return result


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Email & Sales Pipeline — Transactional emails, sales tracking, sequences",
    )
    parser.add_argument("--json", action="store_true", help="Output in JSON format")
    sub = parser.add_subparsers(dest="command", help="Available commands")

    # Email
    p_email = sub.add_parser("email", help="Send a transactional email")
    p_email.add_argument("--to", help="Recipient email address")
    p_email.add_argument("--subject", help="Email subject line")
    p_email.add_argument("--template", default="generic", choices=list(TEMPLATE_LABELS.keys()),
                         help="Email template to use")
    p_email.add_argument("--product", help="Product permalink for template data")
    p_email.add_argument("--to-name", help="Customer name for personalisation")
    p_email.add_argument("--preview", action="store_true", help="Preview HTML without sending")

    # Templates
    p_templates = sub.add_parser("templates", help="List available email templates")

    # Sales summary
    p_sales = sub.add_parser("sales-summary", help="Show sales summary from Gumroad")
    p_sales.add_argument("--fetch", action="store_true", help="Fetch fresh data from Gumroad API")
    p_sales.add_argument("--limit", type=int, default=50, help="Number of sales to fetch")

    # Sales daily
    p_daily = sub.add_parser("sales-daily", help="Show daily sales breakdown")
    p_daily.add_argument("--days", type=int, default=30, help="Number of days")

    # Sequences
    p_seq_reg = sub.add_parser("sequences-register", help="Register a new email sequence")
    p_seq_reg.add_argument("--type", required=True, choices=["post_purchase", "lead_magnet", "abandoned"],
                           help="Sequence type")
    p_seq_reg.add_argument("--email", required=True, help="Customer email")
    p_seq_reg.add_argument("--product", required=True, help="Product permalink")
    p_seq_reg.add_argument("--name", help="Customer name")

    p_seq_list = sub.add_parser("sequences-list", help="List registered sequences")
    p_seq_list.add_argument("--status", choices=["active", "completed", "cancelled"], help="Filter by status")
    p_seq_list.add_argument("--type", choices=["post_purchase", "lead_magnet", "abandoned"], help="Filter by type")
    p_seq_list.add_argument("--email", help="Filter by email")
    p_seq_list.add_argument("--limit", type=int, default=50, help="Max results")

    p_seq_proc = sub.add_parser("sequences-process", help="Process all due sequence steps")

    # Leads
    p_lead_add = sub.add_parser("leads-add", help="Add a new lead")
    p_lead_add.add_argument("--email", required=True, help="Lead email")
    p_lead_add.add_argument("--source", default="manual", help="Acquisition source")
    p_lead_add.add_argument("--product", help="Associated product permalink")
    p_lead_add.add_argument("--name", help="Lead name")
    p_lead_add.add_argument("--status", choices=["lead", "customer", "subscriber"], default="lead",
                            help="Lead status")
    p_lead_add.add_argument("--tags", help="Comma-separated tags")

    p_lead_list = sub.add_parser("leads-list", help="List leads")
    p_lead_list.add_argument("--status", choices=["lead", "customer", "subscriber"], help="Filter by status")
    p_lead_list.add_argument("--source", help="Filter by source")
    p_lead_list.add_argument("--product", help="Filter by product")
    p_lead_list.add_argument("--tag", help="Filter by tag")
    p_lead_list.add_argument("--limit", type=int, default=100, help="Max results")

    p_lead_stats = sub.add_parser("leads-stats", help="Show lead database statistics")

    # Stats
    p_stats = sub.add_parser("stats", help="Show email and sales statistics")
    p_stats.add_argument("--days", type=int, default=30, help="Number of days to aggregate")

    # Export
    p_export = sub.add_parser("export", help="Export stats to Analytics directory")
    p_export.add_argument("--days", type=int, default=30, help="Number of days to export")

    # Validate
    p_validate = sub.add_parser("validate", help="Validate email and Gumroad configuration")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Route to command handlers
    handlers = {
        "email": cmd_email,
        "templates": cmd_templates,
        "sales-summary": cmd_sales_summary,
        "sales-daily": cmd_sales_daily,
        "sequences-register": cmd_sequences_register,
        "sequences-list": cmd_sequences_list,
        "sequences-process": cmd_sequences_process,
        "leads-add": cmd_leads_add,
        "leads-list": cmd_leads_list,
        "leads-stats": cmd_leads_stats,
        "stats": cmd_stats,
        "export": cmd_export,
        "validate": cmd_validate,
    }

    handler = handlers.get(args.command)
    if handler:
        handler(args)


if __name__ == "__main__":
    main()
