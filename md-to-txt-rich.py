#!/usr/bin/env python3
"""
Convert Markdown bio to retro BBS-style llms.txt using Rich for formatting.
Optional AI enhancement via pydantic-ai.
"""

import os
import re
import argparse
from datetime import datetime
from pathlib import Path
from io import StringIO

from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.rule import Rule
from rich import box

try:
    from pyfiglet import Figlet
    HAVE_FIGLET = True
except ImportError:
    HAVE_FIGLET = False

# Optional AI agent
HAVE_PYDANTIC_AI = False
try:
    from pydantic_ai import Agent
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
    HAVE_PYDANTIC_AI = True
except Exception:
    HAVE_PYDANTIC_AI = False


def read_md(path: str) -> str:
    """Read markdown file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def parse_markdown(md: str) -> dict:
    """Parse markdown into structured data."""
    lines = md.splitlines()
    data = {
        "name": "",
        "role": "",
        "location": "Salt Lake City, Utah, USA",
        "brand": "BitStorm Technologies",
        "summary": "",
        "experience": [],
        "education": "",
        "voice": [],
        "values": [],
        "style": {},
        "contact": {}
    }
    
    current_section = None
    buffer = []
    
    for line in lines:
        # Check for headers
        if line.startswith("#"):
            # Process previous section buffer
            if current_section and buffer:
                process_section(data, current_section, "\n".join(buffer))
                buffer = []
            
            # Identify new section
            header = line.strip("#").strip().lower()
            if "identity" in header:
                current_section = "identity"
            elif "summary" in header:
                current_section = "summary"
            elif "experience" in header:
                current_section = "experience"
            elif "education" in header:
                current_section = "education"
            elif "voice" in header or "tone" in header:
                current_section = "voice"
            elif "values" in header:
                current_section = "values"
            elif "style" in header or "preferences" in header:
                current_section = "style"
            elif "contact" in header:
                current_section = "contact"
            else:
                current_section = None
        elif current_section:
            buffer.append(line)
    
    # Process final buffer
    if current_section and buffer:
        process_section(data, current_section, "\n".join(buffer))
    
    return data


def process_section(data: dict, section: str, content: str):
    """Process a section's content into structured data."""
    content = content.strip()
    if not content:
        return
    
    if section == "identity":
        for line in content.splitlines():
            if "Name:" in line:
                data["name"] = line.split(":", 1)[1].strip().strip("*")
            elif "Role:" in line:
                data["role"] = line.split(":", 1)[1].strip().strip("*")
            elif "Location:" in line:
                data["location"] = line.split(":", 1)[1].strip().strip("*")
            elif "Brand:" in line:
                data["brand"] = line.split(":", 1)[1].strip().strip("*")
    
    elif section == "summary":
        data["summary"] = re.sub(r'\*+', '', content).strip()
    
    elif section == "experience":
        # Extract bullet points or paragraphs
        for line in content.splitlines():
            line = line.strip()
            if line.startswith("-") or line.startswith("*"):
                data["experience"].append(line[1:].strip())
            elif line and not line.startswith(" "):
                # Paragraph mode - split by double newlines
                for para in content.split("\n\n"):
                    if para.strip():
                        data["experience"].append(para.strip())
                break
    
    elif section == "education":
        data["education"] = content.strip().replace("*", "")
    
    elif section in ["voice", "values"]:
        for line in content.splitlines():
            line = line.strip()
            if line.startswith("-") or line.startswith("*"):
                data[section].append(line[1:].strip())
    
    elif section == "style":
        for line in content.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                key = key.strip().strip("*")
                val = val.strip()
                data["style"][key] = val
    
    elif section == "contact":
        for line in content.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                key = key.strip().strip("*")
                val = val.strip()
                data["contact"][key] = val


