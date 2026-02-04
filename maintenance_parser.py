#!/usr/bin/env python3
"""
UK Property Maintenance Email Parser
Extracts structured maintenance ticket data from plain text emails
for mixed residential & commercial portfolios.

REGEX PATTERN RULE:
- Any pattern meant to match "same line" must NEVER allow \n
- Use [ \t] (spaces/tabs) instead of \s (which includes newlines)
- Anchor to line starts (^) when possible for deterministic matching
- Only use \s when intentionally matching across lines (e.g., sign-off patterns)
"""

import json
import re
from datetime import datetime
from typing import Dict, Optional


class MaintenanceParser:
    """Parser for UK property maintenance emails."""

    # UK property emergency indicators
    EMERGENCY_KEYWORDS = [
        'no heating', 'no hot water', 'gas leak', 'water leak', 'flood',
        'electrical hazard', 'fire', 'structural damage', 'break-in',
        'broken lock', 'security breach', 'burst pipe', 'no electricity',
        'carbon monoxide', 'unsafe', 'dangerous', 'emergency', 'mould'
    ]

    # High urgency indicators
    HIGH_URGENCY_KEYWORDS = [
        # Maintenance urgency
        'urgent', 'asap', 'priority', 'boiler fault', 'heating issue',
        'water damage', 'leak', 'blocked drain', 'broken window',
        'door won\'t lock', 'no access', 'pest infestation',
        # Admin/contract urgency
        'refuses', 'refusing', 'will not sign', 'won\'t sign', 'dispute',
        'deadline', 'expire', 'expiring', 'overdue', 'arrears'
    ]

    # Issue type categories (UK property terminology)
    ISSUE_TYPES = {
        # Maintenance issues
        'heating': ['heating', 'boiler', 'radiator', 'central heating', 'thermostat'],
        'plumbing': ['leak', 'pipe', 'tap', 'toilet', 'sink', 'drain', 'water', 'cistern'],
        'electrical': ['electric', 'power', 'light', 'socket', 'fuse', 'trip switch'],
        'security': ['lock', 'door', 'window', 'break-in', 'security', 'alarm'],
        'structural': ['crack', 'ceiling', 'wall', 'roof', 'damp', 'mould'],
        'appliance': ['cooker', 'oven', 'washing machine', 'fridge', 'freezer'],
        'general': ['repair', 'maintenance', 'damage'],
        # Property management issues
        'contract': ['contract', 'tenancy agreement', 'lease', 'assured shorthold', 'ast', 'renewal'],
        'deposit': ['deposit', 'tenancy deposit', 'deposit protection', 'tds', 'dps', 'mydeposits'],
        'rent': ['rent', 'rental payment', 'arrears', 'rent increase', 'rent review', 'payment'],
        'tenancy': ['tenant', 'tenancy', 'move in', 'move out', 'inventory', 'check-in', 'check-out', 'viewing'],
        'admin': ['document', 'paperwork', 'signature', 'sign', 'confirm', 'agreement', 'reference']
    }

    def __init__(self):
        """Initialize the parser."""
        pass

    def classify_urgency(self, text: str) -> str:
        """
        Classify urgency based on UK property standards.

        Emergency: Danger to health/safety, security issues, no heating in winter,
                   major water ingress, total loss of essential services
        High: Urgent repairs affecting habitability but not immediate danger
        Normal: Routine maintenance and non-urgent repairs
        """
        text_lower = text.lower()

        # Check for emergency indicators
        if any(keyword in text_lower for keyword in self.EMERGENCY_KEYWORDS):
            return "Emergency"

        # Check for high urgency indicators
        if any(keyword in text_lower for keyword in self.HIGH_URGENCY_KEYWORDS):
            return "High"

        return "Normal"

    def extract_issue_type(self, text: str) -> str:
        """Extract issue type from text using UK property terminology."""
        text_lower = text.lower()

        # Check admin/property management issues FIRST (higher priority)
        admin_types = ['contract', 'deposit', 'rent', 'tenancy', 'admin']
        for issue_type in admin_types:
            if issue_type in self.ISSUE_TYPES:
                keywords = self.ISSUE_TYPES[issue_type]
                if any(keyword in text_lower for keyword in keywords):
                    return issue_type.capitalize()

        # Then check maintenance issues
        maintenance_types = ['heating', 'plumbing', 'electrical', 'security', 'structural', 'appliance', 'general']
        for issue_type in maintenance_types:
            if issue_type in self.ISSUE_TYPES:
                keywords = self.ISSUE_TYPES[issue_type]
                if any(keyword in text_lower for keyword in keywords):
                    return issue_type.capitalize()

        return ""

    def classify_risk_flags(self, email_text: str) -> list[str]:
        """
        Identify risk flags that require escalation beyond standard urgency.

        Returns list of risk categories:
        - SAFETY CRITICAL: Immediate danger (gas, fire, electrical, flooding)
        - LEGAL / REGULATOR: Legal threats or regulatory involvement
        - H&S / VULNERABILITY: Health hazard + vulnerable occupants
        - REPUTATION RISK: Complaints escalated to MP, press, CEO, etc.
        - TENANCY DISPUTE: Contract refusals, deposit disputes, payment issues
        """
        t = email_text.lower()

        def has_any(phrases):
            return any(p in t for p in phrases)

        flags = []

        legal = [
            "environmental health", "council", "solicitor", "lawyer",
            "legal action", "ombudsman", "improvement notice", "housing act", "hhsrs"
        ]
        hs = [
            "child", "children", "baby", "pregnant", "asthma", "respiratory",
            "health hazard", "mould", "mold", "damp"
        ]
        safety = [
            "gas leak", "carbon monoxide", "co alarm", "sparks", "burning smell",
            "exposed wire", "fire", "flooding", "burst pipe"
        ]
        reput = [
            "formal complaint", "complaint", "mp", "press", "social media", "ceo", "unacceptable"
        ]
        tenancy_dispute = [
            "refuses to sign", "will not sign", "won't sign", "refuse to pay",
            "will not until", "refuses until", "refusing to sign",
            "withholding rent", "deposit dispute", "breach of contract", "eviction",
            "notice to quit", "section 21", "section 8", "not signed the contract"
        ]

        if has_any(safety):
            flags.append("SAFETY CRITICAL")
        if has_any(legal):
            flags.append("LEGAL / REGULATOR")
        # H&S: mould/damp becomes higher-risk if combined with vulnerability cues
        if ("mould" in t or "mold" in t or "damp" in t) and (("child" in t) or ("bedroom" in t) or has_any(["asthma", "respiratory", "pregnant"])):
            flags.append("H&S / VULNERABILITY")
        elif has_any(hs) and has_any(["dangerous", "unsafe", "hazard"]):
            flags.append("H&S / VULNERABILITY")

        if has_any(reput):
            flags.append("REPUTATION RISK")

        if has_any(tenancy_dispute):
            flags.append("TENANCY DISPUTE")

        return flags

    def extract_date(self, text: str) -> str:
        """Extract date from email text."""
        # Look for common date patterns
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # DD/MM/YYYY or DD-MM-YYYY
            r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',     # YYYY-MM-DD
        ]

        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)

        # If no date found, return current date
        return datetime.now().strftime("%Y-%m-%d")

    def extract_field(self, text: str, field_patterns: list) -> str:
        """Extract a field using regex patterns."""
        for pattern in field_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
        return ""

    def parse_email(self, email_text: str, ticket_id: Optional[str] = None) -> Dict:
        """
        Parse a maintenance email and return structured JSON.

        Args:
            email_text: Raw email text
            ticket_id: Optional ticket ID (generated if not provided)

        Returns:
            Dictionary matching the maintenance ticket schema
        """
        if not ticket_id:
            # Generate ticket ID from timestamp
            ticket_id = f"MNT-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Extract fields using pattern matching
        property_name = self.extract_field(email_text, [
            r'property[:\t ]+([^\n]+)',
            r'building[:\t ]+([^\n]+)',
            r'estate[:\t ]+([^\n]+)',
            # Commercial property names
            r'([A-Z][a-z\s]+(?:Business Park|Business Centre|Trading Estate|Industrial Estate|Retail Park|Shopping Centre))'
        ])

        address = self.extract_field(email_text, [
            r'address[:\t ]+([^\n]+)',
            r'located at[:\t ]+([^\n]+)',
            # Residential street addresses
            r'(\d+\s+[A-Z][a-z]+\s+(?:Street|Road|Avenue|Lane|Close|Way|Drive)[^\n]*)',
            # Commercial property addresses (e.g., "Riverside Business Park, Manchester")
            r'([A-Z][a-z\s]+(?:Business Park|Business Centre|Trading Estate|Industrial Estate|Retail Park|Shopping Centre|Court|Plaza)[,\s]+[A-Z][a-z]+[^\n]*)'
        ])

        unit = self.extract_field(email_text, [
            r'unit[:\t ]+(?:flat|apartment|suite)?[ \t]*([A-Z0-9]+)',  # "Unit: Flat 8A" or "Unit: 8A"
            r'(?:flat|apartment|suite)[:\t #]*([A-Z0-9]+)',  # "Flat: 8A" or "Flat 8A"
            r'(?:shop|office)[:\t ]+([A-Z0-9]+)'  # "Office: 3A"
        ])

        # Rule 1: Extract Tenant_Name from sign-offs or From: field
        tenant_name = ""
        # Check for sign-off pattern (Thanks/Regards/etc. followed by name)
        signoff_match = re.search(
            r'(?:thanks|regards|kind regards|best regards|cheers),?\s*\n\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            email_text,
            re.IGNORECASE | re.MULTILINE
        )
        if signoff_match:
            tenant_name = signoff_match.group(1).strip()
        else:
            # Check for bare name at end of email (e.g., just "Sarah" on its own line)
            bare_name_match = re.search(
                r'\n\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*$',
                email_text,
                re.MULTILINE
            )
            if bare_name_match:
                potential_name = bare_name_match.group(1).strip()
                # Exclude common words that aren't names
                if potential_name.lower() not in ['regards', 'thanks', 'cheers', 'best', 'sincerely']:
                    tenant_name = potential_name

            # If still no match, check for From: field with person name (not generic like "Facilities Team")
            if not tenant_name:
                from_match = re.search(
                    r'from[:\t ]+([A-Z][a-z]+\s+[A-Z][a-z]+)',
                    email_text,
                    re.IGNORECASE
                )
                if from_match and not re.search(r'team|department|office|support', from_match.group(1), re.IGNORECASE):
                    tenant_name = from_match.group(1).strip()
                else:
                    # Fallback to explicit tenant field (only when followed by colon)
                    tenant_name = self.extract_field(email_text, [
                        r'tenant[:\t]+([A-Z][^\n,]{2,40})(?:,|\n|$)',  # "Tenant: John Smith"
                        r'tenant name[:\t ]+([^\n]+)',
                        r'name[:\t ]+([^\n]+)'
                    ])
                    # Only keep if it looks like a name (capitalized, reasonable length)
                    if tenant_name and (len(tenant_name) > 50 or not tenant_name[0].isupper()):
                        tenant_name = ""

        # Rule 2: Create clean 1-2 sentence Description summary
        # Extract key information: issue, location, urgency cue
        description = ""
        issue_text = ""

        # Try to find the main issue description
        issue_match = re.search(
            r'(?:issue|problem)[:\t ]+([^\n]+)',
            email_text,
            re.IGNORECASE
        )
        if issue_match:
            issue_text = issue_match.group(1).strip()
        else:
            # Look for sentences containing actual maintenance or admin issues
            # Priority: find sentences with issue keywords
            issue_keywords = [
                # Maintenance keywords
                'leak', 'damp', 'mould', 'broken', 'not working', 'no heating',
                'no hot water', 'no water', 'blocked', 'crack', 'damage',
                'fault', 'stopped working', 'won\'t', 'doesn\'t work',
                'coming through', 'dripping', 'flooding', 'boiler',
                # Admin/contract keywords
                'contract', 'deposit', 'rent', 'tenant has', 'tenant is',
                'not signed', 'will not sign', 'refuses', 'agreement',
                'unfortunately', 'advise', 'confirm', 'clause', 'payment'
            ]

            # Get all body lines (skip headers and greetings)
            body_lines = []
            for line in email_text.split('\n'):
                line_clean = line.strip()
                # Skip email headers, greetings, pleasantries, and common non-issue phrases
                skip_patterns = [
                    r'^(from|to|date|subject|cc|bcc|sent):',
                    r'^(good morning|good afternoon|hi|hello|dear)',
                    r'^(i hope you|hope you are|how are you)',
                    r'^(look forward|looking forward)',
                    r'^(kind regards|best regards|regards|thanks|thank you)[\s,]*$',
                    r'^(please let me know|please confirm)',
                    r'<[^>]+@[^>]+>',  # Email addresses in angle brackets
                ]

                should_skip = False
                for pattern in skip_patterns:
                    if re.match(pattern, line_clean, re.IGNORECASE):
                        should_skip = True
                        break

                if (line_clean and
                    not should_skip and
                    len(line_clean) > 10 and  # Require substantial content
                    not line_clean.lower().startswith('i\'ve already') and
                    not line_clean.lower().startswith('i\'ve emailed') and
                    not line_clean.lower().startswith('no one has')):
                    body_lines.append(line_clean)

            # Find first line containing an issue keyword
            issue_line = None
            for line in body_lines:
                line_lower = line.lower()
                if any(keyword in line_lower for keyword in issue_keywords):
                    issue_line = line
                    break

            if issue_line:
                issue_text = issue_line
            else:
                # Fallback: use first substantial body line
                issue_text = ' '.join(body_lines[:2]) if body_lines else ""

        # Build clean summary
        location_parts = []
        if unit:
            location_parts.append(f"Unit {unit}")
        if address:
            # Strip trailing punctuation from address for clean concatenation
            location_parts.append(address.rstrip('.,;'))

        location_str = " at " + ", ".join(location_parts) if location_parts else ""
        urgency_cue = f" Urgency: {self.classify_urgency(email_text)}."

        # Build description and clean up any double punctuation
        description = f"{issue_text.rstrip('.,;')}{location_str}.{urgency_cue}".strip()
        # Remove any double periods that may have been introduced
        description = re.sub(r'\.{2,}', '.', description)

        # Classify urgency and extract issue type
        urgency = self.classify_urgency(email_text)
        issue_type = self.extract_issue_type(email_text)

        # Extract date
        received_date = self.extract_date(email_text)

        # Rule 3: Property_Name fallback - use first part of address up to comma if missing
        if not property_name and address:
            comma_pos = address.find(',')
            if comma_pos > 0:
                property_name = address[:comma_pos].strip()

        # Rule 2b: Put full raw email text into Notes
        notes = email_text.strip()

        # Classify risk flags for escalation
        risk_flags = self.classify_risk_flags(email_text)

        # Build structured output
        ticket = {
            "Ticket_ID": ticket_id,
            "Received_Date": received_date,
            "Property_Name": property_name,
            "Address": address,
            "Unit": unit,
            "Tenant_Name": tenant_name,
            "Issue_Type": issue_type,
            "Description": description,
            "Urgency": urgency,
            "Status": "New",
            "Assigned_Contractor": "",
            "Last_Action": "",
            "Notes": notes,
            "Risk_Flags": risk_flags
        }

        return ticket

    def parse_to_json(self, email_text: str, ticket_id: Optional[str] = None) -> str:
        """Parse email and return formatted JSON string."""
        ticket = self.parse_email(email_text, ticket_id)
        return json.dumps(ticket, indent=2)


