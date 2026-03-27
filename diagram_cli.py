#!/usr/bin/env python3
"""diagram — CLI for creating diagrams via D2.

Wraps the d2 binary with templates, shorthand commands, and presets
for flowcharts, sequence diagrams, ER diagrams, grids, and more.

Examples:
    diagram flow "User -> API -> Database"
    diagram flow "Start -> Process -> Decision" --sketch
    diagram sequence "Alice -> Bob: hello; Bob -> Alice: hi"
    diagram er "users.id -> orders.user_id; users.id -> posts.author_id"
    diagram grid "A; B; C; D; E; F" --cols 3
    diagram class "Animal: {+name: string; +speak(): void}"
    diagram template pipeline --sketch
    diagram render input.d2 --png --theme 300
    diagram open input.d2
    diagram fmt input.d2
    diagram cat input.d2
    diagram icons
    echo "a -> b -> c" | diagram flow -
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

DIAGRAM_DIR = Path.home() / "Desktop"
ICON_BASE = "https://icons.terrastruct.com"

# ── Icon shortcuts ─────────────────────────────────────────────────────

ICON_SHORTCUTS = {
    # Essentials
    "server": f"{ICON_BASE}/essentials/Server.svg",
    "database": f"{ICON_BASE}/essentials/Database.svg",
    "cloud": f"{ICON_BASE}/essentials/Cloud.svg",
    "user": f"{ICON_BASE}/essentials/User.svg",
    "users": f"{ICON_BASE}/essentials/Users.svg",
    "lock": f"{ICON_BASE}/essentials/Lock.svg",
    "key": f"{ICON_BASE}/essentials/Key.svg",
    "search": f"{ICON_BASE}/essentials/Search.svg",
    "settings": f"{ICON_BASE}/essentials/Settings.svg",
    "network": f"{ICON_BASE}/essentials/Network.svg",
    "globe": f"{ICON_BASE}/essentials/Globe.svg",
    "mail": f"{ICON_BASE}/essentials/Mail.svg",
    "calendar": f"{ICON_BASE}/essentials/Calendar.svg",
    "folder": f"{ICON_BASE}/essentials/Folder.svg",
    "file": f"{ICON_BASE}/essentials/File.svg",
    "lightning": f"{ICON_BASE}/essentials/Lightning.svg",
    # Dev
    "docker": f"{ICON_BASE}/dev/docker.svg",
    "python": f"{ICON_BASE}/dev/python.svg",
    "go": f"{ICON_BASE}/dev/go.svg",
    "rust": f"{ICON_BASE}/dev/rust.svg",
    "javascript": f"{ICON_BASE}/dev/javascript.svg",
    "typescript": f"{ICON_BASE}/dev/typescript.svg",
    "react": f"{ICON_BASE}/dev/react.svg",
    "redis": f"{ICON_BASE}/dev/redis.svg",
    "postgresql": f"{ICON_BASE}/dev/postgresql.svg",
    "mysql": f"{ICON_BASE}/dev/mysql.svg",
    "mongodb": f"{ICON_BASE}/dev/mongodb.svg",
    "git": f"{ICON_BASE}/dev/git.svg",
    "github": f"{ICON_BASE}/dev/github.svg",
    "kubernetes": f"{ICON_BASE}/dev/kubernetes.svg",
    "linux": f"{ICON_BASE}/dev/linux.svg",
    "apple": f"{ICON_BASE}/dev/apple.svg",
    # Infra
    "firewall": f"{ICON_BASE}/infrastructure/Firewall.svg",
    # AWS (most common)
    "aws-lambda": f"{ICON_BASE}/aws/Lambda.svg",
    "aws-ec2": f"{ICON_BASE}/aws/EC2.svg",
    "aws-s3": f"{ICON_BASE}/aws/Simple-Storage-Service.svg",
    "aws-rds": f"{ICON_BASE}/aws/RDS.svg",
    "aws-sqs": f"{ICON_BASE}/aws/Simple-Queue-Service.svg",
    "aws-sns": f"{ICON_BASE}/aws/Simple-Notification-Service.svg",
    "aws-cloudfront": f"{ICON_BASE}/aws/CloudFront.svg",
    "aws-api-gw": f"{ICON_BASE}/aws/API-Gateway.svg",
    "aws-dynamo": f"{ICON_BASE}/aws/DynamoDB.svg",
    "aws-ecs": f"{ICON_BASE}/aws/Elastic-Container-Service.svg",
    # GCP
    "gcp-run": f"{ICON_BASE}/gcp/cloud-run.svg",
    "gcp-sql": f"{ICON_BASE}/gcp/cloud-sql.svg",
    "gcp-gke": f"{ICON_BASE}/gcp/google-kubernetes-engine.svg",
    "gcp-bigquery": f"{ICON_BASE}/gcp/bigquery.svg",
}

# ── Theme presets ──────────────────────────────────────────────────────

THEME_PRESETS = {
    "default": 0,
    "grey": 1,
    "terrastruct": 3,
    "cool": 4,
    "berry": 5,
    "grape": 6,
    "aubergine": 7,
    "colorblind": 8,
    "vanilla": 100,
    "orange": 101,
    "shirley": 102,
    "earth": 103,
    "evergreen": 104,
    "toast": 105,
    "dark": 200,
    "dark-terrastruct": 201,
    "terminal": 300,
    "terminal-grey": 301,
    "origami": 302,
    "c4": 303,
}

# ── Templates ──────────────────────────────────────────────────────────

TEMPLATES = {
    "pipeline": {
        "description": "Data processing pipeline (right-to-left flow)",
        "d2": """\
