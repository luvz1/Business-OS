"""Email Pipeline Test -- End-to-End Verification."""
import json
import sys
from pathlib import Path

PM_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PM_DIR))

from email_client import EmailClient
from email_log import EmailSalesLog
from email_sequences import SequenceEngine

ec = EmailClient()
log = EmailSalesLog()
seq = SequenceEngine()


def main():
    # 1. Check if configured
    print("1. API configured: " + str(ec.configured))

    # 2. Send test email
    print("2. Sending test email...")
    result = ec.send(
        to="tnduk@tutamail.com",
        subject="Pipeline Test - Operational",
        html_body="<p>Email pipeline is confirmed operational after path fix.</p>",
    )
    print("   Status: " + result.get("status", "unknown"))
    if result.get("message_id"):
        print("   Message ID: " + result["message_id"])

    # 3. Log it
    log.log_email_send(result)

    # 4. Check pending sequences via process_due_steps
    print("3. Processing due steps...")
    pending = seq.process_due_steps()
    print("   Processed due steps: " + str(len(pending)))
    for p in pending:
        sid = p.get("sequence_id", "?")
        step = p.get("step_id", "?")
        st = p.get("status", "?")
        print("     - Seq " + str(sid) + ": step " + str(step) + " -> " + str(st))

    # 5. Sequence stats
    stats = seq.get_stats()
    print("4. Sequence stats: " + json.dumps(stats, default=str))

    # 6. Summary
    print("=" * 50)
    if result.get("status") == "sent":
        print("EMAIL PIPELINE: OPERATIONAL [PASS]")
    else:
        s = result.get("status", "UNKNOWN")
        print("EMAIL PIPELINE: " + str(s) + " [CHECK]")
    print("=" * 50)


if __name__ == "__main__":
    main()
