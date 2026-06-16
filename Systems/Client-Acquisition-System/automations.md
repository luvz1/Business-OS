# 🤝 Client-Acquisition-System — Automations

---

## 1. Automation Inventory

| Automation | Trigger | Action | Frequency |
|---|---|---|---|
| **Prospect Enrichment** | New prospect added to CRM | Auto-enrich with Clearbit/ZoomInfo, score, append to outreach lists | Real-time |
| **Outreach Sequence Execution** | Prospect enters sequence | Auto-send next touch in sequence, track engagement, advance cadence | Daily |
| **Cold Email Send Pipeline** | Daily schedule + queue | Send from warm domains with throttling, track delivery and engagement | Daily |
| **Reply Detection & Routing** | Inbound email reply | NLP classification (interested/not interested/out of office/meeting request) → route to appropriate handler | Real-time |
| **Appointment Pipeline** | Booking trigger → sequence | Confirmation → reminder sequence (24h, 2h) → post-meeting follow-up → no-show recovery | Per booking |
| **List Cleaning & Verification** | Weekly schedule | Verify all emails in active lists, remove invalid/bounced/role-based addresses | Weekly |
| **Domain Reputation Monitoring** | Continuous | Check Google Postmaster, blacklists, inbox placement; alert on threshold breach | Hourly |
| **Partnership Monitoring** | Weekly schedule | Review partner activity, revenue, engagement; flag inactive partners | Weekly |
| **Referral Reward Fulfillment** | Referral converts | Auto-calculate reward, trigger payout, send notification to referrer | Real-time |
| **Prospect Nurture Progression** | Engagement signal detected | Auto-advance prospect through nurture sequence based on behavior | Real-time |
| **Inactive Prospect Archival** | 60 days no engagement | Pause sequences, archive to nurture pool, log suppression reason | Daily |
| **Cross-System Lead Feeding** | New lead in Lead-Gen-System | Auto-import into acquisition sequences based on lead score and source | Real-time |
| **CRM Routing & Assignment** | New qualified prospect or score change | Evaluate routing rules, assign to SDR/BDR, create queue entry, notify assignee | Real-time |
| **Sales Handoff Execution** | Appointment positive outcome OR pricing request | Gather context package, create opportunity in Sales-System, assign rep, notify Sales team, set follow-up timer | Real-time |
| **Prospect Scoring Refresh** | Engagement signal or enrichment update | Recalculate fit + intent score, adjust sequence priority, trigger re-routing if score crosses threshold | Real-time |
| **Funnel Performance Monitoring** | Daily/Weekly schedule | Collect stage conversion rates, velocity, volume by channel; compare to targets; flag bottlenecks | Daily |
| **Nurture Progression Engine** | Engagement signal (open, click, download) | Auto-advance prospect through nurture stages based on behavior rules; escalate to active upon interest signals | Real-time |

## 2. Automated Workflow Chains

### End-to-End Prospect Processing Pipeline

```
Lead-Gen System      ─► Prospect Captured
                           │
                    Auto-Enrichment (Clearbit)
                           │
                    Scoring & ICP Match
                           │
                    ┌──────┴──────┐
                    │              │
              Score < 60      Score ≥ 60
                    │              │
              Long-term      Outbound Sequence
              Nurture Pool      Entry
                                   │
                    Multi-Channel Sequence (Automated)
                           │
                    ┌──────┴──────┐
                    │              │
              No Reply          Reply
                    │              │
            Complete Seq    Classification (NLP)
            → Nurture Pool       │
                    ┌─────────────┴─────────────┐
                    │              │             │
               Interested   Not Now     Not Interested
                    │              │             │
             Appointment   90-day         Suppress + Log
               Booking    Re-engage Tag
```

### Cold Email Delivery Pipeline

```
Content Approval → List Verification → Domain Selection
                                        │
                              Throttle: X emails/hour
                                        │
                              Send via Warm Domain
                                        │
                          ┌─────────────┴─────────────┐
                          │              │             │
                      Delivered      Bounced      Spam
                          │              │             │
                   Track Engagement  Remove    Pause + Alert
                          │          + Verify
                   Track: Open,
                   Click, Reply
```

### Sales Handoff Pipeline

