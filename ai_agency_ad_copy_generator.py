#!/usr/bin/env python3
"""
AI Agency Ad Copy & Creative Brief Generator
Zero-dependency Python CLI tool — generates ad copy, headlines, CTAs,
creative briefs, and A/B test variants across 6 platforms and 15 industries.

Usage:
  python ai_agency_ad_copy_generator.py
  python ai_agency_ad_copy_generator.py --batch --industry saas --platform google
  python ai_agency_ad_copy_generator.py --sample
  python ai_agency_ad_copy_generator.py --help
"""

import argparse
import csv
import json
import os
import random
import sys
import textwrap
from datetime import datetime
from pathlib import Path

# ─── Platform Definitions ───────────────────────────────────────────────────

PLATFORMS = {
    "google": {
        "name": "Google Ads",
        "formats": ["Responsive Search Ad", "Display Ad", "Performance Max"],
        "max_headlines": 5,
        "max_descriptions": 3,
        "char_limits": {"headline": 30, "description": 90, "cta": 25},
    },
    "meta": {
        "name": "Meta / Facebook Ads",
        "formats": ["Single Image", "Carousel", "Video", "Collection"],
        "max_headlines": 3,
        "max_descriptions": 2,
        "char_limits": {"primary_text": 125, "headline": 40, "description": 30},
    },
    "linkedin": {
        "name": "LinkedIn Ads",
        "formats": ["Sponsored Content", "Message Ad", "Text Ad", "Dynamic Ad"],
        "max_headlines": 2,
        "max_descriptions": 2,
        "char_limits": {"headline": 70, "intro": 600, "description": 150},
    },
    "twitter": {
        "name": "X / Twitter Ads",
        "formats": ["Promoted Tweet", "Promoted Account", "Trend Takeover"],
        "max_headlines": 1,
        "max_descriptions": 1,
        "char_limits": {"tweet": 280, "card_title": 70, "card_desc": 150},
    },
    "tiktok": {
        "name": "TikTok Ads",
        "formats": ["In-Feed Video", "Spark Ad", "Brand Takeover", "TopView"],
        "max_headlines": 1,
        "max_descriptions": 1,
        "char_limits": {"video_script": 350, "caption": 150, "cta": 25},
    },
    "email": {
        "name": "Email Marketing",
        "formats": ["Promotional", "Nurture", "Re-engagement", "Newsletter Header"],
        "max_headlines": 2,
        "max_descriptions": 1,
        "char_limits": {"subject": 60, "preheader": 100, "body": 500},
    },
}

INDUSTRIES = [
    "saas", "ecommerce", "healthcare", "finance", "realestate",
    "education", "legal", "construction", "hospitality", "professional_services",
    "nonprofit", "manufacturing", "technology", "agency", "franchise",
]

# ─── Ad Copy Templates ──────────────────────────────────────────────────────

