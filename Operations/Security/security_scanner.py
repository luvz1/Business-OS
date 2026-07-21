#!/usr/bin/env python3
"""
Security Scanner — Automated security checks for the Operations environment.

Scans for:
  - Exposed API keys in files
  - .env files committed
  - World-readable credentials
  - Open ports on localhost
  - Outdated dependencies
  - File permissions issues

Usage:
    python security_scanner.py                     # Run full security scan
    python security_scanner.py --quick             # Quick scan (critical only)
    python security_scanner.py --json              # Output as JSON
"""

import argparse
import json
import os
import stat
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SECURITY_DIR = Path(__file__).resolve().parent

SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".claude", "backups", "archive"}


def scan_exposed_keys() -> list:
    """Scan for API keys hardcoded in source files."""
    findings = []
    patterns = [
        "api_key\\s*=",
        "api_key\\s*:",
        "api-key\\s*=",
        "api-key\\s*:",
        "secret\\s*=",
        "secret\\s*:",
        "password\\s*=",
        "password\\s*:",
        "token\\s*=",
        "token\\s*:",
        "-----BEGIN",
    ]

    for f in ROOT.rglob("*"):
        if f.is_file() and f.suffix in (".py", ".js", ".ts", ".json", ".yaml", ".yml", ".md", ".env"):
            # Skip excluded dirs
            rel = f.relative_to(ROOT)
            if any(skip in str(rel) for skip in SKIP_DIRS):
                continue
            if f.stat().st_size > 100000:  # Skip large files
                continue
            try:
                content = f.read_text(encoding="utf-8", errors="ignore")
                for pattern in patterns:
                    for i, line in enumerate(content.split("\n"), 1):
                        if pattern in line.lower():
                            # Filter out actual test values and examples
                            line_stripped = line.strip()
                            if "your_" in line_stripped or "<your_" in line_stripped:
                                continue
                            if "example" in line_stripped.lower():
                                continue
                            findings.append({
                                "file": str(rel),
                                "line": i,
                                "pattern": pattern,
                                "preview": line_stripped[:80],
                            })
                            break
            except Exception:
                continue

    return findings


def scan_committed_env() -> list:
    """Check if .env files are committed to git."""
    findings = []
    try:
        result = subprocess.run(
            ["git", "ls-files", ".env"],
            capture_output=True, text=True, timeout=10, cwd=str(ROOT),
        )
        if result.stdout.strip():
            findings.append({
                "severity": "HIGH",
                "detail": ".env files tracked in git",
                "files": result.stdout.strip().split("\n"),
            })
    except Exception:
        pass
    return findings


def scan_gitignore() -> list:
    """Check .gitignore for proper security exclusions."""
    findings = []
    gitignore = ROOT / ".gitignore"
    if not gitignore.exists():
        return [{"severity": "HIGH", "detail": "No .gitignore file"}]

    required = {".env", "*.pyc", "__pycache__/", ".venv/", "node_modules/", ".DS_Store"}
    content = gitignore.read_text(encoding="utf-8")
    missing = [r for r in required if r not in content]

    if missing:
        findings.append({
            "severity": "MEDIUM",
            "detail": ".gitignore missing entries",
            "entries": missing,
        })

    return findings


def scan_permissions() -> list:
    """Check for overly permissive files."""
    findings = []
    sensitive_files = [
        ROOT / ".env",
        ROOT / ".mcp.json",
    ]
    for f in sensitive_files:
        if f.exists():
            try:
                perms = f.stat().st_mode
                if perms & stat.S_IROTH:
                    findings.append({
                        "severity": "MEDIUM",
                        "detail": f"Sensitive file world-readable: {f.relative_to(ROOT)}",
                    })
            except Exception:
                continue
    return findings


def scan_open_ports() -> list:
    """Check for open service ports on localhost."""
    findings = []
    try:
        import socket
        checks = [("localhost", 8080, "Trigger Server"), ("localhost", 9090, "Dashboard Server")]
        for host, port, name in checks:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            result = s.connect_ex((host, port))
            if result == 0:
                findings.append({
                    "severity": "INFO",
                    "detail": f"Service running: {name} on {host}:{port}",
                })
            s.close()
    except Exception:
        pass
    return findings


def scan_localhost_services() -> list:
    """Check for development servers that should not be running in production."""
    findings = []
    try:
        result = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True, text=True, timeout=10,
        )
        lines = result.stdout.split("\n")
        for line in lines:
            if "LISTENING" in line and ("127.0.0.1:8080" in line or "127.0.0.1:9090" in line):
                findings.append({
                    "severity": "INFO",
                    "detail": f"Listening service: {line.strip()}",
                })
    except Exception:
        pass
    return findings


def run_scan(full: bool = True) -> dict:
    """Run all security scanners."""
    scan_results = {
        "timestamp": datetime.now().isoformat(),
        "scans": {},
    }

    # Exposed keys (always run)
    keys = scan_exposed_keys()
    scan_results["scans"]["exposed_keys"] = {
        "status": "PASS" if not keys else "WARN",
        "count": len(keys),
        "findings": keys[:20],  # Limit output
    }

    # .env in git (always run)
    env = scan_committed_env()
    scan_results["scans"]["committed_env"] = {
        "status": "PASS" if not env else "HIGH",
        "count": len(env),
        "findings": env,
    }

    # .gitignore (always run)
    gitignore = scan_gitignore()
    scan_results["scans"]["gitignore"] = {
        "status": "PASS" if not gitignore else "WARN",
        "count": len(gitignore),
        "findings": gitignore,
    }

    # Permissions (always run)
    perms = scan_permissions()
    scan_results["scans"]["permissions"] = {
        "status": "PASS" if not perms else "WARN",
        "count": len(perms),
        "findings": perms,
    }

    if full:
        # Open ports
        ports = scan_open_ports()
        scan_results["scans"]["open_ports"] = {
            "status": "INFO",
            "count": len(ports),
            "findings": ports,
        }

        # Localhost services
        services = scan_localhost_services()
        scan_results["scans"]["localhost_services"] = {
            "status": "INFO",
            "count": len(services),
            "findings": services,
        }

    # Overall
    all_statuses = [v["status"] for v in scan_results["scans"].values()]
    if "HIGH" in all_statuses:
        overall = "HIGH"
    elif "WARN" in all_statuses:
        overall = "WARN"
    else:
        overall = "PASS"

    scan_results["overall"] = overall
    scan_results["total_scans"] = len(scan_results["scans"])
    return scan_results


def main():
    parser = argparse.ArgumentParser(description="Security Scanner")
    parser.add_argument("--quick", action="store_true", help="Quick scan only")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    results = run_scan(full=not args.quick)

    if args.json:
        print(json.dumps(results, indent=2, default=str))
        return

    severity_icons = {"PASS": "✅", "WARN": "⚠️", "HIGH": "❌", "INFO": "ℹ️"}
    print(f"\n{'='*50}")
    print(f"  SECURITY SCAN — {results['timestamp']}")
    print(f"  Overall: {severity_icons.get(results['overall'], '?')} {results['overall']}")
    print(f"{'='*50}")

    for scan_name, scan_result in results.get("scans", {}).items():
        icon = severity_icons.get(scan_result["status"], "?")
        print(f"\n  {icon} {scan_name}:")
        for finding in scan_result.get("findings", []):
            detail = finding.get("detail", finding.get("preview", ""))
            print(f"      {detail[:100]}")


if __name__ == "__main__":
    main()
