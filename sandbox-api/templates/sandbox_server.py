"""
Sandbox Internal Server - Runs inside each Docker container
Provides landing page, resource manifest, code execution, and shell access
"""
import http.server
import socketserver
import json
import subprocess
import os
import sys
import time
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get('SANDBOX_PORT', 8080))
API_KEY = os.environ.get('SANDBOX_API_KEY', '')
SANDBOX_ID = os.environ.get('SANDBOX_ID', 'unknown')
SANDBOX_TYPE = os.environ.get('SANDBOX_TYPE', 'default')

# Template-specific configurations
TEMPLATE_INFO = {
    "banking": {
        "name": "Banking Sandbox",
        "description": "Financial services development environment with transaction analysis, risk scoring, and compliance tools.",
        "datasets": [
            {"name": "transactions.csv", "path": "/data/banking/transactions.csv", "rows": 10000, "description": "Synthetic transaction records with amounts, merchants, timestamps"},
            {"name": "accounts.json", "path": "/data/banking/accounts.json", "records": 500, "description": "Customer account profiles with KYC status"},
            {"name": "fraud_alerts.json", "path": "/data/banking/fraud_alerts.json", "records": 150, "description": "Historical fraud detection alerts"},
        ],
        "tools": ["transaction-analyzer", "risk-scorer", "compliance-checker", "alert-system"],
        "helpers": ["run_aml_check", "calculate_risk_score", "generate_sar_report", "validate_kyc"],
        "packages": ["pandas", "numpy", "scikit-learn", "requests"],
    },
    "healthcare": {
        "name": "Healthcare Sandbox",
        "description": "HIPAA-compliant development environment with patient data, clinical workflows, and medical terminology.",
        "datasets": [
            {"name": "patients.json", "path": "/data/healthcare/patients.json", "records": 1000, "description": "Synthetic FHIR patient records"},
            {"name": "lab_results.csv", "path": "/data/healthcare/lab_results.csv", "rows": 5000, "description": "Laboratory test results"},
            {"name": "appointments.json", "path": "/data/healthcare/appointments.json", "records": 2000, "description": "Appointment scheduling data"},
        ],
        "tools": ["medical-db", "symptom-matcher", "treatment-planner", "hipaa-logger"],
        "helpers": ["triage_patient", "lookup_icd10", "check_drug_interactions", "generate_care_plan"],
        "packages": ["pandas", "numpy", "fhir.resources", "requests"],
    },
    "legal": {
        "name": "Legal Sandbox",
        "description": "Legal document processing environment with contract analysis, citation search, and compliance checking.",
        "datasets": [
            {"name": "contracts.json", "path": "/data/legal/contracts.json", "records": 200, "description": "Sample contract documents with clauses"},
            {"name": "case_summaries.json", "path": "/data/legal/case_summaries.json", "records": 500, "description": "Legal case summaries and precedents"},
            {"name": "statutes.json", "path": "/data/legal/statutes.json", "records": 1000, "description": "Statutory references and regulations"},
        ],
        "tools": ["contract-parser", "risk-detector", "compliance-checker", "citation-search"],
        "helpers": ["summarize_contract", "extract_clauses", "find_precedents", "check_compliance"],
        "packages": ["pandas", "spacy", "requests", "python-docx"],
    },
    "ecommerce": {
        "name": "E-commerce Sandbox",
        "description": "Retail and commerce development environment with product catalogs, order processing, and customer analytics.",
        "datasets": [
            {"name": "products.json", "path": "/data/ecommerce/products.json", "records": 5000, "description": "Product catalog with SKUs, prices, inventory"},
            {"name": "orders.csv", "path": "/data/ecommerce/orders.csv", "rows": 10000, "description": "Historical order records"},
            {"name": "customers.json", "path": "/data/ecommerce/customers.json", "records": 2000, "description": "Customer profiles and preferences"},
        ],
        "tools": ["knowledge-base", "ticket-creator", "email-sender", "recommendation-engine"],
        "helpers": ["optimize_cart", "calculate_shipping", "personalize_recommendations", "forecast_demand"],
        "packages": ["pandas", "numpy", "requests", "stripe"],
    },
    "default": {
        "name": "General Sandbox",
        "description": "General-purpose Python development environment.",
        "datasets": [],
        "tools": [],
        "helpers": [],
        "packages": ["requests", "pandas"],
    }
}

def get_template_info():
    return TEMPLATE_INFO.get(SANDBOX_TYPE, TEMPLATE_INFO["default"])

def get_installed_packages():
    """Get list of installed Python packages"""
    try:
        result = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=json'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            return json.loads(result.stdout)
    except:
        pass
    return []