AD_TEMPLATES = {
    "google": {
        "saas": {
            "headlines": [
                "Automate {pain_point} in Minutes",
                "Your All-in-One {solution} Platform",
                "{metric}% Faster Workflows Today",
                "Trusted by {count}+ SaaS Teams",
                "Stop Wasting Time on {pain_point}",
                "Scale Your {solution} Instantly",
                "No-Code {solution} for Teams",
                "Cut Costs by {metric}% with AI",
                "{solution} Built for Growth",
                "From {pain_point} to Profit in Days",
                "The {industry} Platform You Need",
                "Streamline Your {pain_point} Process",
            ],
            "descriptions": [
                "Eliminate manual {pain_point}. Our {solution} platform helps {industry} teams automate workflows, reduce errors, and save {metric}% on operational costs. Start free.",
                "Join {count}+ {industry} companies using {solution} to transform their {pain_point}. Get 24/7 support, enterprise security, and measurable results in week one.",
                "Stop juggling spreadsheets and tools. {solution} centralizes your {pain_point} management, integrates with your stack, and delivers {metric}% efficiency gains out of the box.",
            ],
            "ctas": [
                "Start Free Trial", "Book a Demo", "Get a Quote",
                "See How It Works", "Try It Free →", "Schedule a Call",
            ],
        },
        "ecommerce": {
            "headlines": [
                "Boost Sales by {metric}% Automatically",
                "AI-Powered {solution} for Stores",
                "Convert More Visitors Today",
                "{count}+ Brands Trust {solution}",
                "Fix Your {pain_point} Problem",
                "Increase AOV with Smarter {solution}",
                "Automate {pain_point} & Watch Revenue Grow",
                "The #1 {solution} for {industry}",
            ],
            "descriptions": [
                "Your {industry} store is leaving money on the table. {solution} helps you optimize {pain_point}, increase average order value by {metric}%, and retain more customers. Shopify, WooCommerce, Magento — works with all.",
                "Stop losing sales to {pain_point}. {solution} automates your {pain_point} management, personalizes the shopping experience, and helped {count}+ stores increase revenue by {metric}%.",
            ],
            "ctas": [
                "Start Free Trial", "See the Platform", "Get a Demo",
                "Boost Your Sales →", "Install Now", "Learn More",
            ],
        },
        "healthcare": {
            "headlines": [
                "HIPAA-Compliant {solution} for Practices",
                "Reduce {pain_point} by {metric}%",
                "Better Patient Outcomes with {solution}",
                "{count}+ Practices Trust {solution}",
                "Streamline Your {pain_point} Workflow",
                "AI-Powered {solution} for Providers",
            ],
            "descriptions": [
                "Improve patient care and reduce administrative burden. {solution} helps {industry} providers automate {pain_point}, reduce wait times by {metric}%, and maintain full HIPAA compliance.",
                "{count}+ healthcare organizations use {solution} to transform their {pain_point}. Enterprise-grade security, seamless EHR integration, and measurable improvements in patient satisfaction.",
            ],
            "ctas": [
                "Book a Demo", "See Compliance Details", "Get Started",
                "Request a Pilot", "Talk to Sales", "Watch Overview",
            ],
        },
        "finance": {
            "headlines": [
                "Secure {solution} for Financial Teams",
                "Reduce {pain_point} by {metric}%",
                "SOC 2 Compliant {solution}",
                "Trusted by {count}+ Finance Teams",
                "Automate {pain_point} & Stay Compliant",
                "Enterprise-Grade {solution} for {industry}",
            ],
            "descriptions": [
                "Financial teams trust {solution} to automate {pain_point} securely. SOC 2 Type II certified, bank-level encryption, and {metric}% efficiency gains. Used by {count}+ finance departments.",
                "Stop risking compliance errors in {pain_point}. {solution} provides automated workflows, audit trails, and real-time reporting for {industry} teams. Deploy in days, not months.",
            ],
            "ctas": [
                "Book a Demo", "View Security", "Start Free Trial",
                "Talk to Our Team", "Get a Quote",
            ],
        },
    },
    "meta": {
        "saas": {
            "headlines": [
                "Automate {pain_point} — {metric}% Faster",
                "Your Team Needs {solution}",
                "Stop Doing {pain_point} Manually",
            ],
            "descriptions": [
                "Trusted by {count}+ {industry} teams. {solution} eliminates {pain_point} so you can focus on growth. See why teams are switching.",
                "Cut {pain_point} time by {metric}% with {solution}. No coding, no hassle. Start your free trial today.",
            ],
        },
        "ecommerce": {
            "headlines": [
                "Boost AOV by {metric}% with {solution}",
                "Stop Losing Sales to {pain_point}",
                "The {solution} Your Store Needs",
            ],
            "descriptions": [
                "{count}+ stores use {solution} to fix {pain_point} and boost revenue. Works with Shopify, WooCommerce, and BigCommerce. See results in week one.",
                "Don't let {pain_point} kill your conversions. {solution} automates the process and increases AOV by {metric}%. Start your free trial.",
            ],
        },
    },
    "linkedin": {
        "saas": {
            "headlines": ["{solution}: {metric}% Faster {pain_point} for {industry} Teams"],
            "descriptions": [
                "Stop losing productivity to {pain_point}. {solution} helps {industry} leaders automate workflows, reduce errors, and save {metric}% on operations. Trusted by {count}+ companies.",
                "The smartest {industry} teams use {solution} to eliminate {pain_point}. Join {count}+ professionals who've transformed their workflow. Book a demo today.",
            ],
        },
        "professional_services": {
            "headlines": ["{solution} for Modern {industry} Firms"],
            "descriptions": [
                "Leading {industry} firms use {solution} to solve {pain_point}. Reduce overhead by {metric}%, improve client satisfaction, and scale without adding headcount. See how.",
                "Your competitors already use {solution}. Don't get left behind. {count}+ {industry} professionals trust us to eliminate {pain_point} and drive growth.",
            ],
        },
    },
    "twitter": {
        "saas": {
            "headlines": ["{solution} for {industry}"],
            "descriptions": [
                "Automate {pain_point} with {solution}. {metric}% faster, {count}+ teams, zero code. Try it free →",
            ],
        },
        "ecommerce": {
            "headlines": ["{solution} for {industry}"],
            "descriptions": [
                "Stop losing sales to {pain_point}. {solution} helps {count}+ stores boost AOV by {metric}%. Try it free →",
            ],
        },
    },
    "tiktok": {
        "saas": {
            "headlines": ["{solution} in 60 Seconds"],
            "descriptions": [
                "POV: You automate {pain_point} with {solution} and your team gets {metric}% of their week back. Here's how it works 👇",
            ],
        },
    },
    "email": {
        "saas": {
            "headlines": [
                "Stop Wasting Time on {pain_point}",
                "Your {solution} Upgrade is Here",
            ],
            "descriptions": [
                "Hi {prospect_name},\n\nI noticed your team spends time on {pain_point}. {solution} can automate that in under a week — {metric}% faster, {count}+ teams already using it.\n\nWant to see a 2-minute demo?\n\nBest,\n{your_name}",
            ],
        },
    },
}