def main():
    """Example usage with test emails."""
    parser = MaintenanceParser()

    # Example 1: Emergency residential issue
    email1 = """
Date: 15/01/2026
From: Sarah Mitchell
Property: Riverside Court
Address: 45 Thames Road, London SW1 4BP
Unit: Flat 12B
Tenant: Sarah Mitchell

Issue: URGENT - No heating or hot water in flat. Boiler has completely broken down.
The temperature has dropped significantly and it's freezing. This happened yesterday
evening and we have two young children. Please send someone immediately.
"""

    # Example 2: Normal commercial maintenance
    email2 = """
Date: 14/01/2026
Property: Victoria Business Centre
Address: 89 High Street, Manchester M1 2JQ
Tenant Name: Tech Solutions Ltd
Unit: Office 3A

Description: The ceiling light in the reception area is flickering and one of the
fluorescent tubes needs replacing. Not urgent but would appreciate it being sorted
when convenient. Also noticed some minor damp patches on the wall near the window.
"""

    print("=" * 70)
    print("UK PROPERTY MAINTENANCE EMAIL PARSER")
    print("=" * 70)
    print()

    print("EXAMPLE 1: Emergency Residential Issue")
    print("-" * 70)
    print("Input Email:")
    print(email1)
    print("\nOutput JSON:")
    print(parser.parse_to_json(email1, "MNT-20260115-001"))
    print()

    print("=" * 70)
    print()
    print("EXAMPLE 2: Normal Commercial Maintenance")
    print("-" * 70)
    print("Input Email:")
    print(email2)
    print("\nOutput JSON:")
    print(parser.parse_to_json(email2, "MNT-20260114-002"))
    print()


if __name__ == "__main__":
    main()
