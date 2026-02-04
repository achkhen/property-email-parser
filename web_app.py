#!/usr/bin/env python3
"""
UK Property Maintenance Email Parser - Web Interface
Simple Streamlit app for parsing property emails
"""

import streamlit as st
import json
from maintenance_parser import MaintenanceParser

# Page configuration
st.set_page_config(
    page_title="UK Property Email Parser",
    page_icon="🏢",
    layout="wide"
)

# Initialize parser
@st.cache_resource
def get_parser():
    return MaintenanceParser()

parser = get_parser()

# Header
st.title("🏢 UK Property Email Parser")
st.markdown("Parse maintenance and property management emails into structured tickets")

# Sidebar
with st.sidebar:
    st.header("About")
    st.markdown("""
    This tool automatically extracts:
    - Property details
    - Tenant information
    - Issue classification
    - Urgency assessment
    - Risk flags

    **Supports:**
    - Maintenance issues (boiler, leaks, repairs)
    - Property management (contracts, deposits, rent)
    """)

    st.header("Example Email")
    if st.button("Load Example"):
        st.session_state['email_text'] = """From: tenant@email.com
Date: 20/01/2026

There is a gas leak in Flat 3, 10 King Street, London.
Can smell gas throughout the flat. Please send someone immediately.

Thanks,
Sarah"""

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📧 Email Input")

    email_text = st.text_area(
        "Paste email text here:",
        height=400,
        value=st.session_state.get('email_text', ''),
        placeholder="Paste property email here..."
    )

    parse_button = st.button("🔍 Parse Email", type="primary", use_container_width=True)

with col2:
    st.subheader("📋 Parsed Ticket")

    if parse_button and email_text.strip():
        try:
            # Parse email
            ticket = parser.parse_email(email_text)

            # Display key fields with colored boxes
            urgency_color = {
                "Emergency": "🔴",
                "High": "🟠",
                "Normal": "🟢"
            }

            st.markdown(f"### {urgency_color.get(ticket['Urgency'], '⚪')} {ticket['Urgency']} Priority")

            # Risk flags
            if ticket.get('Risk_Flags'):
                st.error("🚨 **Risk Flags:** " + ", ".join(ticket['Risk_Flags']))

            # Key details in columns
            detail_col1, detail_col2 = st.columns(2)

            with detail_col1:
                st.metric("Issue Type", ticket['Issue_Type'] or "Not specified")
                st.metric("Property", ticket['Property_Name'] or "Not specified")
                st.metric("Unit", ticket['Unit'] or "Not specified")

            with detail_col2:
                st.metric("Date", ticket['Received_Date'])
                st.metric("Tenant", ticket['Tenant_Name'] or "Not specified")
                st.metric("Address", ticket['Address'] or "Not specified")

            # Description
            st.markdown("**Description:**")
            st.info(ticket['Description'])

            # Full JSON (expandable)
            with st.expander("📄 View Full JSON"):
                st.json(ticket)

            # Download button
            json_str = json.dumps(ticket, indent=2)
            st.download_button(
                label="💾 Download JSON",
                data=json_str,
                file_name=f"{ticket['Ticket_ID']}.json",
                mime="application/json"
            )

        except Exception as e:
            st.error(f"❌ Error parsing email: {str(e)}")
            st.exception(e)

    elif parse_button:
        st.warning("⚠️ Please paste an email first")
    else:
        st.info("👆 Paste an email and click 'Parse Email' to see results")

# Footer
st.markdown("---")
st.markdown("Built with UK property standards • Handles maintenance & admin emails")