# ─── Creative Brief Templates ───────────────────────────────────────────────

CREATIVE_BRIEF = """# Creative Brief: {campaign_name}

**Date:** {date}
**Client/Product:** {product_name}
**Platform:** {platform_name}
**Industry:** {industry_name}
**Target Audience:** {target_audience}

---

## 1. Campaign Objective
{objective}

## 2. Key Message
{key_message}

## 3. Value Proposition
{value_proposition}

## 4. Tone & Voice
{tone_voice}

## 5. Ad Formats
{ad_formats}

## 6. Creative Assets Needed
{creative_assets}

## 7. Success Metrics
{success_metrics}

## 8. Competitor Considerations
{competitor_notes}

---

*Generated by AI Agency Ad Copy & Creative Brief Generator*
"""

# ─── Tone / Voice Options ───────────────────────────────────────────────────

TONES = [
    "Professional & Trustworthy",
    "Bold & Disruptive",
    "Friendly & Approachable",
    "Urgent & Scarcity-Driven",
    "Educational & Informative",
    "Inspirational & Aspirational",
    "Direct & No-Nonsense",
    "Witty & Humorous",
    "Empathetic & Supportive",
    "Authoritative & Expert",
]

# ─── Industry Pain Points & Solutions ───────────────────────────────────────

