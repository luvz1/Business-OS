"""Phase 1.6 Verification Script — Component Integration Test.

Tests all new Phase 1.6 components without LLM dependency.
"""
import sys
import importlib.util
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # Production/ dir
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "MagicHour-Production-Manager"))

OK = 0
FAIL = 0

def check(name, condition, detail=""):
    global OK, FAIL
    if condition:
        OK += 1
        print(f"  [OK] {name}" + (f" - {detail}" if detail else ""))
    else:
        FAIL += 1
        print(f"  [FAIL] {name}" + (f" - {detail}" if detail else ""))

def import_module(name, relpath, package_context=None):
    """Import a module. relpath is relative to Production/ directory."""
    full_path = Path(__file__).resolve().parent.parent / relpath
    if package_context:
        # Set up package context so relative imports (from .xxx import yyy) work
        pkg_name = full_path.parent.name  # e.g. "MagicHour-Production-Manager"
        mod_name = full_path.stem          # e.g. "production_manager"
        pkg_dir = str(full_path.parent)
        if pkg_dir not in sys.path:
            sys.path.insert(0, pkg_dir)

        # Register the package in sys.modules so relative imports resolve
        pkg_key = pkg_name
        if pkg_key not in sys.modules:
            init_path = full_path.parent / "__init__.py"
            if init_path.exists():
                pkg_spec = importlib.util.spec_from_file_location(pkg_key, str(init_path))
                pkg = importlib.util.module_from_spec(pkg_spec)
                pkg.__path__ = [str(full_path.parent)]
                sys.modules[pkg_key] = pkg
                pkg_spec.loader.exec_module(pkg)

        # Now import the module as a submodule of the package
        qualified_name = f"{pkg_key}.{mod_name}"
        if qualified_name in sys.modules:
            return sys.modules[qualified_name]
        spec = importlib.util.spec_from_file_location(qualified_name, str(full_path))
        mod = importlib.util.module_from_spec(spec)
        mod.__package__ = pkg_key
        sys.modules[qualified_name] = mod
        spec.loader.exec_module(mod)
        return mod

    spec = importlib.util.spec_from_file_location(name, str(full_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def component_check(name, relpath, class_name=None, pkg_context=False):
    cls_name = class_name or name
    try:
        mod = import_module(name, relpath, package_context=pkg_context)
        cls = getattr(mod, cls_name)
        obj = cls()
        check(f"{cls_name} importable + instantiable", True)
        return (mod, cls, obj)
    except Exception as e:
        check(f"{cls_name} import failed", False, str(e))
        return (None, None, None)

print("=" * 60)
print("PHASE 1.6 — PRODUCTION DEPARTMENT VERIFICATION")
print("=" * 60)

# ── 1. Pipeline Initialization ─────────────────────────
print("\n--- 1. Pipeline Initialization ---")
from pipeline import ContentPipeline
pipeline = ContentPipeline()
check("ContentPipeline initialized", True)
check("Renderer is RendererRouterV2",
      "RendererRouterV2" in type(pipeline.renderer_router).__name__)
check("Pipeline has renderer_router", hasattr(pipeline, "renderer_router"))
check("Pipeline has quality_gate", hasattr(pipeline, "quality_gate"))
check("Pipeline has platform_optimizer", hasattr(pipeline, "platform_optimizer"))
check("Pipeline has publishing_bridge", hasattr(pipeline, "publishing_bridge"))

# ── 2. New Component Imports ───────────────────────────
print("\n--- 2. New Phase 1.6 Component Imports ---")

comps = {}
# Standard modules (no relative imports)
for name, relpath in [
    ("CreativeDirector", "Creative-Director/creative_director.py"),
    ("RendererRouterV2", "Renderer-Router/router_v2.py"),
    ("VideoMergeAgent", "Video-Merge-Agent/merger.py"),
    ("UpscalerAgent", "Upscaler-Agent/upscaler.py"),
    ("ProductionReporter", "Production-Reporting/reporter.py"),
]:
    result = component_check(name, relpath)
    comps[name] = result

# MagicHour modules (use relative imports — need package context)
for name, relpath, cls_name in [
    ("MagicHourProductionManager", "MagicHour-Production-Manager/production_manager.py",
     "MagicHourProductionManager"),
    ("AccountPool", "MagicHour-Production-Manager/account_pool.py", "AccountPool"),
    ("APIRotationPlanner", "MagicHour-Production-Manager/api_rotation.py",
     "APIRotation"),
]:
    result = component_check(name, relpath, class_name=cls_name, pkg_context=True)
    comps[name] = result

# Continuity DB (no relative imports)
for name, relpath, cls_name in [
    ("ContinuityDB", "Creative-Director/continuity_db.py", "ContinuityDB"),
]:
    result = component_check(name, relpath, class_name=cls_name)
    comps[name] = result

# ── 3. Router Rule-Based Routing ───────────────────────
print("\n--- 3. Renderer Router V2 — Rule-Based Routing ---")
router = pipeline.renderer_router

routes = {
    "talking_head":      ("magichour",       "kie_ai"),
    "cinematic_scene":   ("magichour",       "money_printer_turbo"),
    "b_roll_educational": ("money_printer_turbo", "magichour"),
    "animation":         ("money_printer_turbo", "magichour"),
    "motion_graphics":   ("money_printer_turbo", "magichour"),
    "stock_footage":     ("money_printer_turbo", "magichour"),
    "presenter":         ("magichour",       "kie_ai"),
    "avatar":            ("magichour",       "kie_ai"),
    "testimonial":       ("magichour",       "kie_ai"),
    "product_demo":      ("magichour",       "money_printer_turbo"),
}

for ct, (expected_primary, expected_fb) in routes.items():
    d = router._rule_route(content_type=ct, scene_plan=None)
    p_ok = d["selected_renderer"] == expected_primary
    f_ok = d["fallback_renderer"] == expected_fb
    nv = d["selected_renderer"] != "vimax"
    nk = d["selected_renderer"] != "kie_ai"
    if p_ok and f_ok and nv and nk:
        check(f"Route {ct} -> {d['selected_renderer']}", True)
    else:
        parts = []
        if not p_ok:
            parts.append(f"expected primary={expected_primary}, got {d['selected_renderer']}")
        if not f_ok:
            parts.append(f"expected fb={expected_fb}, got {d['fallback_renderer']}")
        if not nv:
            parts.append("returned vimax!")
        if not nk:
            parts.append("returned kie_ai as primary!")
        check(f"Route {ct}", False, "; ".join(parts))

# ── 4. ViMax / Kie.ai Enforcement ──────────────────────
print("\n--- 4. Renderer Enforcement Checks ---")
for ct in routes:
    d = router._rule_route(content_type=ct, scene_plan=None)
    check(f"No vimax for {ct}", d["selected_renderer"] != "vimax")
    check(f"No kie_ai primary for {ct}", d["selected_renderer"] != "kie_ai")

REG = comps["RendererRouterV2"][0].RENDERER_REGISTRY
check("Registry has 3 renderers (no vimax)", len(REG) == 3)
check("magichour is PRIMARY", REG["magichour"]["role"] == "PRIMARY")
check("money_printer_turbo is SECONDARY",
      REG["money_printer_turbo"]["role"] == "SECONDARY")
check("kie_ai is FALLBACK", REG["kie_ai"]["role"] == "FALLBACK")
check("kie_ai is fallback_only", REG["kie_ai"].get("fallback_only"))

# ── 5. Renderer Ranking ────────────────────────────────
print("\n--- 5. Renderer Ranking ---")
ranks = router.renderer_rank("talking_head")
check(f"3 ranked renderers (no vimax)", len(ranks) == 3)
check(f"top renderer is magichour or mpt",
      ranks[0]["renderer"] in ("magichour", "money_printer_turbo"))
check(f"vimax excluded", all(r["renderer"] != "vimax" for r in ranks))

# ── 6. Backward Compatibility ───────────────────────────
print("\n--- 6. Backward Compatibility ---")
rr_mod = comps["RendererRouterV2"][0]
check("router_v2.py has RendererRouter alias", hasattr(rr_mod, "RendererRouter"))
if hasattr(rr_mod, "RendererRouter"):
    bc = rr_mod.RendererRouter()
    check("RendererRouter extends RendererRouterV2",
          isinstance(bc, rr_mod.RendererRouterV2))

from renderer_router import RendererRouter as V1Legacy
check("Old renderer_router.RendererRouter still importable", True)

# ── 7. Production Reporter ─────────────────────────────
print("\n--- 7. Production Reporter ---")
pr_mod, pr_cls, reporter = comps["ProductionReporter"]
report = reporter.generate_all()
check("generate_all() returns dict", isinstance(report, dict))
check("8 reports generated", report["n_reports"] == 8)
check("all 8 report types present", len(report["report_types"]) == 8)
check("pipeline report included", "pipeline" in report["report_types"])
check("quality_gate report included", "quality_gate" in report["report_types"])
check("performance report included", "performance" in report["report_types"])

# ── 8. File System Integrity ────────────────────────────
print("\n--- 8. File System Integrity ---")
pipeline_dir = Path(__file__).resolve().parent
pipeline_files = [
    "pipeline.py", "config.py", "log.py",
    "viral_script_writer.py", "offer_injection.py",
    "scene_director.py", "renderer_router.py",
    "magichour_renderer.py", "quality_gate.py",
    "platform_optimizer.py", "publishing_bridge.py",
    "analytics_consumer.py", "cleanup_agent.py",
]
missing = [f for f in pipeline_files if not (pipeline_dir / f).exists()]
check("All Content-Factory source files present", len(missing) == 0,
      f"missing: {missing}" if missing else "")

new_dirs = [
    "Creative-Director", "Renderer-Router",
    "Video-Merge-Agent", "Upscaler-Agent",
    "Production-Reporting", "MagicHour-Production-Manager",
]
for d in new_dirs:
    dpath = pipeline_dir.parent / d
    check(f"Directory {d} exists", dpath.is_dir())

# ── 9. All new component files exist ───────────────────
print("\n--- 9. New Component File Presence ---")
all_new_files = [
    "Creative-Director/creative_director.py",
    "Creative-Director/continuity_db.py",
    "Renderer-Router/router_v2.py",
    "Video-Merge-Agent/merger.py",
    "Upscaler-Agent/upscaler.py",
    "Production-Reporting/reporter.py",
    "MagicHour-Production-Manager/production_manager.py",
    "MagicHour-Production-Manager/account_pool.py",
    "MagicHour-Production-Manager/api_rotation.py",
]
for relpath in all_new_files:
    fpath = pipeline_dir.parent / relpath
    check(f"File {relpath} exists", fpath.is_file())

# ── Summary ─────────────────────────────────────────────
print("\n" + "=" * 60)
total = OK + FAIL
print(f"RESULTS:  {OK}/{total} passed" +
      (f", {FAIL} FAILED" if FAIL else ", ALL PASSED"))
if FAIL:
    print("SOME CHECKS FAILED — review above for details.")
else:
    print("PHASE 1.6 PRODUCTION DEPARTMENT: VERIFIED **")
print("=" * 60)
print()

import json
import datetime
result_path = pipeline_dir / "_phase_1_6_verified.json"
with open(result_path, "w") as f:
    json.dump({
        "phase": "1.6",
        "passed": OK,
        "failed": FAIL,
        "total": total,
        "verified_at": datetime.datetime.now().isoformat(),
        "components": list(comps.keys()),
        "routing_rules": list(routes.keys()),
    }, f, indent=2)
print(f"Verification artifact: {result_path}")

sys.exit(0 if FAIL == 0 else 1)
