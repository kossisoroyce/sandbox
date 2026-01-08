"""
Sandbox API Service - Docker-based sandbox management for AI agents
"""
import os
import secrets
import hashlib
from typing import Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

# Import Docker client
try:
    import docker
    docker_client = docker.from_env()
    DOCKER_AVAILABLE = True
except Exception as e:
    print(f"Docker not available: {e}")
    docker_client = None
    DOCKER_AVAILABLE = False

# Supabase client
from supabase import create_client, Client

SUPABASE_URL = os.getenv("SUPABASE_URL", os.getenv("NEXT_PUBLIC_SUPABASE_URL"))
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY"))

supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY) if SUPABASE_URL and SUPABASE_SERVICE_KEY else None

app = FastAPI(
    title="Sandbox API",
    description="Docker-based sandbox management for AI agents",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Template configurations
SANDBOX_TEMPLATES = {
    "banking": {
        "image": "python:3.11-slim",
        "env": {"SANDBOX_TYPE": "banking"},
        "packages": ["pandas", "numpy", "requests"]
    },
    "healthcare": {
        "image": "python:3.11-slim",
        "env": {"SANDBOX_TYPE": "healthcare"},
        "packages": ["pandas", "numpy", "requests"]
    },
    "legal": {
        "image": "python:3.11-slim",
        "env": {"SANDBOX_TYPE": "legal"},
        "packages": ["pandas", "requests"]
    },
    "ecommerce": {
        "image": "python:3.11-slim",
        "env": {"SANDBOX_TYPE": "ecommerce"},
        "packages": ["pandas", "requests", "stripe"]
    },
    "default": {
        "image": "python:3.11-slim",
        "env": {"SANDBOX_TYPE": "default"},
        "packages": ["requests"]
    }
}

# Port allocation
BASE_PORT = 8500
allocated_ports = set()

# Enhanced sandbox server code with landing page, resources, shell, and upload endpoints
SANDBOX_SERVER_CODE = '''
import http.server
import socketserver
import json
import subprocess
import os
import sys
import time
import base64
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get('SANDBOX_PORT', 8080))
API_KEY = os.environ.get('SANDBOX_API_KEY', '')
SANDBOX_ID = os.environ.get('SANDBOX_ID', 'unknown')
SANDBOX_TYPE = os.environ.get('SANDBOX_TYPE', 'default')

TEMPLATE_INFO = {
    "banking": {
        "name": "Banking Sandbox",
        "description": "Financial services environment with transaction analysis, risk scoring, and compliance tools.",
        "datasets": ["transactions.csv", "accounts.json", "fraud_alerts.json"],
        "tools": ["transaction-analyzer", "risk-scorer", "compliance-checker", "alert-system"],
        "helpers": ["run_aml_check", "calculate_risk_score", "generate_sar_report", "validate_kyc"],
    },
    "healthcare": {
        "name": "Healthcare Sandbox", 
        "description": "HIPAA-compliant environment with patient data, clinical workflows, and medical tools.",
        "datasets": ["patients.json", "lab_results.csv", "appointments.json"],
        "tools": ["medical-db", "symptom-matcher", "treatment-planner", "hipaa-logger"],
        "helpers": ["triage_patient", "lookup_icd10", "check_drug_interactions", "generate_care_plan"],
    },
    "legal": {
        "name": "Legal Sandbox",
        "description": "Legal document processing with contract analysis, citation search, and compliance.",
        "datasets": ["contracts.json", "case_summaries.json", "statutes.json"],
        "tools": ["contract-parser", "risk-detector", "compliance-checker", "citation-search"],
        "helpers": ["summarize_contract", "extract_clauses", "find_precedents", "check_compliance"],
    },
    "ecommerce": {
        "name": "E-commerce Sandbox",
        "description": "Retail environment with product catalogs, order processing, and analytics.",
        "datasets": ["products.json", "orders.csv", "customers.json"],
        "tools": ["knowledge-base", "ticket-creator", "email-sender", "recommendation-engine"],
        "helpers": ["optimize_cart", "calculate_shipping", "personalize_recommendations", "forecast_demand"],
    },
    "default": {
        "name": "General Sandbox",
        "description": "General-purpose Python development environment.",
        "datasets": [], "tools": [], "helpers": [],
    }
}

def get_info():
    return TEMPLATE_INFO.get(SANDBOX_TYPE, TEMPLATE_INFO["default"])

def get_packages():
    try:
        result = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=json'], capture_output=True, text=True, timeout=10)
        return json.loads(result.stdout) if result.returncode == 0 else []
    except: return []

def landing_html():
    info = get_info()
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>{info["name"]}</title>
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:monospace;background:linear-gradient(135deg,#0a0a0a,#1a1a2e);color:#e0e0e0;min-height:100vh;padding:2rem}}
.container{{max-width:800px;margin:0 auto}}.header{{display:flex;align-items:center;gap:1rem;margin-bottom:2rem;padding-bottom:1rem;border-bottom:1px solid #333}}
.dot{{width:12px;height:12px;background:#22c55e;border-radius:50%;animation:pulse 2s infinite}}@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.5}}}}
h1{{font-size:1.5rem}}p{{color:#888;margin-top:.25rem}}.card{{background:rgba(255,255,255,.03);border:1px solid #333;border-radius:8px;padding:1.5rem;margin-bottom:1rem}}
.label{{color:#888;font-size:.75rem;text-transform:uppercase;letter-spacing:.1em;margin-bottom:.5rem}}.value{{color:#fff}}
.tag{{display:inline-block;background:#1e3a5f;color:#60a5fa;padding:.25rem .75rem;border-radius:4px;font-size:.75rem;margin:.25rem}}
code{{background:#1a1a1a;color:#22c55e;padding:.25rem .5rem;border-radius:4px;font-size:.75rem;margin:.25rem;display:inline-block}}
.endpoint{{background:#1a1a1a;padding:1rem;border-radius:4px;font-size:.875rem}}a{{color:#60a5fa}}</style></head>
<body><div class="container"><div class="header"><div class="dot"></div><div><h1>{info["name"]}</h1><p>{info["description"]}</p></div></div>
<div class="card"><div class="label">Sandbox Info</div><div>ID: <span class="value">{SANDBOX_ID[:12]}...</span></div>
<div>Type: <span class="value">{SANDBOX_TYPE}</span></div><div>Status: <span class="value" style="color:#22c55e">● Running</span></div>
<div>Python: <span class="value">{sys.version.split()[0]}</span></div></div>
<div class="card"><div class="label">API Endpoints</div><div class="endpoint">GET  /health<br>GET  /resources.json<br>POST /execute<br>POST /shell<br>POST /upload</div></div>
<div class="card"><div class="label">Datasets</div>{"".join(f'<code>{d}</code>' for d in info["datasets"]) or "<span style='color:#888'>None configured</span>"}</div>
<div class="card"><div class="label">Tools</div>{"".join(f'<span class="tag">{t}</span>' for t in info["tools"]) or "<span style='color:#888'>None configured</span>"}</div>
<div class="card"><div class="label">Helper Functions</div>{"".join(f'<code>{h}()</code>' for h in info["helpers"]) or "<span style='color:#888'>None configured</span>"}</div>
<p style="margin-top:2rem;text-align:center"><a href="/resources.json">View Full Resource Manifest →</a></p></div></body></html>"""

def resources_json():
    info = get_info()
    return {"sandbox": {"id": SANDBOX_ID, "type": SANDBOX_TYPE, "name": info["name"], "status": "running", "python": sys.version},
            "datasets": info["datasets"], "tools": info["tools"], "helpers": info["helpers"], "packages": get_packages(),
            "endpoints": {"health": "/health", "resources": "/resources.json", "execute": "/execute", "shell": "/shell", "upload": "/upload"}}

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, f, *a): print(f"[{time.strftime('%H:%M:%S')}] {a[0]}")
    def send_json(self, d, s=200):
        self.send_response(s); self.send_header('Content-Type','application/json'); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers()
        self.wfile.write(json.dumps(d).encode())
    def send_html(self, h):
        self.send_response(200); self.send_header('Content-Type','text/html'); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers()
        self.wfile.write(h.encode())
    def check_auth(self):
        if self.headers.get('X-API-Key','') != API_KEY:
            self.send_json({"error": "Unauthorized"}, 401); return False
        return True
    def do_OPTIONS(self):
        self.send_response(200); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type,X-API-Key'); self.end_headers()
    def do_GET(self):
        p = urlparse(self.path).path
        if p in ['/', '']: self.send_html(landing_html())
        elif p == '/health': self.send_json({"status": "running", "sandbox_id": SANDBOX_ID, "type": SANDBOX_TYPE})
        elif p in ['/resources.json', '/resources']: self.send_json(resources_json())
        else: self.send_json({"error": "Not found"}, 404)
    def do_POST(self):
        p = urlparse(self.path).path
        cl = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(cl) if cl > 0 else b'{}'
        try: data = json.loads(body)
        except: self.send_json({"error": "Invalid JSON"}, 400); return
        
        if p == '/execute':
            if not self.check_auth(): return
            code, timeout = data.get('code', ''), min(data.get('timeout', 30), 60)
            t0 = time.time()
            try:
                r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=timeout, cwd='/workspace')
                self.send_json({"success": r.returncode==0, "output": r.stdout, "error": r.stderr if r.returncode!=0 else None, "ms": int((time.time()-t0)*1000)})
            except subprocess.TimeoutExpired: self.send_json({"success": False, "output": None, "error": f"Timeout ({timeout}s)", "ms": timeout*1000})
            except Exception as e: self.send_json({"success": False, "output": None, "error": str(e), "ms": int((time.time()-t0)*1000)})
        elif p == '/shell':
            if not self.check_auth(): return
            cmd, timeout = data.get('command', ''), min(data.get('timeout', 30), 60)
            t0 = time.time()
            try:
                r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd='/workspace')
                self.send_json({"success": r.returncode==0, "output": r.stdout, "error": r.stderr if r.returncode!=0 else None, "exit_code": r.returncode, "ms": int((time.time()-t0)*1000)})
            except subprocess.TimeoutExpired: self.send_json({"success": False, "output": None, "error": f"Timeout ({timeout}s)", "exit_code": -1, "ms": timeout*1000})
            except Exception as e: self.send_json({"success": False, "output": None, "error": str(e), "exit_code": -1, "ms": int((time.time()-t0)*1000)})
        elif p == '/upload':
            if not self.check_auth(): return
            fn, content, enc = data.get('filename', 'file'), data.get('content', ''), data.get('encoding', 'utf-8')
            try:
                os.makedirs('/workspace/uploads', exist_ok=True)
                fp = f'/workspace/uploads/{fn}'
                if enc == 'base64':
                    with open(fp, 'wb') as f: f.write(base64.b64decode(content))
                else:
                    with open(fp, 'w') as f: f.write(content)
                self.send_json({"success": True, "path": fp, "size": os.path.getsize(fp)})
            except Exception as e: self.send_json({"success": False, "error": str(e)}, 500)
        else: self.send_json({"error": "Not found"}, 404)

os.makedirs('/workspace', exist_ok=True)
os.makedirs('/workspace/uploads', exist_ok=True)
print(f"Sandbox {SANDBOX_ID[:12]} ({SANDBOX_TYPE}) running on port {PORT}")
with socketserver.TCPServer(('', PORT), Handler) as httpd: httpd.serve_forever()
'''


class SandboxCreateRequest(BaseModel):
    sandbox_id: str
    name: str
    template: str = "default"
    cpu_limit: int = 1000  # millicores
    memory_limit: int = 512  # MB
    disk_limit: int = 10  # GB
    isolation_level: str = "L3"


class SandboxResponse(BaseModel):
    sandbox_id: str
    container_id: Optional[str]
    endpoint: str
    port: int
    api_key: str
    status: str


class ExecuteRequest(BaseModel):
    code: str
    timeout: int = 30


class ExecuteResponse(BaseModel):
    success: bool
    output: Optional[str]
    error: Optional[str]
    execution_time_ms: int


def generate_api_key() -> tuple[str, str]:
    """Generate API key and its hash"""
    key = f"sbx_{secrets.token_urlsafe(32)}"
    key_hash = hashlib.sha256(key.encode()).hexdigest()
    return key, key_hash


def allocate_port() -> int:
    """Allocate an available port for the sandbox"""
    port = BASE_PORT
    while port in allocated_ports:
        port += 1
    allocated_ports.add(port)
    return port


def release_port(port: int):
    """Release an allocated port"""
    allocated_ports.discard(port)


def get_container_name(sandbox_id: str) -> str:
    """Generate container name from sandbox ID"""
    return f"sandbox-{sandbox_id[:8]}"


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "docker_available": DOCKER_AVAILABLE,
        "supabase_connected": supabase is not None,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/sandboxes", response_model=SandboxResponse)
async def create_sandbox(request: SandboxCreateRequest):
    """Create a new Docker sandbox container"""
    
    template = SANDBOX_TEMPLATES.get(request.template, SANDBOX_TEMPLATES["default"])
    container_name = get_container_name(request.sandbox_id)
    port = allocate_port()
    api_key, api_key_hash = generate_api_key()
    
    container_id = None
    endpoint = f"http://localhost:{port}"
    
    if DOCKER_AVAILABLE and docker_client:
        try:
            # Calculate resource limits
            mem_limit = f"{request.memory_limit}m"
            cpu_quota = int(request.cpu_limit * 100)  # Docker uses 100000 = 1 CPU
            
            # Create the container
            container = docker_client.containers.run(
                image=template["image"],
                name=container_name,
                detach=True,
                remove=False,
                ports={"8080/tcp": port},
                environment={
                    **template["env"],
                    "SANDBOX_ID": request.sandbox_id,
                    "SANDBOX_API_KEY": api_key,
                    "SANDBOX_PORT": "8080",
                },
                mem_limit=mem_limit,
                cpu_quota=cpu_quota,
                network_mode="bridge",
                command=["python", "-c", SANDBOX_SERVER_CODE],
            )
            container_id = container.id[:12]
            
        except docker.errors.ImageNotFound:
            # Pull the image and retry
            docker_client.images.pull(template["image"])
            return await create_sandbox(request)
        except Exception as e:
            release_port(port)
            raise HTTPException(status_code=500, detail=f"Failed to create container: {str(e)}")
    
    # Update Supabase with container info
    if supabase:
        try:
            supabase.table("sandboxes").update({
                "container_id": container_id,
                "endpoint": endpoint,
                "port": port,
                "api_key": api_key[:12] + "...",  # Store preview only
                "api_key_hash": api_key_hash,
                "status": "running" if container_id else "creating"
            }).eq("id", request.sandbox_id).execute()
        except Exception as e:
            print(f"Failed to update Supabase: {e}")
    
    return SandboxResponse(
        sandbox_id=request.sandbox_id,
        container_id=container_id,
        endpoint=endpoint,
        port=port,
        api_key=api_key,
        status="running" if container_id else "pending"
    )


@app.get("/sandboxes/{sandbox_id}")
async def get_sandbox(sandbox_id: str):
    """Get sandbox status and info"""
    container_name = get_container_name(sandbox_id)
    
    if DOCKER_AVAILABLE and docker_client:
        try:
            container = docker_client.containers.get(container_name)
            return {
                "sandbox_id": sandbox_id,
                "container_id": container.id[:12],
                "status": container.status,
                "name": container.name
            }
        except docker.errors.NotFound:
            pass
    
    # Check Supabase
    if supabase:
        result = supabase.table("sandboxes").select("*").eq("id", sandbox_id).single().execute()
        if result.data:
            return {
                "sandbox_id": sandbox_id,
                "container_id": result.data.get("container_id"),
                "status": result.data.get("status"),
                "endpoint": result.data.get("endpoint"),
                "port": result.data.get("port")
            }
    
    raise HTTPException(status_code=404, detail="Sandbox not found")


@app.post("/sandboxes/{sandbox_id}/start")
async def start_sandbox(sandbox_id: str):
    """Start a stopped sandbox"""
    container_name = get_container_name(sandbox_id)
    
    if not DOCKER_AVAILABLE or not docker_client:
        raise HTTPException(status_code=503, detail="Docker not available")
    
    try:
        container = docker_client.containers.get(container_name)
        container.start()
        
        if supabase:
            supabase.table("sandboxes").update({"status": "running"}).eq("id", sandbox_id).execute()
        
        return {"status": "started", "sandbox_id": sandbox_id}
    except docker.errors.NotFound:
        raise HTTPException(status_code=404, detail="Sandbox container not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sandboxes/{sandbox_id}/stop")
async def stop_sandbox(sandbox_id: str):
    """Stop a running sandbox"""
    container_name = get_container_name(sandbox_id)
    
    if not DOCKER_AVAILABLE or not docker_client:
        # Just update status in Supabase
        if supabase:
            supabase.table("sandboxes").update({"status": "stopped"}).eq("id", sandbox_id).execute()
        return {"status": "stopped", "sandbox_id": sandbox_id}
    
    try:
        container = docker_client.containers.get(container_name)
        container.stop(timeout=10)
        
        if supabase:
            supabase.table("sandboxes").update({"status": "stopped"}).eq("id", sandbox_id).execute()
        
        return {"status": "stopped", "sandbox_id": sandbox_id}
    except docker.errors.NotFound:
        if supabase:
            supabase.table("sandboxes").update({"status": "stopped"}).eq("id", sandbox_id).execute()
        return {"status": "stopped", "sandbox_id": sandbox_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/sandboxes/{sandbox_id}")
async def delete_sandbox(sandbox_id: str):
    """Delete a sandbox and its container"""
    container_name = get_container_name(sandbox_id)
    
    if DOCKER_AVAILABLE and docker_client:
        try:
            container = docker_client.containers.get(container_name)
            container.stop(timeout=5)
            container.remove()
        except docker.errors.NotFound:
            pass
        except Exception as e:
            print(f"Error removing container: {e}")
    
    return {"status": "deleted", "sandbox_id": sandbox_id}


@app.post("/sandboxes/{sandbox_id}/execute", response_model=ExecuteResponse)
async def execute_code(
    sandbox_id: str, 
    request: ExecuteRequest,
    x_api_key: str = Header(None)
):
    """Execute code in a sandbox"""
    import time
    import httpx
    
    # Verify API key
    if supabase and x_api_key:
        key_hash = hashlib.sha256(x_api_key.encode()).hexdigest()
        result = supabase.table("sandboxes").select("*").eq("id", sandbox_id).eq("api_key_hash", key_hash).single().execute()
        if not result.data:
            raise HTTPException(status_code=401, detail="Invalid API key")
    
    # Get sandbox endpoint
    sandbox = None
    if supabase:
        result = supabase.table("sandboxes").select("*").eq("id", sandbox_id).single().execute()
        sandbox = result.data
    
    if not sandbox:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    
    endpoint = sandbox.get("endpoint")
    if not endpoint:
        raise HTTPException(status_code=400, detail="Sandbox not running")
    
    start_time = time.time()
    
    try:
        async with httpx.AsyncClient(timeout=request.timeout) as client:
            response = await client.post(
                f"{endpoint}/execute",
                json={"code": request.code},
                headers={"X-API-Key": x_api_key or ""}
            )
            result = response.json()
            execution_time = int((time.time() - start_time) * 1000)
            
            return ExecuteResponse(
                success=result.get("success", False),
                output=result.get("output"),
                error=result.get("error"),
                execution_time_ms=execution_time
            )
    except httpx.TimeoutException:
        return ExecuteResponse(
            success=False,
            output=None,
            error="Execution timeout",
            execution_time_ms=request.timeout * 1000
        )
    except Exception as e:
        return ExecuteResponse(
            success=False,
            output=None,
            error=str(e),
            execution_time_ms=int((time.time() - start_time) * 1000)
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