INDUSTRY_DATA = {
    "saas": {
        "pain_points": [
            "manual data entry", "customer onboarding", "churn reduction",
            "ticket management", "feature requests", "user engagement",
            "integration management", "billing operations",
        ],
        "solutions": [
            "AI Operations Platform", "Customer Success Suite",
            "Workflow Automation Engine", "Analytics Dashboard",
            "User Onboarding SDK", "Churn Prediction Tool",
        ],
        "target_audiences": [
            "SaaS founders and CTOs", "Product managers at B2B companies",
            "Customer success teams", "Engineering leaders",
        ],
        "metrics": ["30", "45", "60", "75", "80", "50", "40"],
        "counts": ["500", "1000", "2000", "5000", "10000", "25000"],
    },
    "ecommerce": {
        "pain_points": [
            "cart abandonment", "low AOV", "customer retention",
            "inventory management", "shipping costs", "returns processing",
            "product discovery", "checkout friction",
        ],
        "solutions": [
            "Conversion Optimization Suite", "AI Product Recommender",
            "Abandoned Cart Recovery", "Smart Inventory Engine",
            "Customer Retention Platform", "Personalization Engine",
        ],
        "target_audiences": [
            "E-commerce store owners", "DTC brand founders",
            "Marketing directors at retail brands", "Growth teams",
        ],
        "metrics": ["25", "35", "45", "55", "65", "40"],
        "counts": ["200", "500", "1000", "2500", "5000"],
    },
    "healthcare": {
        "pain_points": [
            "patient scheduling", "intake processing", "compliance reporting",
            "medical billing", "patient follow-ups", "record management",
            "telehealth setup", "insurance verification",
        ],
        "solutions": [
            "Patient Management Platform", "HIPAA-Compliant Automation",
            "Telehealth Integration Suite", "Medical Billing Engine",
            "Patient Engagement System", "Compliance Dashboard",
        ],
        "target_audiences": [
            "Practice administrators", "Healthcare IT directors",
            "Clinic owners", "Hospital operations managers",
        ],
        "metrics": ["40", "50", "60", "70", "80"],
        "counts": ["100", "250", "500", "1000", "2500"],
    },
    "finance": {
        "pain_points": [
            "manual reconciliation", "compliance reporting", "invoice processing",
            "fraud detection", "expense management", "audit preparation",
            "payment tracking", "financial forecasting",
        ],
        "solutions": [
            "Financial Automation Suite", "AI Audit Engine",
            "Compliance Management Platform", "Smart Reconciliation Tool",
            "Expense Intelligence Dashboard", "Fraud Detection System",
        ],
        "target_audiences": [
            "CFOs and finance directors", "Accounting teams",
            "Compliance officers", "Financial analysts",
        ],
        "metrics": ["50", "60", "70", "80", "90"],
        "counts": ["150", "300", "750", "1500", "3000"],
    },
    "realestate": {
        "pain_points": [
            "lead qualification", "property showings", "document management",
            "client follow-ups", "market analysis", "listing management",
            "commission tracking", "transaction coordination",
        ],
        "solutions": [
            "Real Estate CRM", "AI Lead Scoring Engine",
            "Transaction Management Platform", "Property Match Engine",
            "Client Retention Suite", "Market Intelligence Dashboard",
        ],
        "target_audiences": [
            "Real estate agents and brokers", "Property managers",
            "Real estate investors", "Mortgage professionals",
        ],
        "metrics": ["35", "45", "55", "65", "75"],
        "counts": ["200", "500", "1000", "2000", "5000"],
    },
    "education": {
        "pain_points": [
            "student enrollment", "content distribution", "grading workflow",
            "parent communication", "course scheduling", "attendance tracking",
            "learning analytics", "curriculum management",
        ],
        "solutions": [
            "Student Management Platform", "AI Learning Engine",
            "Communication Hub", "Assessment Automation Tool",
            "Enrollment Intelligence System", "Analytics Dashboard",
        ],
        "target_audiences": [
            "School administrators", "EdTech founders",
            "Curriculum directors", "University IT departments",
        ],
        "metrics": ["30", "40", "50", "60", "70"],
        "counts": ["50", "100", "250", "500", "1000"],
    },
    "legal": {
        "pain_points": [
            "document review", "billing tracking", "case management",
            "client intake", "contract analysis", "deadline management",
            "discovery process", "compliance monitoring",
        ],
        "solutions": [
            "Legal Practice Management Suite", "AI Document Review Engine",
            "Case Management Platform", "Client Intake Automation",
            "Contract Analysis Tool", "Billing & Time Tracking System",
        ],
        "target_audiences": [
            "Law firm partners", "Legal operations managers",
            "Solo practitioners", "Corporate legal departments",
        ],
        "metrics": ["40", "50", "60", "70", "80"],
        "counts": ["100", "250", "500", "1000", "2000"],
    },
    "construction": {
        "pain_points": [
            "project scheduling", "estimating accuracy", "material tracking",
            "safety compliance", "change order management", "subcontractor coordination",
            "document control", "equipment maintenance",
        ],
        "solutions": [
            "Construction Management Platform", "AI Estimating Engine",
            "Project Intelligence Dashboard", "Safety Compliance System",
            "Subcontractor Management Suite", "Document Control Hub",
        ],
        "target_audiences": [
            "General contractors", "Construction project managers",
            "Estimators and preconstruction teams", "Safety directors",
        ],
        "metrics": ["30", "40", "50", "60", "70"],
        "counts": ["100", "250", "500", "1000", "2500"],
    },
    "hospitality": {
        "pain_points": [
            "booking management", "guest communication", "inventory control",
            "review management", "staff scheduling", "revenue optimization",
            "event coordination", "housekeeping operations",
        ],
        "solutions": [
            "Hospitality Management Suite", "Guest Experience Platform",
            "Revenue Optimization Engine", "Booking Intelligence System",
            "Staff Scheduling Automation", "Reputation Management Tool",
        ],
        "target_audiences": [
            "Hotel general managers", "Restaurant owners",
            "Event venue operators", "Travel agency owners",
        ],
        "metrics": ["25", "35", "45", "55", "65"],
        "counts": ["50", "150", "300", "600", "1000"],
    },
    "professional_services": {
        "pain_points": [
            "client reporting", "project scoping", "resource allocation",
            "time tracking", "invoice management", "proposal creation",
            "client onboarding", "utilization tracking",
        ],
        "solutions": [
            "Professional Services Automation", "AI Project Intelligence",
            "Resource Management Suite", "Client Portal Platform",
            "Automated Reporting Engine", "Proposal Generator",
        ],
        "target_audiences": [
            "Consulting firm partners", "Agency owners",
            "Professional services directors", "Operations managers",
        ],
        "metrics": ["35", "45", "55", "65", "75"],
        "counts": ["100", "250", "500", "1000", "2500"],
    },
    "nonprofit": {
        "pain_points": [
            "donor management", "grant tracking", "volunteer coordination",
            "impact reporting", "fundraising campaigns", "event management",
            "communication outreach", "donation processing",
        ],
        "solutions": [
            "Donor Management Platform", "Grant Intelligence Suite",
            "Volunteer Coordination Hub", "Impact Reporting Engine",
            "Fundraising Automation Tool", "Constituent CRM",
        ],
        "target_audiences": [
            "Nonprofit executive directors", "Development directors",
            "Grant managers", "Volunteer coordinators",
        ],
        "metrics": ["30", "40", "50", "60", "70"],
        "counts": ["50", "100", "250", "500", "1000"],
    },
    "manufacturing": {
        "pain_points": [
            "supply chain tracking", "quality control", "inventory management",
            "production scheduling", "equipment maintenance", "compliance reporting",
            "order fulfillment", "vendor management",
        ],
        "solutions": [
            "Manufacturing Intelligence Platform", "Supply Chain Automation",
            "Quality Management System", "Production Scheduling Engine",
            "Predictive Maintenance Suite", "Inventory Optimization Tool",
        ],
        "target_audiences": [
            "Plant managers", "Operations directors",
            "Supply chain managers", "Quality assurance leads",
        ],
        "metrics": ["30", "40", "50", "60", "70"],
        "counts": ["50", "150", "300", "600", "1000"],
    },
    "technology": {
        "pain_points": [
            "product development", "bug tracking", "sprint planning",
            "code review", "deployment management", "incident response",
            "documentation", "cross-team collaboration",
        ],
        "solutions": [
            "Engineering Intelligence Platform", "DevOps Automation Suite",
            "Project Management Hub", "Code Quality Engine",
            "Incident Response System", "Documentation Generator",
        ],
        "target_audiences": [
            "Engineering managers", "CTOs and VPs of Engineering",
            "Tech leads", "Product managers",
        ],
        "metrics": ["25", "35", "45", "55", "65"],
        "counts": ["100", "250", "500", "1000", "2500"],
    },
    "agency": {
        "pain_points": [
            "client reporting", "resource management", "project scoping",
            "proposal creation", "milestone tracking", "capacity planning",
            "client communication", "onboarding processes",
        ],
        "solutions": [
            "Agency Operations Platform", "Client Portal Suite",
            "Resource Planning Engine", "Automated Reporting Tool",
            "Proposal & SOW Generator", "Project Intelligence Dashboard",
        ],
        "target_audiences": [
            "Agency owners and founders", "Operations directors",
            "Account managers", "Project managers",
        ],
        "metrics": ["40", "50", "60", "70", "80"],
        "counts": ["50", "150", "300", "600", "1200"],
    },
    "franchise": {
        "pain_points": [
            "multi-location tracking", "brand compliance", "franchisee onboarding",
            "inventory across locations", "consistent marketing", "training management",
            "performance benchmarking", "royalty tracking",
        ],
        "solutions": [
            "Franchise Management Platform", "Multi-Location Operations Hub",
            "Brand Compliance Engine", "Franchisee Intelligence Suite",
            "Training & Onboarding System", "Performance Benchmarking Tool",
        ],
        "target_audiences": [
            "Franchise owners", "Franchise development directors",
            "Multi-unit operators", "Operations executives",
        ],
        "metrics": ["30", "40", "50", "60", "70"],
        "counts": ["25", "50", "100", "250", "500"],
    },
}

