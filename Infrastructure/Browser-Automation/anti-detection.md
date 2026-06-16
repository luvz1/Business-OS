# 🌐 Browser-Automation — Anti-Detection

## Purpose

The **Anti-Detection** system prevents browser automation from being identified as non-human — managing fingerprint randomization, proxy rotation, request pattern obfuscation, and behavior emulation.

---

## Anti-Detection Architecture

```
                    ┌─────────────────────────────────────┐
│          ANTI-DETECTION LAYER         │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Fingerprint Manager      │   │
│  │  (randomize per session)    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Proxy  │    │   Header   │     │
│  │  Rotator│    │  Spoofer   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Behavior Emulator       │    │
│  │  (human-like interaction)  │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Fingerprint Components

| Fingerprint Element | Randomization | Pool Size | Refresh |
|---|---|---|---|
| **User-Agent** | Full UA from real browser list | 50+ | Every session |
| **Screen Resolution** | Common resolutions | 10 | Every session |
| **Viewport** | Window size randomization | 20 | Every session |
| **WebGL Vendor** | Real GPU strings | 10 | Weekly |
| **Font List** | OS-specific font sets | 5 per OS | Weekly |
| **Time Zone** | Proxy-matched TZ | 10 | Per location |
| **Language** | Accept-Language header | 5 | Per session |
| **Platform** | win32, linux, darwin | 3 | Per session |
| **Audio Context** | Audio fingerprint | Randomized | Every session |
| **Canvas** | Canvas fingerprint | Randomized | Every session |

---

## Proxy Rotation

| Proxy Type | Sources | Rotation | Max Connections |
|---|---|---|---|
| **Residential** | 3rd-party provider | Every 5 requests | 1 per proxy |
| **Datacenter** | Self-managed | Every 10 requests | 3 per proxy |
| **Mobile** | 3rd-party provider | Every request | 1 per proxy |

```
Proxy Selection:
├─ Random from pool (weighted by location match)
├─ Exclude proxies used in last 5 requests
├─ Mark proxies with > 10% failure rate
└─ Test proxy before use (lightweight check)
```

---

## Behavior Emulation

| Behavior | Emulation | Randomization |
|---|---|---|
| **Mouse Movement** | Bézier curves between points | Speed, path, pauses |
| **Scrolling** | Variable speed scroll with stops | Direction, speed, distance |
| **Click Timing** | Human-like delays between actions | ±200ms variance |
| **Typing Speed** | Variable inter-key delay | ±50ms per character |
| **Tab Focus** | Occasional tab switching | Random interval |
| **Page Navigation** | Back/forward navigation | Random occurrence |
| **Form Interaction** | Field-by-field completion | Order, timing |

---

## Detection Vector Protection

| Detection Vector | Protection | Priority |
|---|---|---|
| **WebDriver Flags** | Strip or spoof navigator.webdriver | Critical |
| **Chrome DevTools** | Override devtools detection | Critical |
| **Headless Detection** | Headless Chrome property spoofing | Critical |
| **Permission Queries** | Standard permission responses | High |
| **Plugins Array** | Populate with real plugin data | High |
| **Languages** | Match accept-language header | High |
| **Hardware Concurrency** | Realistic CPU core count | Medium |
| **Device Memory** | Realistic memory reporting | Medium |
| **WebRTC IP Leak** | Proxy-matched WebRTC config | Medium |

---

## Request Pattern Obfuscation

| Pattern | Risk | Mitigation |
|---|---|---|
| **Consistent timing** | Medium | Add jitter to all actions |
| **No scrolling** | Low | Occasional scroll events |
| **Perfect typing** | Low | Typos and corrections (1/200 chars) |
| **Parallel requests** | Medium | Sequential with delays |
| **Identical viewport** | Low | Slight variance each session |

---

## Governance

1. **No Permanent Fingerprint** — Every session uses a fresh fingerprint combination. No reuse.
2. **Real Fingerprint Data** — All fingerprints are based on real browser data. No synthetic fingerprints.
3. **Rotation Discipline** — Fingerprints are rotated per session, not mid-session.
4. **Proxy Quality** — Proxies with > 10% failure rate are removed from the pool.
5. **Detection Monitoring** — Captcha appearance rate is tracked. > 5% triggers anti-detection review.
6. **Behavior Naturalness** — Behavior patterns are reviewed monthly. Unnatural patterns are adjusted.
7. **Legal Compliance** — Anti-detection operates within legal boundaries. No bypass of access controls.
8. **Automatic Updates** — Fingerprint database is updated monthly to match current browser versions.
