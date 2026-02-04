# UK Property Email Parser

Automatically parse maintenance and property management emails into structured JSON tickets.

## 🚀 Quick Start - Run Web Interface

```bash
cd ~/claude_property_mvp
streamlit run web_app.py
```

The app will open in your browser at `http://localhost:8501`

## 📤 Ways to Share with Others

### Option 1: Share Locally (Same Network) ⭐ **EASIEST**

Run the app and share your local IP:

```bash
streamlit run web_app.py --server.address 0.0.0.0
```

Then share this URL with people on your network:
- Find your IP: Run `ifconfig | grep "inet "` (look for 192.168.x.x)
- Share: `http://YOUR_IP:8501`
- Example: `http://192.168.1.100:8501`

**Perfect for demos at office or meetings!**

### Option 2: Deploy to Streamlit Cloud (Free) ⭐ **BEST FOR PUBLIC**

1. Push code to GitHub (create repo)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Deploy! Get a public URL like: `yourapp.streamlit.app`

**Free, permanent link, no server needed!**

### Option 3: Share Python Scripts (For Developers)

Share the folder with others who have Python:

```bash
# They run:
cd claude_property_mvp
pip install -r requirements.txt
python3 agent.py  # Interactive CLI
```

### Option 4: Create API Endpoint

For integration with other systems:

```bash
# Run Flask API (coming soon)
python3 api.py
```

### Option 5: Package as Executable (No Python Required)

```bash
# Create standalone .app or .exe (coming soon)
pyinstaller --onefile web_app.py
```

## 📋 Features

- ✅ Maintenance emails (boiler, leaks, repairs)
- ✅ Property management (contracts, deposits, rent)
- ✅ Urgency classification (Emergency/High/Normal)
- ✅ Risk flag detection (5 categories)
- ✅ UK property standards compliant
- ✅ No hallucination - deterministic extraction

## 🔧 Usage

### Web Interface
```bash
streamlit run web_app.py
```

### Command Line
```bash
python3 agent.py  # Interactive mode
cat email.txt | python3 agent.py  # Pipe mode
```

### Python Import
```python
from maintenance_parser import MaintenanceParser

parser = MaintenanceParser()
ticket = parser.parse_email(email_text)
print(ticket)
```

## 📊 Issue Types

**Maintenance:** Heating, Plumbing, Electrical, Security, Structural, Appliance

**Property Management:** Contract, Deposit, Rent, Tenancy, Admin

## 🚨 Risk Flags

1. **SAFETY CRITICAL** - Gas leaks, fire, flooding
2. **LEGAL / REGULATOR** - Environmental Health, solicitors, legal action
3. **H&S / VULNERABILITY** - Health hazards + vulnerable occupants
4. **REPUTATION RISK** - MP complaints, press, social media
5. **TENANCY DISPUTE** - Contract refusals, evictions, arrears

## 📦 Requirements

```bash
pip install anthropic python-dotenv streamlit
```

## 🔐 Security

- `.env` file for API keys (if using Claude API)
- Added to `.gitignore` automatically
- No data stored or transmitted

## 📝 License

Built for UK property operations.
