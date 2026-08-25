# rothx-labs

Practice labs for common web vulnerability classes. Each lab is a deliberately vulnerable Flask application with a Dockerfile.

## Labs

| Lab | Vulnerability | Difficulty | Port |
|-----|--------------|------------|------|
| `idor-lab` | Broken Session Ownership (IDOR) | Intermediate | 5000 |
| `ssrf-lab` | Incomplete IP Blocklist (SSRF) | Advanced | 5001 |
| `csrf-jsonp-lab` | Localhost API Credential Theft (CSRF/JSONP) | Intermediate | 5002 |

## Quick Start

```bash
# Clone
git clone https://github.com/roxThr/rothx-labs.git
cd rothx-labs

# Run any lab with Docker
cd idor-lab
docker build -t idor-lab .
docker run -p 5000:5000 idor-lab

# Or run directly with Python
pip install flask requests
python app.py
```

## Lab Details

### IDOR Lab (port 5000)
A Selenium-style session hub API that authenticates users but never validates session ownership. Two accounts: `alice:password1` and `bob:password2`. Try accessing Alice's session as Bob.

### SSRF Lab (port 5001)
A file upload API that blocks `127.0.0.1` but forgets about hostnames, RFC 1918 ranges, and link-local addresses. Use error differentials and timing to map the internal network and extract credentials from a fake metadata service.

### CSRF/JSONP Lab (port 5002)
A desktop helper binary's localhost API returns executable JavaScript with user credentials. Three defense layers (CORS, Referer check, Origin validation) each have a bypass. Build an exploit page that exfiltrates everything.

## Full Writeups

Each lab maps to a real finding. Read the writeups at [rothx.github.io/rothx](https://roxthr.github.io/rothx/).
