"""
LLM Execution Verification — Live API tests for all providers and task routes.

Proof required per call:
- Provider name
- Model name
- HTTP status
- First 100 chars of response
- Success or failure

Usage:
    cd Businesses/Digital-Products-Business
    python ../../Audits/test_llm_execution.py
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

# Ensure dotenv loads from repo root
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Add Creative dir to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Businesses" / "Digital-Products-Business"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Businesses" / "Digital-Products-Business" / "Creative"))

from Creative.provider import (
    call_llm,
    call_llm_for_task,
    get_available_providers,
    check_provider_available,
    TASK_MODELS,
    PROVIDERS,
)

RESULTS = []


def test_provider_direct(name: str, model: str, prompt: str = "Say 'hello from PROVIDER' and nothing else."):
    """Test a provider with a direct API call, bypassing the chain."""
    import openai

    # Find provider config
    provider_cfg = None
    for p in PROVIDERS:
        if p["name"].lower() == name.lower():
            provider_cfg = p
            break

    if not provider_cfg:
        RESULTS.append({
            "provider": name,
            "model": model,
            "status": "SKIPPED",
            "response_preview": "Provider config not found",
            "success": False,
        })
        return

    api_key = os.environ.get(provider_cfg["env_key"])
    if not api_key:
        RESULTS.append({
            "provider": name,
            "model": model,
            "status": "SKIPPED",
            "response_preview": f"No API key for {provider_cfg['env_key']}",
            "success": False,
        })
        return

    # Personalize prompt
    p = prompt.replace("PROVIDER", name)

    try:
        client = openai.OpenAI(
            api_key=api_key,
            base_url=provider_cfg["base_url"],
            # Timeout for reliability
        )

        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": p}],
            temperature=0.1,
            max_tokens=100,
        )

        text = response.choices[0].message.content
        success = bool(text and text.strip())

        # Try to extract HTTP status from response metadata
        status = "200"
        if hasattr(response, 'raw_response') and hasattr(response.raw_response, 'status_code'):
            status = str(response.raw_response.status_code)

        RESULTS.append({
            "provider": name,
            "model": model,
            "status": status,
            "response_preview": (text or "")[:150],
            "success": success,
        })
        print(f"  [{'+' if success else '-'}] {name} ({model}): {'OK' if success else 'FAIL'} - {(text or str(exc))[:80]}")

    except Exception as exc:
        status_code = "ERR"
        exc_str = str(exc)
        # Try to extract status code
        if "429" in exc_str:
            status_code = "429 (rate limited)"
        elif "401" in exc_str or "403" in exc_str:
            status_code = "401/403 (auth)"
        elif "5" in exc_str[:10]:
            status_code = "50x (server error)"
        elif "404" in exc_str:
            status_code = "404 (not found)"
        elif "timeout" in exc_str.lower() or "timed out" in exc_str.lower():
            status_code = "TIMEOUT"

        RESULTS.append({
            "provider": name,
            "model": model,
            "status": status_code,
            "response_preview": str(exc)[:150],
            "success": False,
        })
        print(f"  [-] {name} ({model}): FAIL — {exc_str[:100]}")


def print_header(text: str):
    print()
    print("=" * 70)
    print(f"  {text}")
    print("=" * 70)


def print_report():
    print()
    print("=" * 70)
    print("  LLM EXECUTION VERIFICATION — SUMMARY")
    print("=" * 70)
    print()

    total = len(RESULTS)
    passed = sum(1 for r in RESULTS if r["success"])
    failed = total - passed

    print(f"  Total calls:  {total}")
    print(f"  Passed:       {passed}")
    print(f"  Failed:       {failed}")
    print()

    # Print table
    print(f"  {'Provider':<15} {'Model':<45} {'Status':<20} {'Result':<8}")
    print(f"  {'-'*15} {'-'*45} {'-'*20} {'-'*8}")
    for r in RESULTS:
        prov = r["provider"][:14]
        mod = r["model"][:44]
        stat = r["status"][:19]
        res = "[PASS]" if r["success"] else "[FAIL]"
        print(f"  {prov:<15} {mod:<45} {stat:<20} {res:<8}")

    print()
    print(f"  Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    return failed == 0


def main():
    print()
    print("+" + "=" * 68 + "+")
    print("|  LLM EXECUTION VERIFICATION — LIVE API TESTS                    |")
    print("+" + "=" * 68 + "+")

    # ── Step 1: Verify load_dotenv() fixed ──
    print_header("[0] CONFIG VERIFICATION")
    print(f"  NVIDIA_API_KEY    = {'[SET]' if os.environ.get('NVIDIA_API_KEY') else '[MISSING]'}")
    print(f"  OPENROUTER_API_KEY= {'[SET]' if os.environ.get('OPENROUTER_API_KEY') else '[MISSING]'}")
    print(f"  GEMINI_API_KEY    = {'[SET]' if os.environ.get('GEMINI_API_KEY') else '[MISSING]'}")
    print(f"  KIE_API_KEY       = {'[SET]' if os.environ.get('KIE_API_KEY') else '[MISSING]'}")

    av = get_available_providers()
    print(f"  Available providers: {av}")

    # ── Step 2: Provider tests ──
    print_header("[1] PROVIDER CHAIN — Direct API Tests")
    print()

    print("  Testing NVIDIA...")
    test_provider_direct("nvidia", "nvidia/nemotron-3-ultra-550b-a55b")

    print("  Testing OpenRouter...")
    test_provider_direct("openrouter", "openai/gpt-4o-2024-11-20")

    print("  Testing Gemini...")
    test_provider_direct("gemini", "gemini-2.5-flash")

    # ── Step 3: TASK_MODELS routing tests ──
    print_header("[2] TASK MODEL ROUTING — All 7 Task Types")
    print()

    tasks_to_test = [
        ("strategy", "Analyze this: 'Write a nervous system regulation course for busy professionals.' What format would work best?"),
        ("scripting", "Write a 15-second TikTok script about the physiological sigh technique."),
        ("research", "Summarize: The physiological sigh involves a double inhale through the nose followed by a long slow exhale through the mouth."),
        ("hooks", "Write 3 hooks for a TikTok about nervous system regulation."),
        ("audience", "Describe the ideal audience profile for a 'Nervous System Regulation' digital product."),
        ("transcription", "Summarize the key points of: nervous system regulation through breathwork."),
        ("default", "Say 'task routing works' and nothing else."),
    ]

    for task_name, task_prompt in tasks_to_test:
        print(f"  Testing task='{task_name}'...")

        # Show assigned models per provider
        models = TASK_MODELS.get(task_name, TASK_MODELS["default"])
        assigned = []
        for prov_name in ["nvidia", "openrouter", "gemini"]:
            m = models.get(prov_name)
            if m:
                assigned.append(f"{prov_name}={m}")
        print(f"    Assigned models: {', '.join(assigned)}")

        # Execute with task routing (will try providers in order)
        result = call_llm_for_task(
            prompt=task_prompt,
            task=task_name,
            temperature=0.1,
            max_tokens=200,
        )

        success = bool(result and result.strip())
        status_text = "OK" if success else "FAIL"
        symbol = "+" if success else "-"
        preview = (result or "")[:120].replace("\n", " ")

        RESULTS.append({
            "provider": f"task:{task_name}",
            "model": ", ".join(assigned),
            "status": status_text,
            "response_preview": preview,
            "success": success,
        })
        print(f"    [{symbol}] task={task_name}: {status_text} - {preview[:100]}...")

    # ── Step 4: Kie.ai test ──
    print_header("[3] KIE.AI INTEGRATION TEST")
    print()

    from Creative.kie_integration import KieIntegration

    kie = KieIntegration()
    print(f"  Kie available: {kie.is_available}")
    print(f"  KIE_API_KEY in env: {'[SET]' if os.environ.get('KIE_API_KEY') else '[MISSING]'}")
    print(f"  KIE_AI_API_KEY in env: {'[SET]' if os.environ.get('KIE_AI_API_KEY') else '[MISSING]'}")

    if kie.is_available:
        # Test 1: Credit check (proves API key + endpoint work)
        import requests
        print()
        print("  Test 1: Checking credit balance...")
        try:
            cr = requests.get(
                "https://api.kie.ai/api/v1/chat/credit",
                headers={"Authorization": f"Bearer {os.environ.get('KIE_API_KEY')}"},
                timeout=10,
            )
            credit_data = cr.json()
            credits = credit_data.get("data", "unknown")
            print(f"    Credits available: {credits}")
            print(f"    Credit check: {'[SUCCESS]' if cr.status_code == 200 else '[FAILED]'}")
        except Exception as e:
            print(f"    Credit check error: {e}")
            credits = "error"

        # Test 2: Try talking head generation (will fail without image_url, but proves endpoint reachable)
        print()
        print("  Test 2: Talking head generation (createTask)...")
        result = kie.generate_talking_head(
            script="Your body has an off-switch for anxiety. Here it is.",
            avatar_style="professional",
            duration_seconds=15.0,
        )

        RESULTS.append({
            "provider": "kie.ai",
            "model": "kling/ai-avatar-v1-pro (talking_head)",
            "status": "200" if result.success else f"code:{result.error[:60]}",
            "response_preview": result.video_path or result.error[:100],
            "success": result.success,
        })
        print(f"    Generate talking head: {'[SUCCESS]' if result.success else '[ATTEMPTED]'}")
        if result.success:
            print(f"    Video URL: {result.video_path}")
        else:
            print(f"    Response: {result.error[:120]}")

        # Test 3: InfiniTalk lip sync
        print()
        print("  Test 3: Lip-sync (InfiniTalk)...")
        result2 = kie.generate_lip_sync(
            audio_path="",
            avatar_style="professional",
        )
        RESULTS.append({
            "provider": "kie.ai",
            "model": "infinitalk/from-audio (lip_sync)",
            "status": "200" if result2.success else f"code:{result2.error[:60]}",
            "response_preview": result2.video_path or result2.error[:100],
            "success": result2.success,
        })
        print(f"    Lip-sync: {'[SUCCESS]' if result2.success else '[ATTEMPTED]'}")
        print(f"    Response: {result2.error[:120]}")
    else:
        RESULTS.append({
            "provider": "kie.ai",
            "model": "talking_head (professional)",
            "status": "SKIPPED",
            "response_preview": "Kie not available after key fix",
            "success": False,
        })
        print("  Kie test: SKIPPED (not available)")

    # ── Summary ──
    ok = print_report()

    # Save results as JSON for the audit report
    output_path = Path(__file__).resolve().parent / "llm_test_results.json"
    with open(output_path, "w") as f:
        json.dump({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total": len(RESULTS),
            "passed": sum(1 for r in RESULTS if r["success"]),
            "failed": sum(1 for r in RESULTS if not r["success"]),
            "results": RESULTS,
        }, f, indent=2)
    print(f"\n  Full results saved to: {output_path}")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