# ─── Helper Functions ───────────────────────────────────────────────────────

def pick_random(lst):
    return random.choice(lst) if lst else ""

def fill_template(template, industry, platform_name):
    """Fill template placeholders with industry-specific data."""
    data = INDUSTRY_DATA.get(industry, INDUSTRY_DATA["saas"])
    replacements = {
        "{pain_point}": pick_random(data["pain_points"]),
        "{solution}": pick_random(data["solutions"]),
        "{industry}": industry.replace("_", " ").title(),
        "{metric}": pick_random(data["metrics"]),
        "{count}": pick_random(data["counts"]),
        "{prospect_name}": "[Prospect Name]",
        "{your_name}": "[Your Name]",
        "{platform_name}": platform_name,
    }
    result = template
    for key, val in replacements.items():
        result = result.replace(key, val)
    return result

def generate_ad_copy(platform, industry, count=1):
    """Generate ad copy for a specific platform and industry."""
    platform_data = PLATFORMS[platform]
    platform_name = platform_data["name"]
    results = []

    templates = AD_TEMPLATES.get(platform, {})
    industry_templates = templates.get(industry, None)

    # Fallback to SaaS templates if industry not available
    if not industry_templates:
        industry_templates = templates.get("saas", {})
        if not industry_templates:
            # Generic fallback
            industry_templates = {
                "headlines": [f"Transform Your {industry.replace('_', ' ').title()} Operations"],
                "descriptions": [f"Streamline {industry.replace('_', ' ').title()} with our solution. Reduce costs, improve efficiency, and scale faster."],
                "ctas": ["Learn More", "Get Started", "Book a Demo"],
            }

    for i in range(count):
        headlines = [fill_template(h, industry, platform_name) for h in industry_templates.get("headlines", [])]
        descriptions = [fill_template(d, industry, platform_name) for d in industry_templates.get("descriptions", [])]
        ctas = industry_templates.get("ctas", ["Learn More"])

        copy = {
            "platform": platform_name,
            "platform_key": platform,
            "industry": industry.replace("_", " ").title(),
            "format": pick_random(platform_data["formats"]),
            "headlines": headlines[:platform_data["max_headlines"]],
            "descriptions": descriptions[:platform_data["max_descriptions"]],
            "cta": pick_random(ctas),
            "tone": pick_random(TONES),
            "char_limits": platform_data["char_limits"],
        }
        results.append(copy)

    return results