```
Meeting Outcome: Positive / Prospect Requests Pricing
                           │
              Gather Prospect Context Package
              (CRM, enrichment, sequence history, meeting notes)
                           │
              Create Opportunity Record in Sales-System
              (Source, score, ACV estimate, next steps)
                           │
              Evaluate Routing Rules
        ┌──────┼──────────────┬──────────────┐
        │      │              │              │
   Territory Segment    Skill-Based    Round-Robin
        │      │              │              │
        └──────┴──────────────┴──────────────┘
                           │
              Assign to Sales Rep
                           │
              Send Notification (Slack + CRM + Email)
                           │
              Start 48-Hour Follow-Up Timer
              ═══════════════════════════════
              Timer Expires? → Escalate to Ops
                             │
              Sales Activity Detected? → Log, Complete
```

### CRM Routing Pipeline

```
New Prospect Created / Score Updated
              │
     ┌───────┴────────┐
     │                 │
  Score < 60      Score ≥ 60
     │                 │
  Nurture Pool         │
                  ┌────┴────┐
                  │         │
              Existing   New Prospect
              Prospect?   (No Match)
                  │         │
           Merge Data     Entry
                  │         │
           Recalculate      │
           Score + Route    │
                            │
                    Evaluate Routing Rules
              ┌───────┼────────┬──────────┐
              │       │        │          │
           Existing  Segment  Skill    Round-
           Relation Specialist  -Based   Robin
              │       │        │          │
              └───────┴────────┴──────────┘
                            │
                    Assign to SDR/BDR
                            │
                    Add to Queue (Max 150)
                            │
                    Notify Assignee
                            │
          ┌─────────────────┴─────────────────┐
          │                                   │
    Queue < 150                          Queue ≥ 150
          │                                   │
    Prospect Active                    Overflow Pool
    in Sequence                           │
                                    Flag for Daily
                                    Team Lead Review
```

## 3. Cross-System Automation Triggers

| Source System | Trigger Event | Action in Client-Acquisition |
|---|---|---|
| **Lead-Gen-System** | New lead captured | Score lead, route to appropriate acquisition sequence |
| **Lead-Gen-System** | Lead magnet download | Add to inbound nurture sequence |
| **Content-System** | New case study published | Insert into active outreach sequences as social proof touch |
| **Content-System** | New lead magnet created | Update landing pages, trigger distribution for inbound acquisition |
| **Sales-System** | Deal closed won | Move prospect to client pool, trigger referral ask sequence |
| **Sales-System** | Deal closed lost | Tag with loss reason, move to re-engagement pool or archive |
| **Analytics-System** | Channel CAC exceeds threshold | Pause channel, alert operator, trigger channel review |
| **Analytics-System** | Conversion rate drops >20% | Alert operator, trigger sequence refresh |
| **Analytics-System** | Funnel bottleneck detected | Alert operator, flag stage for optimization, trigger funnel review |
| **Analytics-System** | Channel mix imbalance (>50% from single channel) | Alert operator, trigger diversification review |
| **Sales-System** | Opportunity created from handoff | Confirm handoff success, log pipeline entry, start follow-up timer |
| **Sales-System** | Opportunity closed (won/lost) | Capture outcome data, feed back to scoring model, update channel attribution |
| **Sales-System** | No Sales activity on handoff >48 hours | Escalate to Operations-Agent, reassign or re-engage prospect |
| **Automation-System** | Daily health check | Verify all sending infrastructure operational, report issues |
| **Research-Agent** | New market intelligence | Update prospect segments, adjust outreach angles |

---

## 4. MCP Orchestration Sequences

### Prospect Intelligence Gathering

```
1. WebSearch → Research-Agent: Find trigger events for prospect companies
   - Recent funding, leadership changes, product launches, expansions
2. WebFetch → Company website, LinkedIn, Crunchbase for enrichment data
3. Write → Update prospect record with intelligence data
4. TaskCreate → Notify operator if high-intent prospect identified
```

### Outreach Campaign Launch

```
1. WebSearch → Research-Agent: Gather industry-specific talking points
2. Content-System: Generate outreach copy variants (3 subject lines, 2 body variants)
3. Write → Compile sequence in CRM/platform
4. Automation-System: Schedule sequence start, set throttling rules
5. Monitor → Watch first 24 hours of sending for deliverability issues
6. TaskCreate → Report initial performance at 48-hour mark
```

### Sales Handoff Execution

