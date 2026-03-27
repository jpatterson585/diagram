# diagram

A command-line tool for creating diagrams from text. Wraps [D2](https://d2lang.com) with shorthand commands, built-in templates, icon shortcuts, and presets for common diagram types.

## Features

- **Flowcharts** from inline text: `diagram flow "A -> B -> C"`
- **Sequence diagrams**: `diagram sequence "Alice -> Bob: hello; Bob -> Alice: hi"`
- **ER diagrams**: `diagram er "users.id -> orders.user_id"`
- **Grids**: `diagram grid "Mon; Tue; Wed; Thu; Fri" --cols 5`
- **UML class diagrams**: `diagram class "Animal: {+name: string; +speak(): void}"`
- **9 built-in templates**: pipeline, API, deploy, auth, microservices, decision tree, network, state machine, layers, Lightning
- **30+ icon shortcuts** for AWS, GCP, dev tools, and essentials
- **Theme presets**: 16 named themes (dark, terminal, earth, etc.)
- **Multiple output formats**: SVG (default), PNG, PDF
- Sketch mode (`--sketch`) for hand-drawn style
- Pipe from stdin: `echo "a -> b -> c" | diagram flow -`
- Live reload: `diagram open arch.d2`

## Requirements

- Python 3.8+
- [D2](https://d2lang.com) binary installed and on `$PATH`

Install D2:

```bash
# macOS
brew install d2

# Linux
curl -fsSL https://d2lang.com/install.sh | sh -s --

# Or see https://d2lang.com/tour/install
```

## Installation

```bash
# Clone the repo
git clone https://github.com/jpatterson585/diagram.git
cd diagram

# Option 1: symlink to somewhere on your PATH
ln -s "$(pwd)/diagram_cli.py" /usr/local/bin/diagram

# Option 2: just run it directly
python3 diagram_cli.py flow "A -> B -> C"
```

## Usage

### Quick diagrams

```bash
# Flowchart
diagram flow "User -> API -> Database"

# With sketch style and custom theme
diagram flow "Start -> Process -> Decision" --sketch --theme terminal

# Sequence diagram
diagram sequence "Client -> Server: request; Server -> DB: query; DB -> Server: rows; Server -> Client: response"

# ER diagram
diagram er "users.id -> orders.user_id; users.id -> posts.author_id"

# Grid layout
diagram grid "A; B; C; D; E; F" --cols 3

# UML class
diagram class "Animal: {+name: string; +speak(): void}"
```

### Templates

```bash
# List all templates
diagram template list

# Render a template
diagram template pipeline --sketch
diagram template auth --theme dark --open
diagram template microservices --png -o arch.png

# View template source (for customization)
diagram cat pipeline > my-pipeline.d2
diagram render my-pipeline.d2 --sketch
```

### Rendering options

```bash
# Output formats
diagram flow "A -> B" --png
diagram flow "A -> B" --pdf
diagram flow "A -> B" -o output.svg

# Themes
diagram themes                    # list all themes
diagram flow "A -> B" --theme terminal
diagram flow "A -> B" --theme dark

# Layout engines
diagram layouts                   # list available engines
diagram flow "A -> B" --layout elk

# Direction
diagram flow "A -> B -> C" --direction right
diagram flow "A -> B -> C" -d down

# Open in browser after rendering
diagram flow "A -> B" --open

# Live reload (watches for changes)
diagram open mydiagram.d2
```

### Reference commands

```bash
diagram icons              # list all icon shortcuts
diagram icons aws          # filter icons
diagram shapes             # list all D2 shape types
diagram styles             # list all D2 style properties
diagram themes             # list theme presets
diagram themes --json      # themes as JSON
diagram layouts            # list layout engines
```

### Pipe from stdin

```bash
echo "a -> b -> c" | diagram flow -
cat complex.d2 | diagram flow -
```

### Format D2 files

```bash
diagram fmt mydiagram.d2
```

## Built-in Templates

| Template | Description |
|----------|-------------|
| `pipeline` | Data processing pipeline (ingress -> process -> validate -> store -> notify) |
| `api` | REST API request/response flow with cache |
| `deploy` | CI/CD pipeline with test/approval gates |
| `auth` | Authentication / token exchange flow |
| `microservices` | Microservices with gateway and data stores |
| `decision` | Urgent/important decision matrix |
| `network` | Network topology (internet -> firewall -> DMZ -> internal) |
| `state-machine` | State machine with transitions |
| `layers` | Three-layer architecture (presentation -> business -> data) |
| `lightning` | Lightning Network payment flow |

## Icon Shortcuts

30+ shortcuts for common icons. Use in D2 with `icon:` property:

```bash
diagram icons          # see all
diagram icons aws      # filter
```

Categories: essentials (server, database, cloud, user, lock, etc.), dev tools (docker, python, go, react, etc.), AWS services, GCP services.

## Output

By default, diagrams are saved to `~/Desktop/diagram-YYYYMMDD-HHMMSS.svg`. Override with `-o`:

```bash
diagram flow "A -> B" -o ./output/my-diagram.svg
```