def generate_creative_brief(platform, industry, campaign_name="Ad Campaign"):
    """Generate a creative brief for a campaign."""
    platform_name = PLATFORMS[platform]["name"]
    industry_name = industry.replace("_", " ").title()
    data = INDUSTRY_DATA.get(industry, INDUSTRY_DATA["saas"])

    tone = pick_random(TONES)
    pain_point = pick_random(data["pain_points"])
    solution = pick_random(data["solutions"])
    audience = pick_random(data["target_audiences"])
    metric = pick_random(data["metrics"])

    brief = CREATIVE_BRIEF.format(
        campaign_name=campaign_name,
        date=datetime.now().strftime("%Y-%m-%d"),
        product_name=solution,
        platform_name=platform_name,
        industry_name=industry_name,
        target_audience=audience,
        objective=f"Drive awareness and conversions for {solution} by highlighting how it eliminates {pain_point} for {industry_name} teams.",
        key_message=f"Stop wasting time on {pain_point}. {solution} helps {industry_name} teams work {metric}% faster.",
        value_proposition=f"{solution} automates {pain_point}, saving {industry_name} teams {metric}% of their time while improving accuracy and reducing costs.",
        tone_voice=tone,
        ad_formats=", ".join(PLATFORMS[platform]["formats"]),
        creative_assets=f"- Headline variants (x{PLATFORMS[platform]['max_headlines']})\n- Description/video script (x{PLATFORMS[platform]['max_descriptions']})\n- Visual assets (platform-specific dimensions)\n- CTA button design",
        success_metrics=f"- CTR (target: 2.5%+)\n- Conversion rate (target: 3%+)\n- CPL (target: <${random.randint(15, 50)})\n- ROAS (target: 3x+)",
        competitor_notes=f"Key competitors in the {industry_name} space are investing heavily in {pain_point} automation. Differentiate by emphasizing ease of deployment and measurable {metric}% efficiency gains.",
    )
    return brief

def generate_html_report(ad_copies, brief, output_path):
    """Generate a styled HTML report of all ad copies and brief."""
    industry = ad_copies[0]["industry"] if ad_copies else "Agency"
    platform = ad_copies[0]["platform_key"] if ad_copies else "google"

    cards_html = ""
    for i, copy in enumerate(ad_copies, 1):
        headlines = " | ".join(copy["headlines"])
        descriptions = " | ".join(copy["descriptions"])
        cards_html += f"""
        <div class="ad-card">
            <div class="ad-badge">Ad Set {i} — {copy['format']}</div>
            <div class="ad-tone">Tone: {copy['tone']}</div>
            <div class="ad-section">
                <strong>Headlines:</strong>
                <ul>{''.join(f'<li>{h} <span class="char-count">({len(h)}/{copy["char_limits"].get("headline", 30)} chars)</span></li>' for h in copy["headlines"])}</ul>
            </div>
            <div class="ad-section">
                <strong>Descriptions:</strong>
                <ul>{''.join(f'<li>{d}</li>' for d in copy["descriptions"])}</ul>
            </div>
            <div class="ad-section">
                <strong>CTA:</strong> <span class="cta">{copy['cta']}</span>
            </div>
            <div class="ad-section">
                <strong>Platform:</strong> {copy['platform']} | <strong>Industry:</strong> {copy['industry']}
            </div>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Ad Copy & Creative Brief — {industry} | {platform.upper()}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0b0b0f; color: #e0e0e0; line-height: 1.6; padding: 2rem; }}
  .container {{ max-width: 900px; margin: 0 auto; }}
  h1 {{ font-size: 2rem; font-weight: 800; margin-bottom: 0.5rem; background: linear-gradient(135deg, #a78bfa, #60a5fa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }}
  .subtitle {{ color: #999; margin-bottom: 2rem; font-size: 0.95rem; }}
  .ad-card {{ background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06); border-radius: 16px; padding: 1.5rem; margin-bottom: 1.5rem; }}
  .ad-badge {{ display: inline-block; padding: 0.25rem 0.75rem; border-radius: 100px; font-size: 0.8rem; font-weight: 600; background: rgba(167, 139, 250, 0.15); color: #a78bfa; border: 1px solid rgba(167, 139, 250, 0.2); margin-bottom: 0.75rem; }}
  .ad-tone {{ font-size: 0.85rem; color: #888; margin-bottom: 1rem; font-style: italic; }}
  .ad-section {{ margin-bottom: 0.75rem; font-size: 0.92rem; }}
  .ad-section strong {{ color: #c4b5fd; }}
  .ad-section ul {{ list-style: none; padding-left: 0.5rem; margin-top: 0.25rem; }}
  .ad-section li {{ padding: 0.2rem 0; color: #ccc; }}
  .char-count {{ color: #777; font-size: 0.8rem; }}
  .cta {{ display: inline-block; padding: 0.3rem 1rem; background: linear-gradient(135deg, #7c3aed, #3b82f6); border-radius: 100px; font-weight: 600; font-size: 0.85rem; color: #fff; }}
  .brief-section {{ background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06); border-radius: 16px; padding: 2rem; margin-top: 2rem; }}
  .brief-section h2 {{ font-size: 1.3rem; margin-bottom: 1rem; color: #a78bfa; }}
  .brief-section pre {{ white-space: pre-wrap; font-family: inherit; color: #ccc; line-height: 1.8; }}
  .footer {{ text-align: center; margin-top: 3rem; color: #555; font-size: 0.85rem; }}
  .meta-info {{ display: flex; gap: 1.5rem; flex-wrap: wrap; margin-bottom: 2rem; }}
  .meta-info span {{ background: rgba(255,255,255,0.03); padding: 0.4rem 1rem; border-radius: 100px; font-size: 0.85rem; color: #aaa; border: 1px solid rgba(255,255,255,0.05); }}
  @media (max-width: 600px) {{ body {{ padding: 1rem; }} h1 {{ font-size: 1.5rem; }} }}
</style>
</head>
<body>
<div class="container">
  <h1>📢 Ad Copy Generator — {industry}</h1>
  <p class="subtitle">Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} | {platform.upper()} Campaign | {len(ad_copies)} ad sets</p>
  <div class="meta-info">
    <span>🎯 Platform: {ad_copies[0]['platform']}</span>
    <span>🏭 Industry: {industry}</span>
    <span>📋 Formats: {ad_copies[0]['format']}</span>
  </div>
  {cards_html}
  <div class="brief-section">
    <h2>📋 Creative Brief</h2>
    <pre>{brief}</pre>
  </div>
  <div class="footer">© 2026 AI Agency Ad Copy & Creative Brief Generator. Free to use and modify.</div>
</div>
</body>
</html>"""
    with open(output_path, "w") as f:
        f.write(html)
    return output_path