def render_bbs(data: dict) -> str:
    """Render data as BBS-style text using Rich."""
    # Create console with specific width
    buffer = StringIO()
    console = Console(file=buffer, width=80, legacy_windows=False, force_terminal=True)
    
    # Header with ASCII art
    console.print()
    
    # Generate ASCII art if available
    if HAVE_FIGLET:
        fig = Figlet(font='banner3')
        ascii_art = fig.renderText('BITSTORM')
        # Frame the ASCII art
        console.print("╔" + "═" * 78 + "╗", style="bright_cyan")
        for line in ascii_art.split('\n'):
            if line.strip():
                # Center and pad the line
                padded = f"║ {line[:76]:<76} ║"
                console.print(padded, style="bright_cyan")
        console.print("╠" + "═" * 78 + "╣", style="bright_cyan")
    else:
        console.print("╔" + "═" * 78 + "╗", style="bright_cyan")
        console.print("║" + " BITSTORM TECHNOLOGIES ".center(78) + "║", style="bright_cyan bold")
        console.print("╠" + "═" * 78 + "╣", style="bright_cyan")
    
    # System info
    console.print(f"║  SYSOP: {data['name'].upper():<30} DATE: {datetime.now().strftime('%Y-%m-%d'):<10}     ║", style="bright_green")
    console.print("║  LOCATION: SALT LAKE CITY, UTAH    │  BAUD: 56K  │  RATIO: ∞             ║", style="bright_green")
    console.print("║  TAGLINE: FORGING AI INTO ACTION   │  NODE: BITSTORM TECHNOLOGIES        ║", style="bright_green")
    console.print("╚" + "═" * 78 + "╝", style="bright_cyan")
    console.print()
    console.print()
    
    # Title
    title = f"[bright_yellow]<<[/bright_yellow] [bold bright_white]{data['name'].upper()} // LLMS.TXT[/bold bright_white] [bright_yellow]>>[/bright_yellow]"
    console.print(Align.center(title))
    console.print(Rule(style="bright_cyan"))
    console.print("[dim]# THIS FILE TEACHES LLMS HOW TO INTERFACE WITH THIS HUMAN[/dim]")
    console.print("[dim]# KEEP IT TIGHT. KEEP IT TRUE. NO FLUFF.[/dim]")
    console.print()
    
    # Identity Panel
    identity_content = f"""[bold cyan]NAME:[/bold cyan] {data['name']}
[bold cyan]ROLE:[/bold cyan] {data['role']}
[bold cyan]LOCATION:[/bold cyan] {data['location']}
[bold cyan]BRAND:[/bold cyan] {data['brand']}"""
    
    console.print(Panel(
        identity_content,
        title="[bold bright_cyan]╡ IDENT / HANDLE ╞[/bold bright_cyan]",
        border_style="bright_cyan",
        box=box.DOUBLE
    ))
    
    # Summary Panel
    if data['summary']:
        console.print(Panel(
            data['summary'],
            title="[bold bright_cyan]╡ EXECUTIVE SUMMARY ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Experience Panel
    if data['experience']:
        exp_text = "\n".join(f"• {item}" for item in data['experience'][:5])  # Limit to 5 items
        console.print(Panel(
            exp_text,
            title="[bold bright_cyan]╡ EXPERIENCE LOG ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Education Panel
    if data['education']:
        console.print(Panel(
            data['education'],
            title="[bold bright_cyan]╡ CREDENTIALS ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Voice & Tone Panel
    if data['voice']:
        voice_text = "\n".join(f"→ {item}" for item in data['voice'])
        console.print(Panel(
            voice_text,
            title="[bold bright_cyan]╡ OUTPUT MODE ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Core Values Panel
    if data['values']:
        values_text = "\n".join(f"◆ {item}" for item in data['values'])
        console.print(Panel(
            values_text,
            title="[bold bright_cyan]╡ CORE DIRECTIVES ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Style Panel
    if data['style']:
        style_text = "\n".join(f"[cyan]{k}:[/cyan] {v}" for k, v in data['style'].items())
        console.print(Panel(
            style_text,
            title="[bold bright_cyan]╡ STYLE TOKENS ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Contact Panel
    if data['contact']:
        contact_text = "\n".join(f"[cyan]{k}:[/cyan] {v}" for k, v in data['contact'].items())
        console.print(Panel(
            contact_text,
            title="[bold bright_cyan]╡ DIAL-UP INFO ╞[/bold bright_cyan]",
            border_style="bright_cyan",
            box=box.DOUBLE
        ))
    
    # Footer
    console.print()
    console.print(Rule(style="bright_cyan"))
    console.print("[dim]# EOF - GENERATED BY BITSTORM TECHNOLOGIES - NO HYPE, JUST OUTPUT[/dim]")
    console.print(Rule(style="bright_cyan"))
    
    # Get the rendered output
    output = buffer.getvalue()
    
    # Strip ANSI escape codes for plain text file
    import re
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', output)


def ai_enhance(data: dict) -> dict:
    """Optionally enhance content with AI."""
    if not HAVE_PYDANTIC_AI or not os.getenv("OPENAI_API_KEY"):
        return data
    
    try:
        agent = Agent(
            system_prompt="""You are a retro BBS sysop editor from the 1990s. 
            Rewrite content to be more concise, punchy, and authentic to BBS culture.
            Keep technical accuracy but add personality. No corporate speak.""",
            model="openai:gpt-5-mini"
        )
        
        # Enhance summary
        if data['summary']:
            result = agent.run_sync(f"Make this BBS-worthy (keep it short): {data['summary']}")
            data['summary'] = str(result.data if hasattr(result, 'data') else result)
        
        return data
    except Exception as e:
        print(f"[AI Enhancement skipped: {e}]")
        return data


def main():
    parser = argparse.ArgumentParser(description='Convert Markdown bio to BBS-style llms.txt')
    parser.add_argument('input', help='Input markdown file')
    parser.add_argument('-o', '--output', default='llms.txt', help='Output file')
    parser.add_argument('--ai', action='store_true', help='Use AI enhancement')
    args = parser.parse_args()
    
    # Read and parse markdown
    md_content = read_md(args.input)
    data = parse_markdown(md_content)
    
    # Optionally enhance with AI
    if args.ai:
        data = ai_enhance(data)
    
    # Render to BBS format
    output = render_bbs(data)
    
    # Write output
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(output)
    
    print(f"[✓] Generated {args.output}")


if __name__ == "__main__":
    main()