direction: right

ingress: Ingress {
  shape: queue
}
process: Process {
  shape: rectangle
}
validate: Validate {
  shape: diamond
}
store: Store {
  shape: cylinder
}
notify: Notify {
  shape: rectangle
}

ingress -> process: raw data
process -> validate: transformed
validate -> store: valid {
  style.stroke: green
}
validate -> process: retry {
  style.stroke: red
  style.stroke-dash: 5
}
store -> notify: complete
""",
    },
    "api": {
        "description": "REST API request/response flow",
        "d2": """\
direction: right

client: Client {
  shape: rectangle
}
lb: Load Balancer {
  shape: hexagon
}
api: API Server {
  shape: rectangle
}
cache: Cache {
  shape: cylinder
  style.fill: "#fff3cd"
}
db: Database {
  shape: cylinder
}

client -> lb: HTTPS
lb -> api: route
api -> cache: check {
  style.stroke-dash: 5
}
cache -> api: hit/miss {
  style.stroke-dash: 5
}
api -> db: query
db -> api: results
api -> lb: response
lb -> client: JSON
""",
    },
    "deploy": {
        "description": "CI/CD deployment pipeline with gates",
        "d2": """\
direction: right

commit: Git Push {
  shape: rectangle
}
ci: CI Build {
  shape: rectangle
}
test: Tests {
  shape: diamond
}
staging: Staging {
  shape: rectangle
  style.fill: "#fff3cd"
}
approval: Approve {
  shape: diamond
}
prod: Production {
  shape: rectangle
  style.fill: "#d4edda"
}

commit -> ci: trigger
ci -> test: run
test -> staging: pass {
  style.stroke: green
}
test -> ci: fail {
  style.stroke: red
  style.stroke-dash: 5
}
staging -> approval: review
approval -> prod: approved {
  style.stroke: green
}
approval -> staging: rejected {
  style.stroke: red
  style.stroke-dash: 5
}
""",
    },
    "auth": {
        "description": "Authentication / token exchange flow",
        "d2": """\
direction: down

user: User {
  shape: person
}
app: Application {
  shape: rectangle
}
auth: Auth Server {
  shape: rectangle
}
token: Token Store {
  shape: cylinder
}
resource: Protected Resource {
  shape: rectangle
  style.fill: "#d4edda"
}

user -> app: 1. login
app -> auth: 2. credentials
auth -> token: 3. create token
token -> auth: 4. JWT
auth -> app: 5. token
app -> user: 6. authenticated
user -> app: 7. request + token
app -> auth: 8. verify
auth -> app: 9. valid
app -> resource: 10. access
resource -> app: 11. data
app -> user: 12. response
""",
    },
    "microservices": {
        "description": "Microservices with gateway and data stores",
        "d2": """\
gateway: API Gateway {
  shape: hexagon
}

services: Services {
  users: User Service
  orders: Order Service
  payments: Payment Service
  notifications: Notification Service
}

