#!/usr/bin/env python3
"""
Interactive UK Property Maintenance Email Parser
Accepts email text input and returns structured JSON tickets.
"""

import sys
import json
from maintenance_parser import MaintenanceParser


def print_banner():
    """Print welcome banner."""
    print("=" * 70)
    print("UK PROPERTY MAINTENANCE EMAIL PARSER")
    print("=" * 70)
    print()


def print_help():
    """Print usage instructions."""
    print("Usage:")
    print("  1. Paste or type email text")
    print("  2. Press Enter, then type 'END' on a new line and press Enter")
    print("  3. Get structured JSON output")
    print()
    print("Type 'quit' or 'exit' to quit")
    print("Type 'help' for this message")
    print()


def get_multiline_input():
    """Get multiline email text from user."""
    print("Paste email text (type 'END' on new line when done):")
    print("-" * 70)

    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
        except EOFError:
            break

    return '\n'.join(lines)


def display_result(ticket):
    """Display parsed ticket in a readable format."""
    print()
    print("=" * 70)
    print("PARSED TICKET")
    print("=" * 70)

    # Display key fields
    print(f"\n📋 Ticket ID: {ticket['Ticket_ID']}")
    print(f"📅 Date: {ticket['Received_Date']}")
    print(f"🏢 Property: {ticket['Property_Name'] or '(not specified)'}")
    print(f"📍 Address: {ticket['Address'] or '(not specified)'}")
    print(f"🚪 Unit: {ticket['Unit'] or '(not specified)'}")
    print(f"👤 Tenant: {ticket['Tenant_Name'] or '(not specified)'}")
    print(f"🔧 Issue Type: {ticket['Issue_Type'] or '(not specified)'}")
    print(f"⚠️  Urgency: {ticket['Urgency']}")

    # Display risk flags if any
    if ticket.get('Risk_Flags'):
        print(f"🚨 Risk Flags: {', '.join(ticket['Risk_Flags'])}")

    print(f"\n📝 Description:")
    print(f"   {ticket['Description']}")

    print("\n" + "=" * 70)
    print("FULL JSON OUTPUT")
    print("=" * 70)
    print(json.dumps(ticket, indent=2))
    print()


def interactive_mode():
    """Run interactive email parsing mode."""
    parser = MaintenanceParser()
    ticket_counter = 1

    print_banner()
    print_help()

    while True:
        print()
        command = input("Ready for email input (or 'help'/'quit'): ").strip().lower()

        if command in ['quit', 'exit', 'q']:
            print("\nGoodbye!")
            break

        if command == 'help':
            print()
            print_help()
            continue

        # Get email text
        email_text = get_multiline_input()

        if not email_text.strip():
            print("\n⚠️  No email text provided. Try again.")
            continue

        # Parse email
        try:
            ticket_id = f"MNT-{ticket_counter:04d}"
            ticket = parser.parse_email(email_text, ticket_id)

            # Display result
            display_result(ticket)

            ticket_counter += 1

            # Ask if user wants to save
            save = input("\nSave to file? (y/n): ").strip().lower()
            if save == 'y':
                filename = f"ticket_{ticket_id}.json"
                with open(filename, 'w') as f:
                    json.dump(ticket, f, indent=2)
                print(f"✓ Saved to {filename}")

        except Exception as e:
            print(f"\n❌ Error parsing email: {e}")
            import traceback
            traceback.print_exc()


def main():
    """Main entry point."""
    # Check if input is piped
    if not sys.stdin.isatty():
        # Pipe mode: read from stdin
        email_text = sys.stdin.read()
        parser = MaintenanceParser()
        ticket = parser.parse_email(email_text, "MNT-0001")
        print(json.dumps(ticket, indent=2))
    else:
        # Interactive mode
        interactive_mode()


if __name__ == "__main__":
    main()