def generate_csv_report(ad_copies, output_path):
    """Export ad copies to CSV."""
    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Set", "Platform", "Industry", "Format", "Headlines", "Descriptions", "CTA", "Tone"])
        for i, copy in enumerate(ad_copies, 1):
            writer.writerow([
                i,
                copy["platform"],
                copy["industry"],
                copy["format"],
                " | ".join(copy["headlines"]),
                " | ".join(copy["descriptions"]),
                copy["cta"],
                copy["tone"],
            ])
    return output_path

def generate_markdown_report(ad_copies, brief, output_path):
    """Export ad copies to Markdown."""
    lines = [f"# Ad Copy Report — {ad_copies[0]['industry']} | {ad_copies[0]['platform'].upper()}\n"]
    lines.append(f"*Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n")
    lines.append(f"**Platform:** {ad_copies[0]['platform']} | **Industry:** {ad_copies[0]['industry']}\n")
    lines.append(f"**Format:** {ad_copies[0]['format']}\n---\n")

    for i, copy in enumerate(ad_copies, 1):
        lines.append(f"## Ad Set {i}\n")
        lines.append(f"**Tone:** {copy['tone']}\n")
        lines.append("**Headlines:**\n")
        for h in copy["headlines"]:
            lines.append(f"- {h}\n")
        lines.append("\n**Descriptions:**\n")
        for d in copy["descriptions"]:
            lines.append(f"- {d}\n")
        lines.append(f"\n**CTA:** {copy['cta']}\n")
        lines.append("---\n")

    lines.append("\n# Creative Brief\n\n")
    lines.append(brief)

    with open(output_path, "w") as f:
        f.writelines(lines)
    return output_path