data: Data Stores {
  users_db: Users DB {
    shape: cylinder
  }
  orders_db: Orders DB {
    shape: cylinder
  }
  cache: Redis Cache {
    shape: cylinder
    style.fill: "#fff3cd"
  }
  queue: Message Queue {
    shape: queue
  }
}

gateway -> services.users
gateway -> services.orders
gateway -> services.payments

services.users -> data.users_db
services.orders -> data.orders_db
services.orders -> data.cache
services.payments -> data.queue
data.queue -> services.notifications
""",
    },
    "decision": {
        "description": "Decision tree (urgent/important matrix)",
        "d2": """\
start: Start {
  shape: oval
}
check1: Is it urgent? {
  shape: diamond
}
check2: Is it important? {
  shape: diamond
}
check3: Is it important? {
  shape: diamond
}
do_now: Do it now {
  shape: rectangle
  style.fill: "#f8d7da"
}
schedule: Schedule it {
  shape: rectangle
  style.fill: "#fff3cd"
}
delegate: Delegate it {
  shape: rectangle
  style.fill: "#d4edda"
}
drop: Drop it {
  shape: rectangle
  style.fill: "#e2e3e5"
}

start -> check1
check1 -> check2: Yes
check1 -> check3: No
check2 -> do_now: Yes
check2 -> delegate: No
check3 -> schedule: Yes
check3 -> drop: No
""",
    },
    "network": {
        "description": "Network topology (internet → firewall → DMZ → internal)",
        "d2": """\
direction: right

internet: Internet {
  shape: cloud
}
fw: Firewall {
  shape: hexagon
  style.fill: "#f8d7da"
}

dmz: DMZ {
  style.fill: "#fff3cd"
  style.border-radius: 8
  lb: Load Balancer {
    shape: hexagon
  }
  web1: Web Server 1
  web2: Web Server 2
  lb -> web1
  lb -> web2
}

internal: Internal {
  style.fill: "#d4edda"
  style.border-radius: 8
  app: App Server
  db: Database {
    shape: cylinder
  }
  cache: Cache {
    shape: cylinder
  }
  app -> db
  app -> cache
}

internet -> fw
fw -> dmz.lb
dmz.web1 -> internal.app
dmz.web2 -> internal.app
""",
    },
    "state-machine": {
        "description": "State machine with transitions",
        "d2": """\
idle: Idle {
  shape: oval
}
running: Running {
  shape: rectangle
  style.fill: "#d4edda"
}
paused: Paused {
  shape: rectangle
  style.fill: "#fff3cd"
}
error: Error {
  shape: rectangle
  style.fill: "#f8d7da"
}
done: Done {
  shape: oval
  style.double-border: true
}

idle -> running: start
running -> paused: pause
paused -> running: resume
running -> done: complete
running -> error: fail
error -> running: retry
error -> done: abort
paused -> idle: cancel
""",
    },
    "layers": {
        "description": "Three-layer architecture (presentation → business → data)",
        "d2": """\
direction: down

presentation: Presentation Layer {
  style.fill: "#e3f2fd"
  style.border-radius: 8
  web: Web UI
  mobile: Mobile App
  cli: CLI
}

business: Business Layer {
  style.fill: "#fff3cd"
  style.border-radius: 8
  auth: Auth Service
  api: API Service
  worker: Background Worker
}

data: Data Layer {
  style.fill: "#d4edda"
  style.border-radius: 8
  db: Database {
    shape: cylinder
  }
  cache: Cache {
    shape: cylinder
  }
  queue: Message Queue {
    shape: queue
  }
}

presentation.web -> business.api
presentation.mobile -> business.api
presentation.cli -> business.api
business.api -> business.auth
business.api -> data.db
business.api -> data.cache
business.worker -> data.queue
data.queue -> business.worker
""",
    },
    "lightning": {
        "description": "Lightning Network payment flow (hold invoices)",
        "d2": """\
direction: right

classes: {
  btc: {
    style.fill: "#f7931a"
    style.font-color: white
  }
}

sponsor: Sponsor {
  shape: person
}
coord: Coordinator {
  shape: rectangle
}
lnd: LND Node {
  shape: hexagon
  class: btc
}
worker: Worker {
  shape: person
}