```
1. Sales-System: Confirm meeting outcome is positive (or pricing request received)
2. WebSearch → Research-Agent: Refresh prospect intelligence (recent news, trigger events)
3. CRM: Gather context package (engagement history, enrichment data, sequence notes)
4. Write → Create opportunity record in Sales-System pipeline with full context
5. CRM: Evaluate routing rules → assign to appropriate Sales rep
6. Automation-System: Send handoff notification (Slack + email + CRM alert)
7. Monitor → Set 48-hour follow-up timer; watch for Sales activity
8. TaskCreate → If timer expires without activity, create escalation task for Operations-Agent
```

### Funnel Performance Monitoring

```
1. Analytics-System: Pull funnel stage data for all channels (last 7 days)
2. Automation-System: Calculate stage conversion rates, velocity, volume by channel
3. Analytics-System: Compare to targets and historical baselines
4. WebSearch → Research-Agent: Research market/competitive context for any anomalies
5. Write → Generate funnel health report with bottleneck flags and recommendations
6. Automation-System: Route report to subscribed agents (Operator, Acquisition Lead)
7. TaskCreate → Create optimization tasks for each flagged bottleneck
8. Automation-System: If critical bottleneck detected, trigger immediate alert
```

---

## 5. Scheduled Jobs

| Job | Schedule | Description |
|---|---|---|
| Outbound Sequence Execution | Every 2 hours 8am–6pm, Mon–Fri | Process and send next touches in active sequences |
| Cold Email Reputation Check | Daily 6:00 AM | Check domain reputation, blacklist status, deliverability |
| List Cleaning | Weekly Sunday 4:00 AM | Verify all active list emails, remove invalid addresses |
| Partnership Performance Review | Weekly Monday 7:00 AM | Calculate partner KPIs, flag underperformers |
| Referral Status Check | Daily 8:00 AM | Process pending referral rewards, check attribution windows |
| Prospect Nurture Rotation | Daily 6:00 AM | Advance nurture sequences based on engagement, move inactive to archive |
| Compliance Audit | Monthly 1st at 5:00 AM | Verify opt-out processing, suppression list accuracy, consent records |
| Sequence Performance Analysis | Weekly Friday 4:00 PM | Calculate open, reply, meeting rates per sequence; flag underperformers |
| CRM Routing Audit | Weekly Monday 5:00 AM | Review routing rule accuracy, overflow queue depth, reassignment counts, fairness analysis |
| Sales Handoff Review | Daily 8:00 AM | Check pending handoffs, verify context packages sent, flag 48-hour escalations |
| Prospect Scoring Refresh | Daily 5:00 AM | Recalculate fit + intent scores for all active prospects based on latest engagement |
| Funnel Monitoring Report | Weekly Friday 3:00 PM | Generate funnel health report: stage conversion rates, velocity, bottlenecks, channel mix |
| Channel Scaling Assessment | Monthly 1st at 6:00 AM | Evaluate channel capacity, scaling readiness, recommend new tests |

---

## 6. Error Handling & Self-Healing

| Error Pattern | Detection | Auto-Recovery | Escalation |
|---|---|---|---|
| Email bounce >5% | Daily deliverability report | Reduce send volume by 50%, increase verification rigor | Alert if persists >3 days |
| Spam complaint >0.1% | Real-time complaint tracking | Pause sending, review list quality | Immediate operator alert |
| Domain blacklisted | Blacklist monitoring (hourly) | Stop sending on domain, activate backup domain | Operator notified with remediation steps |
| Inbox placement <90% | Weekly inbox placement test | Reduce daily volume, increase warm-up sends | Alert if persists >7 days |
| Send platform API failure | Real-time error detection | Failover to secondary sending platform | Operator notified after 3 retries |
| Calendar integration down | Health check | Attempt reconnect, use fallback calendar provider | Alert after 4 failed reconnects |
| CRM sync failure | Health check | Queue data, retry with backoff (3x) | Alert after 3 consecutive failures |
| Reply classification failed | Real-time | Default to manual review queue | Notify operator for labeling |
| CRM routing rule conflict | Prospect creation event | Apply highest-priority rule, log conflict, flag for audit | Notify Operations-Agent on weekly audit |
| Sales handoff context incomplete | Handoff trigger | Send partial context, flag missing fields, queue enrichment | Notify operator for manual review |
| Sales handoff assignment error | No matching routing rule | Assign to unassigned pool, notify team lead | Escalate if unassigned > 4 hours |
| Follow-up timer expiry (48h) | Timer completion | Escalate to Operations-Agent, re-flag prospect for review | Notify Acquisition lead |
| Funnel bottleneck detected | Weekly analysis | Flag bottleneck stage, create optimization task, route to operator | Notify if 2+ consecutive weeks |
