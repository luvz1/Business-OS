# Continuous-Learning-Agent — Tools

## Internal Tools

| Tool | Purpose | Path |
|------|---------|------|
| `learning_loop.py` | Core learning engine — all cadences | `Businesses/Digital-Products-Business/Continuous-Learning/learning_loop.py` |
| `brand_score_tracker.py` | Brand score recording & trends | `Businesses/Digital-Products-Business/Brand/Continuous-Learning/brand_score_tracker.py` |
| `Publishing learning_loop.py` | Publishing performance learning | `Businesses/Digital-Products-Business/Publishing/Learning-Loop/learning_loop.py` |

## CLI Commands

```
python learning_loop.py                     # Run daily cycle
python learning_loop.py --weekly            # Run weekly cycle
python learning_loop.py --monthly           # Run monthly cycle
python learning_loop.py --report            # Generate report only
python learning_loop.py --json              # Output as JSON
python learning_loop.py --check-signals     # Check signal availability
```

## Dependencies

- Python 3.11+
- json, os, sys, collections, datetime, pathlib (stdlib)
- No external API dependencies for core loop
