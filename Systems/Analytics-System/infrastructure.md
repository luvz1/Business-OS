# 📊 Analytics-System — Infrastructure

---

## 1. Tech Stack Architecture

```
DATA SOURCES
─────────────────────────────────────
System APIs ──── Database Replication ──── Event Streams ──── External APIs
    │
INGESTION LAYER
─────────────────────────────────────
ETL Workers (Python / Apache Airflow)
Stream Processor (Kafka / RabbitMQ)
API Fetcher (Scheduled jobs)
Webhook Receiver (Real-time events)
    │
DATA LAKE (Raw Storage)
─────────────────────────────────────
S3 / Cloud Storage
    ├── raw/{system}/{date}/{data}.json
    ├── staging/{system}/{date}/{data}.parquet
    └── archive/{year}/{month}/{system}/
    │
DATA WAREHOUSE
─────────────────────────────────────
Processing: dbt / SQL-based transformations
Storage: ClickHouse / PostgreSQL / TimescaleDB
    ├── staging (raw, cleaned)
    ├── marts (per-system aggregated views)
    └── metrics (pre-calculated KPIs)
    │
ANALYTICS ENGINE
─────────────────────────────────────
Python (pandas, numpy, prophet, sklearn)
SQL (window functions, aggregations, CTEs)
Jupyter Notebooks (Ad-hoc analysis)
    │
OUTPUT LAYER
─────────────────────────────────────
Dashboard: Grafana / Metabase
Reports: Python (ReportLab, Jinja) → Email / Slack
API: GraphQL / REST for system consumption
Exports: CSV, Parquet, JSON
Alerts: Webhook → PagerDuty / Slack / Email
```

---

## 2. Data Warehouse Schema

### Star Schema Design

```
FACT TABLES:
─────────────────────────────────────
fact_transactions
    transaction_id, customer_id, product_id, offer_id,
    amount, currency, status, timestamp, channel_id

fact_content_performance
    content_id, platform_id, impressions, reach,
    engagement_count, clicks, shares, timestamp

fact_lead_events
    lead_id, source_id, campaign_id, stage,
    converted_flag, converted_at, timestamp

fact_executions
    execution_id, automation_id, status,
    duration_ms, error_code, timestamp

DIMENSION TABLES:
─────────────────────────────────────
dim_customers
dim_content
dim_platforms
dim_channels
dim_campaigns
dim_offers
dim_date
dim_time

AGGREGATED TABLES:
─────────────────────────────────────
agg_daily_revenue
agg_daily_traffic
agg_daily_engagement
agg_daily_conversions
agg_monthly_cohorts
agg_weekly_forecasts
```

---

## 3. ETL Pipeline Architecture

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  SOURCE SYSTEMS  │───▶│  STAGING LAYER   │───▶│  DATA WAREHOUSE  │
│  (All 8 systems) │    │  (Raw, timestamp) │   │  (Cleaned, typed)│
└──────────────────┘    └──────────────────┘    └──────────────────┘
        │                       │                        │
        │                       │                        │
        ▼                       ▼                        ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  API Pulls       │    │  Data Quality    │    │  Data Marts      │
│  DB Replication  │    │  Validation      │    │  Per-System      │
│  File Imports    │    │  Deduplication   │    │  Aggregations    │
└──────────────────┘    └──────────────────┘    └──────────────────┘
```

### ETL Workers

| Worker | System Sources | Schedule | Data Volume |
|---|---|---|---|
| content_etl | Content-System DB | Hourly | ~1K rows/hr |
| lead_gen_etl | Lead-Gen-System DB | Hourly | ~500 rows/hr |
| sales_etl | Sales-System DB, Payment API | Hourly | ~200 rows/hr |
| offer_etl | Offer-System DB | Hourly | ~100 rows/hr |
| distribution_etl | Distribution-System DB | Daily | ~10K rows/day |
| acquisition_etl | Client-Acquisition-System DB | Hourly | ~500 rows/hr |
| automation_etl | Automation-System DB | Hourly | ~5K rows/hr |
| external_etl | Google Analytics, Social APIs | Daily | ~50K rows/day |

---

## 4. Dashboard Infrastructure

### Dashboard Stack

```
Data Warehouse (ClickHouse / PostgreSQL)
    │
    ▼
