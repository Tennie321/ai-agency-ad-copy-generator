# AI Agency Ad Copy & Creative Brief Generator

Generate platform-specific ad copy, headlines, CTAs, and creative briefs across 6 platforms and 15 industries — all from your terminal, zero dependencies.

## Features

- **6 Platforms**: Google Ads, Meta/Facebook, LinkedIn, Twitter/X, TikTok, Email Marketing
- **15 Industries**: SaaS, E-commerce, Healthcare, Finance, Real Estate, Education, Legal, Construction, Hospitality, Professional Services, Nonprofit, Manufacturing, Technology, Agency, Franchise
- **Platform-Aware**: Respects per-platform character limits, format options, and best practices
- **Creative Briefs**: Generate complete campaign briefs with objectives, messaging, tone, and metrics
- **Multiple Formats**: HTML (styled report), Markdown, CSV (ad platform import ready)
- **Zero Dependencies**: Pure Python — works with any Python 3.8+

## Quick Start

```bash
# Generate sample ad copy (SaaS × Google Ads)
python ai_agency_ad_copy_generator.py --sample

# Interactive mode
python ai_agency_ad_copy_generator.py

# Batch: generate 5 Google Ads variants for SaaS
python ai_agency_ad_copy_generator.py --batch --industry saas --platform google --count 5

# Generate with creative brief
python ai_agency_ad_copy_generator.py --industry ecommerce --platform meta --brief

# List available industries and platforms
python ai_agency_ad_copy_generator.py --list
```

## Output

- HTML: Styled, shareable report with ad cards and creative brief
- Markdown: Clean text format for editing
- CSV: Import-ready for ad platform uploads

## Pricing

| Tier | Price | Includes |
|------|-------|----------|
| Standalone | $14 | Full CLI tool, lifetime updates |
| Bundle | $37 | This tool + AI Revenue Toolkit (50+ tools) |
| Agency | $97 | Commercial license, multi-client use, white-label |

## Requirements

- Python 3.8+
- No external dependencies

## License

Personal/Commercial use. Agency tier required for multi-client deployment.