# Gumroad Integration Plan

> **Purpose:** Plan and document Gumroad API integration steps.
> **Owner:** Sales-Agent
> **Status:** 🔴 Not implemented

## Overview

Gumroad provides a REST API and webhooks for tracking sales, calculating revenue, and attributing purchases to channels.

## Integration Steps

### 1. API Key Provisioning (Blocked)
- **Action:** Generate Gumroad access token from Settings → Advanced → API
- **Blocker:** Manual step — user must log into Gumroad and generate token
- **Required env vars:** `GUMROAD_API_KEY`, `GUMROAD_PRODUCT_ID`
- **Dependency:** User action

### 2. Sale Tracking via API
- **Endpoint:** `GET https://api.gumroad.com/v2/sales`
- **Frequency:** Daily batch or webhook-driven
- **Data:** Sale amount, product, customer, timestamp, referrer
- **Script:** `Revenue/Scripts/fetch_gumroad_sales.py` (to be created)

### 3. Webhook Setup
- **Endpoint:** Configure Gumroad webhook → Business-OS endpoint
- **Events:** `sale`, `refund`, `dispute`
- **Action:** On sale event → log to Revenue/Reports/ + attribution update

### 4. Revenue Reports
- **Daily:** Fetch previous day sales, append to daily report
- **Weekly:** Aggregate by channel, update attribution
- **Monthly:** Full revenue report with channel breakdown

## Required Infrastructure

| Item | Status | Owner |
|------|--------|-------|
| Gumroad API key | 🔴 Not provisioned | User |
| Revenue report script | 🔴 Not created | Revenue-Agent |
| Gumroad webhook receiver | 🔴 Not implemented | Revenue-Agent |
| Revenue dashboard | 🔴 Not created | Revenue-Agent |
