# Creative Director — Boundary & Flow

> **Purpose:** Document the separation between `Creative/director.py` and `Production/Creative-Director/creative_director.py` — two distinct systems that both use the name "Creative Director."
> **Owner:** Production Engineering
> **Status:** ✅ Resolved

---

## The Two Creative Directors

| Aspect | `Creative/director.py` | `Production/Creative-Director/creative_director.py` |
|--------|----------------------|------------------------------------------------------|
| **Role** | Style/Format Selector | Scene Planner |
| **Pipeline Stage** | Content Strategy (before writing) | Production Planning (after script written) |
| **Input** | Topic + Audience + Platform | Complete script + Offer + Topic |
| **Output** | Visual style decision (talking head, animation, etc.) | Full JSON scene plan (camera, lighting, character, prompts) |
| **Consumed by** | Script Writer, Storyboard | Renderer Router V2 |
| **Technology** | Keyword matrix + optional LLM (`video_director.py`) | LLM (NVIDIA/OpenRouter/Gemini via `config.call_llm_json`) |
| **Production** | ✅ Active — Phase 1.6 pipeline | ✅ Active — Phase 1.6 pipeline |

## Pipeline Flow

```
Topic → Creative/director.py (style choice)
         → Creative/video_director.py (LLM-enhanced decision)
           → Creative/script.py (write script)
             → Production/Creative-Director/ (scene plan)
               → Renderer Router V2 (render)
```

1. **Creative/director.py** decides: "Should this be talking head, animation, or text-on-screen?"
2. **Creative/script.py** writes the script with that style in mind
3. **Production/Creative-Director/creative_director.py** takes the finished script and plans: "Scene 1: close-up, eye-level, 4s, dialogue X, background Y"

## Why Two Files?

They solve fundamentally different problems at different stages of the pipeline:

- **`Creative/director.py` + `video_director.py`**: Content format decisions — what visual style best communicates this topic on this platform.
- **`Production/Creative-Director/creative_director.py`**: Production logistics — given a finished script and a decided format, exactly what camera work, lighting, and rendering instructions are needed for each scene?

## How They Interact

- `Creative/director.py` runs first as part of content strategy (Pipeline Step 3 — Hook Director)
- `Production/Creative-Director/creative_director.py` runs later as part of production (Pipeline Step 6 — Creative Director / ViMax)
- They are sequential, not parallel. The format decision from Step 3 informs the scene planning in Step 6.
- No code is shared between the two — they are entirely independent implementations.

## Related Files

| File | Role |
|------|------|
| `Creative/director.py` | Base style selector (CreativeDirector class) |
| `Creative/video_director.py` | LLM-enhanced format decider (imports director.py) |
| `Creative/visual_director.py` | Visual style guidance |
| `Production/Creative-Director/creative_director.py` | Scene planner (CreativeDirector class) |
| `Creative/hook_director.py` | Hook strategy |
| `Creative/retention_director.py` | Retention strategy |

## Resolution

**No code consolidation needed.** These are different systems serving different pipeline stages. The fix is documentation clarity:
- ✅ BOUNDARY.md explains the separation (this file)
- ✅ `Production/Creative-Director/creative_director.py` updated to reference `Creative/director.py` as upstream