# ─── Main CLI ────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="AI Agency Ad Copy & Creative Brief Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python ai_agency_ad_copy_generator.py
              python ai_agency_ad_copy_generator.py --interactive
              python ai_agency_ad_copy_generator.py --batch --industry saas --platform google --count 3
              python ai_agency_ad_copy_generator.py --industry ecommerce --platform meta --count 5
              python ai_agency_ad_copy_generator.py --sample
              python ai_agency_ad_copy_generator.py --brief --industry saas --platform linkedin
              python ai_agency_ad_copy_generator.py --list
        """),
    )

    parser.add_argument("--industry", "-i", choices=INDUSTRIES, default=None,
                        help="Target industry (default: interactive prompt)")
    parser.add_argument("--platform", "-p", choices=list(PLATFORMS.keys()), default=None,
                        help="Ad platform (default: interactive prompt)")
    parser.add_argument("--count", "-n", type=int, default=3,
                        help="Number of ad variants to generate (default: 3)")
    parser.add_argument("--batch", "-b", action="store_true",
                        help="Batch mode — generate all platforms for an industry")
    parser.add_argument("--brief", action="store_true",
                        help="Also generate a creative brief")
    parser.add_argument("--sample", action="store_true",
                        help="Generate sample output (SaaS + Google Ads)")
    parser.add_argument("--list", action="store_true",
                        help="List available industries and platforms")
    parser.add_argument("--output", "-o", default="ad_copy_output",
                        help="Output directory for reports (default: ad_copy_output)")
    parser.add_argument("--campaign", "-c", default="Ad Campaign",
                        help="Campaign name for creative briefs")

    args = parser.parse_args()

    # ── List mode ──
    if args.list:
        print("\n🏭 Available Industries:")
        for ind in INDUSTRIES:
            data = INDUSTRY_DATA.get(ind, INDUSTRY_DATA["saas"])
            print(f"  • {ind.replace('_', ' ').title()}")
            print(f"    Pain points: {', '.join(data['pain_points'][:3])}...")
            print(f"    Solutions: {', '.join(data['solutions'][:3])}...")

        print(f"\n📱 Available Platforms:")
        for key, plat in PLATFORMS.items():
            print(f"  • {key:<12} — {plat['name']:<25} ({', '.join(plat['formats'][:2])})")
        return

    # ── Sample mode ──
    if args.sample:
        print("\n📢 Generating sample ad copy (SaaS × Google Ads)...")
        industry = "saas"
        platform = "google"
        copies = generate_ad_copy(platform, industry, 3)
        brief = generate_creative_brief(platform, industry, "SaaS Growth Campaign")
    else:
        # ── Interactive mode ──
        if not args.industry:
            print("\n🏭 Available Industries:")
            for i, ind in enumerate(INDUSTRIES, 1):
                print(f"  {i}. {ind.replace('_', ' ').title()}")
            try:
                choice = input(f"\nSelect industry (1-{len(INDUSTRIES)}): ").strip()
                industry = INDUSTRIES[int(choice) - 1]
            except (ValueError, IndexError):
                print("Invalid selection, using 'saas'")
                industry = "saas"
        else:
            industry = args.industry

        if not args.platform and not args.batch:
            plat_keys = list(PLATFORMS.keys())
            print(f"\n📱 Available Platforms:")
            for i, pk in enumerate(plat_keys, 1):
                print(f"  {i}. {PLATFORMS[pk]['name']}")
            try:
                choice = input(f"\nSelect platform (1-{len(plat_keys)}): ").strip()
                platform = plat_keys[int(choice) - 1]
            except (ValueError, IndexError):
                print("Invalid selection, using 'google'")
                platform = "google"
        elif args.batch:
            platform = None
        else:
            platform = args.platform

        # Generate
        if platform:
            copies = generate_ad_copy(platform, industry, args.count)
            if args.brief:
                brief = generate_creative_brief(platform, industry, args.campaign)
            else:
                brief = "(Brief not requested — use --brief to generate)"
        else:
            # Batch mode: generate for all platforms
            copies = []
            for pk in PLATFORMS:
                copies.extend(generate_ad_copy(pk, industry, 1))
            brief = "Batch mode: creative brief available per-platform with --brief flag."

    # ── Output ──
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ind_key = industry
    plat_key = platform if platform else "all"
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    # HTML
    html_path = out_dir / f"ad_copy_{ind_key}_{plat_key}_{timestamp}.html"
    generate_html_report(copies, brief, str(html_path))
    print(f"  ✅ HTML report: {html_path}")

    # Markdown
    md_path = out_dir / f"ad_copy_{ind_key}_{plat_key}_{timestamp}.md"
    generate_markdown_report(copies, brief, str(md_path))
    print(f"  ✅ Markdown report: {md_path}")

    # CSV
    csv_path = out_dir / f"ad_copy_{ind_key}_{plat_key}_{timestamp}.csv"
    generate_csv_report(copies, str(csv_path))
    print(f"  ✅ CSV export: {csv_path}")

    # ── Summary ──
    print(f"\n📊 Summary:")
    print(f"  Industry: {industry.replace('_', ' ').title()}")
    print(f"  Platform: {copies[0]['platform'] if platform else 'All Platforms'}")
    print(f"  Ad Sets: {len(copies)}")
    print(f"  Tone: {copies[0]['tone']}")
    print(f"  Creative Brief: {'✅ Included' if args.brief or args.sample else '❌ Not requested (use --brief)'}")
    print(f"\n  💡 Next steps:")
    print(f"    1. Review the HTML report in a browser")
    print(f"    2. A/B test headlines and CTAs")
    print(f"    3. Adapt visual assets to match the tone")
    print(f"    4. Use the CSV export for ad platform import")

if __name__ == "__main__":
    main()