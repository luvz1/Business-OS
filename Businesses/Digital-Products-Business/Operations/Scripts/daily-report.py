"""
Daily Executive Report Generator — The Calm Mind Blueprint
==========================================================
Generates morning executive reports covering revenue, content, research, and recommendations.

Usage:
    python daily_report.py --generate    Generate today's report
    python daily_report.py --history     Show recent reports
"""

import os
import json
from datetime import datetime
from pathlib import Path


REPORT_DIR = Path("C:/Users/tnduk/Business-OS/Businesses/Digital-Products-Business/reports")
REVENUE_FILE = Path("C:/Users/tnduk/Business-OS/Businesses/Digital-Products-Business/revenue-tracker.json")


class DailyReport:
    """Generates daily executive reports for the business."""

    def __init__(self):
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        self.revenue_data = self._load_revenue()

    def _load_revenue(self):
        if REVENUE_FILE.exists():
            with open(REVENUE_FILE) as f:
                return json.load(f)
        return {"total_revenue": 0, "total_sales": 0, "daily": [], "products": {}}

    def generate(self):
        """Generate and save today's executive report."""
        today = datetime.now().strftime("%Y-%m-%d")
        day_number = self._get_day_number()

        report = f"""
{'='*60}
📊 EXECUTIVE DAILY REPORT — The Calm Mind Blueprint
📅 {today} (Day {day_number} of 7-Day Revenue Challenge)
{'='*60}

─── EXECUTIVE SUMMARY ───────────────────────────────────

Revenue:         ${self.revenue_data.get('total_revenue', 0):.2f}
Sales:           {self.revenue_data.get('total_sales', 0)}
7-Day Target:    $500.00
Remaining:       ${max(0, 500 - self.revenue_data.get('total_revenue', 0)):.2f}
Daily Target:    $71.43/day

Status:          {'🟢 ON TRACK' if self.revenue_data.get('total_revenue', 0) >= 71.43 * day_number else '🔴 BEHIND TRACKING'}
                  (based on $71.43/day average)

─── REVENUE BREAKDOWN ───────────────────────────────────

"""
        # Platform breakdown
        platforms = self.revenue_data.get('platforms', {})
        if platforms:
            for platform, data in platforms.items():
                report += f"  {platform}: ${data.get('revenue', 0):.2f} ({data.get('sales', 0)} sales)\n"
        else:
            report += "  No revenue recorded yet\n"

        report += f"""
─── CONTENT REPORT ───────────────────────────────────────

Platform                    Published Today    Total Published
─────────────────────────────────────────────────────────────
TikTok                           0                    0
Instagram                        0                    0
Facebook                         0                    0
Pinterest                         0                    0
Reddit                           0                    0
Quora                            0                    0
Medium                           0                    0
Bluesky                          0                    0
─────────────────────────────────────────────────────────────
Total                            0                    0

─── RESEARCH UPDATES ────────────────────────────────────

📌 New findings from today's research will appear here.
📌 Research is gathered via Reddit, Quora, WebSearch.

─── COMPETITOR INTELLIGENCE ────────────────────────────

🔍 No competitors tracked yet.
🔍 Competitor monitoring will begin once research automation is running.

─── AUTOMATION STATUS ───────────────────────────────────

System                    Status      Last Run
────────────────────────────────────────────────────────
Content Publisher         🔴 Not started  —
WoopSocial API            🟡 Awaiting OAuth —
Playwright Scripts        🟡 Needs credentials —
Research Pipeline         🟡 Needs setup    —
Daily Report              🟢 Running       {datetime.now().strftime('%H:%M')}

─── PRIORITY RECOMMENDATIONS ────────────────────────────

🔴 CRITICAL (Today):
  1. Connect social accounts via OAuth (Instagram, TikTok, Facebook, Pinterest)
  2. Provide platform usernames (Reddit, Quora, Medium, Bluesky)
  3. Rewrite Gumroad product description with optimized copy

🟡 HIGH (This Week):
  4. Upload lead magnet (7-Day Anxiety Relief Quick-Start Guide) to Gumroad
  5. Generate visual assets using AI (product images, social graphics)
  6. Start daily posting across all platforms

🟢 MEDIUM (Ongoing):
  7. Build email nurture sequence for leads
  8. Monitor content performance and iterate
  9. Expand content pool based on winning formats

─── 7-DAY CHALLENGE TRACKER ─────────────────────────────
Day  | Date       | Target  | Actual  | Delta   | Status
─────┼────────────┼─────────┼─────────┼─────────┼────────
1    | {today}  | $71     | ${self.revenue_data.get('total_revenue', 0):.0f}    | —       | {'🟢' if self.revenue_data.get('total_revenue', 0) > 0 else '🟡'}
2    | —          | $143    | —       | —       | ⬜
3    | —          | $214    | —       | —       | ⬜
4    | —          | $286    | —       | —       | ⬜
5    | —          | $357    | —       | —       | ⬜
6    | —          | $429    | —       | —       | ⬜
7    | —          | $500    | —       | —       | ⬜

{'='*60}
Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}
"""
        # Save report
        filename = REPORT_DIR / f"report-{today}.md"
        with open(filename, "w") as f:
            f.write(report)

        print(f"✅ Report saved: {filename}")
        return report

    def _get_day_number(self):
        """Calculate which day of the 7-day challenge we're on."""
        # Simple sequential day tracking
        return len(list(REPORT_DIR.glob("report-*.md"))) + 1

    def update_revenue(self, platform, revenue, sales):
        """Record a revenue event."""
        if "platforms" not in self.revenue_data:
            self.revenue_data["platforms"] = {}
        if platform not in self.revenue_data["platforms"]:
            self.revenue_data["platforms"][platform] = {"revenue": 0, "sales": 0}

        self.revenue_data["platforms"][platform]["revenue"] += revenue
        self.revenue_data["platforms"][platform]["sales"] += sales
        self.revenue_data["total_revenue"] += revenue
        self.revenue_data["total_sales"] += sales
        self.revenue_data["daily"].append({
            "date": datetime.now().strftime("%Y-%m-%d"),
            "platform": platform,
            "revenue": revenue,
            "sales": sales
        })

        with open(REVENUE_FILE, "w") as f:
            json.dump(self.revenue_data, f, indent=2)

        print(f"✅ Revenue updated: +${revenue:.2f} from {platform}")


def main():
    report = DailyReport()

    if len(os.sys.argv) < 2 or os.sys.argv[1] in ("--help", "-h"):
        print("Daily Report Generator — The Calm Mind Blueprint")
        print()
        print("Usage:")
        print("  python daily_report.py --generate     Generate today's report")
        print("  python daily_report.py --history      Show recent reports")
        return

    if os.sys.argv[1] == "--generate":
        output = report.generate()
        print(output)

    elif os.sys.argv[1] == "--history":
        reports = sorted(REPORT_DIR.glob("report-*.md"), reverse=True)[:7]
        if not reports:
            print("No reports generated yet.")
        for r in reports:
            print(f"  • {r.name}")

    elif os.sys.argv[1] == "--revenue":
        if len(os.sys.argv) < 5:
            print("Usage: --revenue <platform> <amount> <sales>")
            print("Example: --revenue gumroad 19.00 1")
            return
        report.update_revenue(os.sys.argv[2], float(os.sys.argv[3]), int(os.sys.argv[4]))


if __name__ == "__main__":
    main()