Query Layer (SQL APIs, Caching Layer)
    │
    ├── Grafana (Interactive Dashboards)
    │   ├── Executive Dashboard
    │   ├── Per-System Dashboards (x8)
    │   ├── Real-Time Monitoring
    │   └── Alert Dashboard
    │
    ├── Metabase (Self-Service Analytics)
    │   ├── Ad-hoc Query Builder
    │   ├── Data Exploration
    │   └── Scheduled Email Reports
    │
    └── Custom API (System Data Consumption)
        ├── Agent-facing endpoints
        ├── System integration endpoints
        └── External reporting API
```

### Dashboard Performance Requirements

| Metric | Target | Action if Missed |
|---|---|---|
| Dashboard load time | <3 seconds | Optimize queries, add caching |
| Query response time (P95) | <5 seconds | Add indexes, materialize views |
| Concurrent dashboard users | 10+ | Scale query capacity |
| Data freshness | <1 hour | Increase ETL frequency |
| Uptime | 99.9% | Redundant dashboard servers |

---

## 5. Alert Infrastructure

```
Anomaly Detection Engine
    │
    ├── Statistical Methods:
    │   ├── Z-score (detect outliers)
    │   ├── Moving average deviation
    │   ├── Seasonal decomposition
    │   └── Percentile-based thresholds
    │
    ├── Threshold Rules:
    │   ├── Hard limits (revenue < $0)
    │   ├── Relative changes (>20% week-over-week)
    │   ├── Rate of change (>2 std deviations)
    │   └── Composite (multiple metrics crossing thresholds)
    │
    └── Alert Routing:
        ├── CRITICAL → PagerDuty / Phone (immediate)
        ├── WARNING → Slack / Email (within 15 min)
        └── INFO → Dashboard / Log (next review cycle)
```

---

## 6. Data Retention & Archival

| Data Type | Hot Storage | Warm Storage | Cold Storage | Deletion |
|---|---|---|---|---|
| Raw events | 30 days | 90 days (compressed) | 1 year (archived) | After 1 year |
| Aggregated metrics | 90 days | 1 year | 2 years | After 2 years |
| User/customer data | Indefinite | — | — | On deletion request |
| Dashboards | Current + 30 days | — | — | — |
| Reports | Current + 90 days | 1 year | — | After 2 years |
| Forecast models | Current version | Previous 2 versions | — | After 1 year |
| Error logs | 7 days | 30 days | 90 days | After 90 days |

---

## 7. Scaling Thresholds

| Resource | Current Limit | Scale Trigger | Scale Action |
|---|---|---|---|
| ETL workers | — | Queue > 50 pending jobs | +2 ETL workers |
| Warehouse queries | — | Query response > 5s P95 | Add indexes, materialize views |
| Dashboard load | — | Load time > 3s | Add query cache, CDN for assets |
| Alert volume | — | > 50 alerts/hour | Deduplicate, adjust thresholds |
| Data storage | — | > 80% of allocated | Archive to cold storage |
| Stream ingestion | — | > 10K events/min | Add stream partitions |

---

## 8. Disaster Recovery

| Scenario | RTO | RPO | Recovery Plan |
|---|---|---|---|
| Data warehouse failure | 1 hour | <15 min | Failover to read replica, rebuild from batch |
| ETL pipeline failure | 30 min | <1 hour | Replay failed batches from raw storage |
| Dashboard server down | 5 min | 0 | Restart, failover to secondary |
| Data corruption | 2 hours | <1 hour | Restore from backup, replay events |
| Full analytics outage | 4 hours | <15 min | Deploy to secondary region |
| API rate limit exceeded | 1 hour | — | Queue requests, spread across windows |
| Third-party API deprecation | 1 week | — | Migrate to new API, validate data continuity |

---

## 9. Infrastructure Requirements

| Resource | Development | Production | Scaled |
|---|---|---|---|
| ETL Workers | 1 | 2-3 | 5-10 |
| Warehouse Storage | 10GB | 100GB | 1TB+ |
| Dashboard Instances | 1 | 2 (HA) | 2+ (HA + cache) |
| RAM per Worker | 512MB | 1GB | 2-4GB |
| Alert Engine | Basic | Rules-based | ML-enhanced |
| Query Cache | None | Redis | Redis Cluster |
| Report Generation | Manual | Scheduled | On-demand + scheduled |
| Data Export API | None | REST | GraphQL |