sponsor -> coord: 1. submit job
coord -> lnd: 2. create HOLD invoice
lnd -> coord: 3. payment_hash
coord -> sponsor: 4. L402 challenge
sponsor -> lnd: 5. pay invoice (held)
coord -> worker: 6. assign work
worker -> coord: 7. submit result
coord -> coord: 8. verify
coord -> lnd: 9. settle (reveal preimage) {
  style.stroke: green
}
lnd -> worker: 10. sats received {
  style.stroke: green
  style.stroke-width: 3
}
""",
    },
}


def _default_output(fmt="svg"):
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    return DIAGRAM_DIR / f"diagram-{ts}.{fmt}"


def _resolve_theme(value):
    """Resolve theme name or ID to numeric ID."""
    if value is None:
        return None
    if isinstance(value, int):
        return value
    try:
        return int(value)
    except ValueError:
        pass
    v = value.lower().replace(" ", "-")
    if v in THEME_PRESETS:
        return THEME_PRESETS[v]
    print(f"error: unknown theme '{value}'. Run 'diagram themes' to list.", file=sys.stderr)
    sys.exit(1)


def _resolve_format(args):
    """Determine output format from args."""
    if hasattr(args, "pdf") and args.pdf:
        return "pdf"
    if hasattr(args, "png") and args.png:
        return "png"
    return "svg"


def _run_d2(d2_input, output_path, sketch=False, theme=None, layout=None,
            direction=None, pad=None, center=False, animate=None,
            dark_theme=None):
    """Run d2 on input text, return output path."""
    if direction and "direction:" not in d2_input:
        d2_input = f"direction: {direction}\n\n{d2_input}"

    cmd = ["d2"]
    if sketch:
        cmd.append("--sketch")
    if theme is not None:
        cmd.extend(["--theme", str(theme)])
    if dark_theme is not None:
        cmd.extend(["--dark-theme", str(dark_theme)])
    if layout:
        cmd.extend(["--layout", layout])
    if pad is not None:
        cmd.extend(["--pad", str(pad)])
    if center:
        cmd.append("--center")
    if animate is not None:
        cmd.extend(["--animate-interval", str(animate)])

    with tempfile.NamedTemporaryFile(mode="w", suffix=".d2", delete=False) as f:
        f.write(d2_input)
        f.flush()
        tmp_input = f.name

    try:
        cmd.extend([tmp_input, str(output_path)])
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            print(f"error: d2 failed:\n{result.stderr}", file=sys.stderr)
            sys.exit(1)
    finally:
        os.unlink(tmp_input)

    return output_path


def _open_file(path):
    subprocess.run(["open", str(path)], check=False)


def _parse_inline(text):
    """Convert semicolon-separated shorthand to D2 lines."""
    return text.replace("; ", "\n").replace(";", "\n")


def _read_input(source):
    """Read D2 text from argument, stdin, or file."""
    if source == "-":
        return sys.stdin.read()
    p = Path(source)
    if p.exists() and p.suffix == ".d2":
        return p.read_text()
    return _parse_inline(source)


def _get_common(args):
    """Extract common rendering kwargs from args."""
    return dict(
        sketch=getattr(args, "sketch", False),
        theme=_resolve_theme(getattr(args, "theme", None)),
        layout=getattr(args, "layout", None),
        pad=getattr(args, "pad", None),
        center=getattr(args, "center", False),
        animate=getattr(args, "animate", None),
        dark_theme=_resolve_theme(getattr(args, "dark_theme", None)),
    )


def _finish(output, args):
    """Print output path and optionally open."""
    print(output)
    if getattr(args, "open", False):
        _open_file(output)


# ── Commands ───────────────────────────────────────────────────────────

def cmd_flow(args):
    """Create a flowchart from inline D2 or stdin."""
    d2_text = _read_input(args.input)
    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(d2_text, output, direction=getattr(args, "direction", None),
            **_get_common(args))
    _finish(output, args)


def cmd_sequence(args):
    """Create a sequence diagram."""
    d2_text = _read_input(args.input)

    if "shape: sequence_diagram" not in d2_text:
        d2_text = "seq: {\n  shape: sequence_diagram\n\n" + \
                  "\n".join(f"  {line}" for line in d2_text.splitlines()) + \
                  "\n}\n"

    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(d2_text, output, **_get_common(args))
    _finish(output, args)


def cmd_er(args):
    """Create an ER diagram from table definitions."""
    d2_text = _read_input(args.input)

    # If the input has no shape: sql_table, try to auto-detect table defs
    # and add sql_table shape. Simple heuristic: if there are lines with
    # "tablename.column" patterns connected by ->, it's FK relationships.
    if "shape: sql_table" not in d2_text:
        # Check if user provided structured table defs or just FK arrows
        lines = d2_text.strip().splitlines()
        has_tables = any("{" in line for line in lines)
        if not has_tables:
            # Pure FK notation: "users.id -> orders.user_id" only
            # We can't auto-generate table schemas from this alone,
            # but D2 handles it natively — it creates shapes for dotted keys
            pass

    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(d2_text, output, **_get_common(args))
    _finish(output, args)


def cmd_grid(args):
    """Create a grid diagram."""
    d2_text = _read_input(args.input)

    rows = getattr(args, "rows", None)
    cols = getattr(args, "cols", None)
    gap = getattr(args, "gap", None)

    if "grid-rows" not in d2_text and "grid-columns" not in d2_text:
        header = ""
        if cols:
            header += f"  grid-columns: {cols}\n"
        if rows:
            header += f"  grid-rows: {rows}\n"
        if not cols and not rows:
            header += "  grid-columns: 3\n"
        if gap is not None:
            header += f"  grid-gap: {gap}\n"

        d2_text = "grid: {\n" + header + "\n" + \
                  "\n".join(f"  {line}" for line in d2_text.splitlines()) + \
                  "\n}\n"

    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(d2_text, output, **_get_common(args))
    _finish(output, args)


def cmd_class(args):
    """Create a UML class diagram."""
    d2_text = _read_input(args.input)
    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(d2_text, output, **_get_common(args))
    _finish(output, args)


def cmd_template(args):
    """Create a diagram from a built-in template."""
    if args.name == "list":
        for name, t in sorted(TEMPLATES.items()):
            print(f"  {name:20s} {t['description']}")
        return

    tpl = TEMPLATES.get(args.name)
    if not tpl:
        print(f"error: unknown template '{args.name}'. Use 'diagram template list'.",
              file=sys.stderr)
        sys.exit(1)

    if args.show:
        print(tpl["d2"])
        return

    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(tpl["d2"], output, **_get_common(args))
    _finish(output, args)


def cmd_render(args):
    """Render a .d2 file to SVG/PNG/PDF."""
    input_path = Path(args.file)
    if not input_path.exists():
        print(f"error: {input_path} not found", file=sys.stderr)
        sys.exit(1)

    d2_text = input_path.read_text()
    fmt = _resolve_format(args)
    output = Path(args.output) if args.output else _default_output(fmt)
    _run_d2(d2_text, output, **_get_common(args))
    _finish(output, args)


def cmd_open(args):
    """Render and open a .d2 file in the browser (live reload)."""
    input_path = Path(args.file)
    if not input_path.exists():
        print(f"error: {input_path} not found", file=sys.stderr)
        sys.exit(1)

    cmd = ["d2", "--watch"]
    if args.sketch:
        cmd.append("--sketch")
    theme = _resolve_theme(args.theme)
    if theme is not None:
        cmd.extend(["--theme", str(theme)])
    if args.layout:
        cmd.extend(["--layout", args.layout])
    cmd.append(str(input_path))

    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        pass


def cmd_fmt(args):
    """Auto-format a .d2 file."""
    for f in args.files:
        result = subprocess.run(["d2", "fmt", f], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"error formatting {f}: {result.stderr}", file=sys.stderr)
        else:
            print(f"formatted: {f}")


def cmd_cat(args):
    """Print the D2 source of a template or file (for piping/editing)."""
    if args.source in TEMPLATES:
        print(TEMPLATES[args.source]["d2"])
    else:
        p = Path(args.source)
        if p.exists():
            print(p.read_text())
        else:
            print(f"error: '{args.source}' is not a template name or file path",
                  file=sys.stderr)
            sys.exit(1)


def cmd_themes(args):
    """List available D2 themes."""
    if getattr(args, "json_output", False):
        print(json.dumps(THEME_PRESETS, indent=2))
        return
    print("Preset names (use with --theme):\n")
    for name, tid in sorted(THEME_PRESETS.items(), key=lambda x: x[1]):
        print(f"  {name:20s} {tid}")
    print("\nAll themes from d2:\n")
    subprocess.run(["d2", "themes"], check=False)


def cmd_layouts(_args):
    """List available layout engines."""
    subprocess.run(["d2", "layout"], check=False)


def cmd_icons(args):
    """List icon shortcuts or search."""
    query = getattr(args, "query", None)
    if query:
        query = query.lower()
        matches = {k: v for k, v in ICON_SHORTCUTS.items() if query in k}
    else:
        matches = ICON_SHORTCUTS

    if not matches:
        print(f"no icons matching '{query}'")
        return

    for name, url in sorted(matches.items()):
        print(f"  {name:20s} {url}")

    print(f"\n{len(matches)} icons. Use in D2: icon: {ICON_BASE}/category/Name.svg")
    print(f"Full library: {ICON_BASE}")


def cmd_shapes(_args):
    """List all D2 shape types."""
    shapes = [
        ("rectangle", "default shape"),
        ("square", "1:1 aspect ratio"),
        ("page", ""),
        ("parallelogram", ""),
        ("document", ""),
        ("cylinder", "databases"),
        ("queue", "message queues"),
        ("package", ""),
        ("step", ""),
        ("callout", ""),
        ("stored_data", ""),
        ("person", "user/actor"),
        ("diamond", "decision/condition"),
        ("oval", "start/end"),
        ("circle", "1:1 aspect ratio"),
        ("hexagon", "load balancer/gateway"),
        ("cloud", "internet/external"),
        ("c4-person", "C4 architecture"),
        ("image", "standalone icon (requires icon: URL)"),
        ("sql_table", "ER diagram table"),
        ("class", "UML class diagram"),
        ("sequence_diagram", "sequence diagram container"),
    ]
    for name, note in shapes:
        suffix = f"  — {note}" if note else ""
        print(f"  {name:22s}{suffix}")


def cmd_styles(_args):
    """List all D2 style properties."""
    props = [
        ("opacity", "0.0 - 1.0", "shapes, connections"),
        ("stroke", "color (name, hex)", "shapes, connections"),
        ("fill", "color (name, hex)", "shapes only"),
        ("fill-pattern", "none|dots|lines|grain|paper", "shapes only"),
        ("stroke-width", "integer (pixels)", "shapes, connections"),
        ("stroke-dash", "integer (dash length)", "shapes, connections"),
        ("border-radius", "integer (pixels)", "shapes"),
        ("shadow", "true/false", "shapes"),
        ("3d", "true/false", "rectangles, squares"),
        ("multiple", "true/false", "shapes (stacked look)"),
        ("double-border", "true/false", "rectangles, ovals"),
        ("font", "font name", "text"),
        ("font-size", "integer (pixels)", "text"),
        ("font-color", "color", "text"),
        ("bold", "true/false", "text"),
        ("italic", "true/false", "text"),
        ("underline", "true/false", "text"),
        ("text-transform", "none|uppercase|lowercase|capitalize", "text"),
        ("animated", "true/false", "connections (flow animation)"),
        ("filled", "true/false", "arrowheads only"),
    ]
    print(f"  {'Property':20s} {'Values':35s} {'Applies To'}")
    print(f"  {'─' * 20} {'─' * 35} {'─' * 25}")
    for name, values, applies in props:
        print(f"  {name:20s} {values:35s} {applies}")


# ── Main ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog="diagram",
        description="Create diagrams from the command line (powered by D2).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
examples:
  diagram flow "A -> B -> C" --sketch
  diagram flow "A -> B: send; B -> C: forward" -d right --theme terminal
  diagram sequence "Alice -> Bob: hi; Bob -> Alice: hello" -s
  diagram er "users.id -> orders.user_id" --theme dark
  diagram grid "Mon; Tue; Wed; Thu; Fri" --cols 5 --gap 0
  diagram class - < myclass.d2
  diagram template list
  diagram template lightning --sketch --open
  diagram render arch.d2 --png --theme earth
  diagram open arch.d2 --sketch
  diagram cat pipeline > my-pipeline.d2
  diagram icons aws
  diagram shapes
  diagram styles
""",
    )
    sub = parser.add_subparsers(dest="command")

    # Shared flags
    def add_common(p, with_direction=False):
        p.add_argument("-o", "--output", help="output file path")
        p.add_argument("--sketch", "-s", action="store_true",
                       help="hand-drawn sketch style")
        p.add_argument("--png", action="store_true", help="output PNG")
        p.add_argument("--pdf", action="store_true", help="output PDF")
        p.add_argument("--theme", "-t", default=None,
                       help="theme name or ID (run 'diagram themes')")
        p.add_argument("--dark-theme", default=None,
                       help="dark mode theme name or ID")
        p.add_argument("--layout", "-l", default=None,
                       help="layout engine: dagre (default), elk")
        p.add_argument("--pad", type=int, default=None,
                       help="padding around diagram (pixels)")
        p.add_argument("--center", action="store_true",
                       help="center diagram in viewbox")
        p.add_argument("--animate", type=int, default=None,
                       help="animation interval in ms (for layers/steps)")
        p.add_argument("--open", action="store_true",
                       help="open result after rendering")
        if with_direction:
            p.add_argument("--direction", "-d", default=None,
                           help="layout direction: right, down, left, up")

    # flow
    p = sub.add_parser("flow", help="create a flowchart")
    p.add_argument("input", help='D2 text, file.d2, or "-" for stdin')
    add_common(p, with_direction=True)

    # sequence
    p = sub.add_parser("sequence", aliases=["seq"],
                       help="create a sequence diagram")
    p.add_argument("input", help='D2 text, file.d2, or "-" for stdin')
    add_common(p)

    # er
    p = sub.add_parser("er", help="create an ER / sql_table diagram")
    p.add_argument("input", help='D2 text, file.d2, or "-" for stdin')
    add_common(p, with_direction=True)

    # grid
    p = sub.add_parser("grid", help="create a grid diagram")
    p.add_argument("input", help='D2 text, file.d2, or "-" for stdin')
    p.add_argument("--cols", type=int, default=None, help="number of columns")
    p.add_argument("--rows", type=int, default=None, help="number of rows")
    p.add_argument("--gap", type=int, default=None, help="gap between cells (pixels)")
    add_common(p)

    # class
    p = sub.add_parser("class", help="create a UML class diagram")
    p.add_argument("input", help='D2 text, file.d2, or "-" for stdin')
    add_common(p, with_direction=True)

    # template
    p = sub.add_parser("template", aliases=["tpl"],
                       help="create from a built-in template")
    p.add_argument("name", help="template name or 'list'")
    p.add_argument("--show", action="store_true",
                   help="print D2 source instead of rendering")
    add_common(p)

    # render
    p = sub.add_parser("render", help="render a .d2 file")
    p.add_argument("file", help="path to .d2 file")
    add_common(p)

    # open (live reload)
    p = sub.add_parser("open", help="render with live reload in browser")
    p.add_argument("file", help="path to .d2 file")
    p.add_argument("--sketch", "-s", action="store_true")
    p.add_argument("--theme", "-t", default=None)
    p.add_argument("--layout", "-l", default=None)

    # fmt
    p = sub.add_parser("fmt", help="auto-format .d2 files")
    p.add_argument("files", nargs="+", help=".d2 files to format")

    # cat
    p = sub.add_parser("cat", help="print D2 source of template or file")
    p.add_argument("source", help="template name or path to .d2 file")

    # icons
    p = sub.add_parser("icons", help="list icon shortcuts")
    p.add_argument("query", nargs="?", help="filter icons by name")

    # shapes
    sub.add_parser("shapes", help="list all D2 shape types")

    # styles
    sub.add_parser("styles", help="list all D2 style properties")

    # themes
    p = sub.add_parser("themes", help="list available themes")
    p.add_argument("--json", dest="json_output", action="store_true")

    # layouts
    sub.add_parser("layouts", help="list available layout engines")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    COMMANDS = {
        "flow": cmd_flow,
        "sequence": cmd_sequence,
        "seq": cmd_sequence,
        "er": cmd_er,
        "grid": cmd_grid,
        "class": cmd_class,
        "template": cmd_template,
        "tpl": cmd_template,
        "render": cmd_render,
        "open": cmd_open,
        "fmt": cmd_fmt,
        "cat": cmd_cat,
        "icons": cmd_icons,
        "shapes": cmd_shapes,
        "styles": cmd_styles,
        "themes": cmd_themes,
        "layouts": cmd_layouts,
    }
    COMMANDS[args.command](args)


if __name__ == "__main__":
    main()