def generate_landing_html():
    """Generate the sandbox landing page HTML"""
    info = get_template_info()
    status_color = "#22c55e"  # green
    
    datasets_html = ""
    for ds in info.get("datasets", []):
        datasets_html += f'''
        <div class="item">
            <span class="label">{ds["name"]}</span>
            <span class="value">{ds.get("rows", ds.get("records", "N/A"))} records</span>
        </div>'''
    
    tools_html = "".join([f'<span class="tag">{t}</span>' for t in info.get("tools", [])])
    helpers_html = "".join([f'<code>{h}()</code>' for h in info.get("helpers", [])])
    
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{info["name"]} - Active</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 2rem;
        }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        .header {{
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 2rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid #333;
        }}
        .status-dot {{
            width: 12px;
            height: 12px;
            background: {status_color};
            border-radius: 50%;
            animation: pulse 2s infinite;
        }}
        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.5; }}
        }}
        h1 {{ font-size: 1.5rem; font-weight: 600; }}
        .subtitle {{ color: #888; font-size: 0.875rem; margin-top: 0.25rem; }}
        .card {{
            background: rgba(255,255,255,0.03);
            border: 1px solid #333;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1rem;
        }}
        .card-title {{
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #888;
            margin-bottom: 1rem;
        }}
        .item {{
            display: flex;
            justify-content: space-between;
            padding: 0.5rem 0;
            border-bottom: 1px solid #222;
        }}
        .item:last-child {{ border-bottom: none; }}
        .label {{ color: #aaa; }}
        .value {{ color: #fff; font-weight: 500; }}
        .tag {{
            display: inline-block;
            background: #1e3a5f;
            color: #60a5fa;
            padding: 0.25rem 0.75rem;
            border-radius: 4px;
            font-size: 0.75rem;
            margin: 0.25rem;
        }}
        code {{
            display: inline-block;
            background: #1a1a1a;
            color: #22c55e;
            padding: 0.25rem 0.5rem;
            border-radius: 4px;
            font-size: 0.75rem;
            margin: 0.25rem;
        }}
        .endpoint {{
            background: #1a1a1a;
            padding: 1rem;
            border-radius: 4px;
            font-size: 0.875rem;
            overflow-x: auto;
        }}
        .endpoint span {{ color: #888; }}
        .docs-link {{
            color: #60a5fa;
            text-decoration: none;
            font-size: 0.875rem;
        }}
        .docs-link:hover {{ text-decoration: underline; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="status-dot"></div>
            <div>
                <h1>{info["name"]}</h1>
                <div class="subtitle">{info["description"]}</div>
            </div>
        </div>
        
        <div class="grid">
            <div class="card">
                <div class="card-title">Sandbox Info</div>
                <div class="item">
                    <span class="label">ID</span>
                    <span class="value">{SANDBOX_ID[:8]}...</span>
                </div>
                <div class="item">
                    <span class="label">Template</span>
                    <span class="value">{SANDBOX_TYPE}</span>
                </div>
                <div class="item">
                    <span class="label">Status</span>
                    <span class="value" style="color: {status_color}">● Running</span>
                </div>
                <div class="item">
                    <span class="label">Python</span>
                    <span class="value">{sys.version.split()[0]}</span>
                </div>
            </div>
            
            <div class="card">
                <div class="card-title">API Endpoints</div>
                <div class="endpoint">
                    <div><span>GET</span>  /health</div>
                    <div><span>GET</span>  /resources.json</div>
                    <div><span>POST</span> /execute</div>
                    <div><span>POST</span> /shell</div>
                    <div><span>POST</span> /upload</div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <div class="card-title">Available Datasets</div>
            {datasets_html if datasets_html else '<div class="item"><span class="label">No datasets configured</span></div>'}
        </div>
        
        <div class="card">
            <div class="card-title">Tools</div>
            <div>{tools_html if tools_html else '<span class="label">No tools configured</span>'}</div>
        </div>
        
        <div class="card">
            <div class="card-title">Helper Functions</div>
            <div>{helpers_html if helpers_html else '<span class="label">No helpers configured</span>'}</div>
        </div>
        
        <div class="card">
            <div class="card-title">Quick Start</div>
            <div class="endpoint">
curl -X POST http://localhost:{PORT}/execute \\<br>
&nbsp;&nbsp;-H "Content-Type: application/json" \\<br>
&nbsp;&nbsp;-H "X-API-Key: YOUR_API_KEY" \\<br>
&nbsp;&nbsp;-d '{{"code": "print(\\"Hello from {SANDBOX_TYPE} sandbox!\\")"}}' 
            </div>
        </div>
        
        <p style="margin-top: 2rem; text-align: center;">
            <a href="/resources.json" class="docs-link">View Full Resource Manifest →</a>
        </p>
    </div>
</body>
</html>'''

def generate_resources_manifest():
    """Generate the resources.json manifest"""
    info = get_template_info()
    packages = get_installed_packages()
    
    return {
        "sandbox": {
            "id": SANDBOX_ID,
            "type": SANDBOX_TYPE,
            "name": info["name"],
            "description": info["description"],
            "status": "running",
            "python_version": sys.version,
        },
        "datasets": info.get("datasets", []),
        "tools": info.get("tools", []),
        "helpers": info.get("helpers", []),
        "packages": packages,
        "environment": {
            "SANDBOX_ID": SANDBOX_ID,
            "SANDBOX_TYPE": SANDBOX_TYPE,
            "SANDBOX_PORT": str(PORT),
        },
        "endpoints": {
            "health": "/health",
            "resources": "/resources.json",
            "execute": "/execute",
            "shell": "/shell",
            "upload": "/upload",
        },
        "limits": {
            "execution_timeout_seconds": 30,
            "max_output_bytes": 1048576,
        }
    }


class SandboxHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        """Log requests with timestamp"""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {args[0]}")
    
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def send_html(self, html, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def check_auth(self):
        """Verify API key for protected endpoints"""
        auth = self.headers.get('X-API-Key', '')
        if auth != API_KEY:
            self.send_json({"error": "Unauthorized", "message": "Invalid or missing API key"}, 401)
            return False
        return True
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-API-Key')
        self.end_headers()
    
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path == '/' or path == '':
            self.send_html(generate_landing_html())
        
        elif path == '/health':
            self.send_json({
                "status": "running",
                "sandbox_id": SANDBOX_ID,
                "sandbox_type": SANDBOX_TYPE,
                "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ')
            })
        
        elif path == '/resources.json' or path == '/resources':
            self.send_json(generate_resources_manifest())
        
        else:
            self.send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        path = urlparse(self.path).path
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else b'{}'
        
        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self.send_json({"error": "Invalid JSON"}, 400)
            return
        
        if path == '/execute':
            if not self.check_auth():
                return
            
            code = data.get('code', '')
            timeout = min(data.get('timeout', 30), 60)  # Max 60 seconds
            
            start_time = time.time()
            try:
                result = subprocess.run(
                    [sys.executable, '-c', code],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd='/workspace'
                )
                execution_time = int((time.time() - start_time) * 1000)
                self.send_json({
                    "success": result.returncode == 0,
                    "output": result.stdout,
                    "error": result.stderr if result.returncode != 0 else None,
                    "execution_time_ms": execution_time
                })
            except subprocess.TimeoutExpired:
                self.send_json({
                    "success": False,
                    "output": None,
                    "error": f"Execution timeout ({timeout}s)",
                    "execution_time_ms": timeout * 1000
                })
            except Exception as e:
                self.send_json({
                    "success": False,
                    "output": None,
                    "error": str(e),
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                })
        
        elif path == '/shell':
            if not self.check_auth():
                return
            
            command = data.get('command', '')
            timeout = min(data.get('timeout', 30), 60)
            
            start_time = time.time()
            try:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd='/workspace'
                )
                execution_time = int((time.time() - start_time) * 1000)
                self.send_json({
                    "success": result.returncode == 0,
                    "output": result.stdout,
                    "error": result.stderr if result.returncode != 0 else None,
                    "exit_code": result.returncode,
                    "execution_time_ms": execution_time
                })
            except subprocess.TimeoutExpired:
                self.send_json({
                    "success": False,
                    "output": None,
                    "error": f"Command timeout ({timeout}s)",
                    "exit_code": -1,
                    "execution_time_ms": timeout * 1000
                })
            except Exception as e:
                self.send_json({
                    "success": False,
                    "output": None,
                    "error": str(e),
                    "exit_code": -1,
                    "execution_time_ms": int((time.time() - start_time) * 1000)
                })
        
        elif path == '/upload':
            if not self.check_auth():
                return
            
            filename = data.get('filename', 'uploaded_file')
            content = data.get('content', '')
            encoding = data.get('encoding', 'utf-8')
            
            try:
                upload_dir = '/workspace/uploads'
                os.makedirs(upload_dir, exist_ok=True)
                filepath = os.path.join(upload_dir, filename)
                
                if encoding == 'base64':
                    import base64
                    file_content = base64.b64decode(content)
                    with open(filepath, 'wb') as f:
                        f.write(file_content)
                else:
                    with open(filepath, 'w', encoding=encoding) as f:
                        f.write(content)
                
                self.send_json({
                    "success": True,
                    "path": filepath,
                    "size": os.path.getsize(filepath)
                })
            except Exception as e:
                self.send_json({
                    "success": False,
                    "error": str(e)
                }, 500)
        
        else:
            self.send_json({"error": "Not found"}, 404)


def main():
    # Create workspace directory
    os.makedirs('/workspace', exist_ok=True)
    os.makedirs('/workspace/uploads', exist_ok=True)
    
    with socketserver.TCPServer(('', PORT), SandboxHandler) as httpd:
        print(f"╔══════════════════════════════════════════════════════════╗")
        print(f"║  Sandbox Server Running                                  ║")
        print(f"╠══════════════════════════════════════════════════════════╣")
        print(f"║  ID:       {SANDBOX_ID[:40]:<40}  ║")
        print(f"║  Type:     {SANDBOX_TYPE:<40}  ║")
        print(f"║  Port:     {PORT:<40}  ║")
        print(f"╚══════════════════════════════════════════════════════════╝")
        httpd.serve_forever()


if __name__ == '__main__':
    main()
