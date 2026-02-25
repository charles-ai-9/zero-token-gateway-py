from __future__ import annotations
import asyncio
import typer
from rich.console import Console
from rich.prompt import Prompt

app = typer.Typer(help="Zero Token Gateway CLI")
console = Console()


@app.command()
def auth(provider: str = typer.Option(..., "--provider", "-p", help="Provider: deepseek | claude | doubao")):
    """Capture and save credentials for a provider."""
    provider = provider.lower().strip()

    if provider == "deepseek":
        from providers.deepseek.auth import capture_credentials
        asyncio.run(capture_credentials(on_progress=console.print))

    elif provider == "claude":
        from providers.claude.auth import capture_credentials_cdp
        asyncio.run(capture_credentials_cdp(on_progress=console.print))

    elif provider == "doubao":
        from providers.doubao.auth import capture_credentials_manual
        capture_credentials_manual(on_progress=console.print)

    else:
        console.print(f"[red]Unknown provider: {provider}. Choose from: deepseek, claude, doubao[/red]")
        raise typer.Exit(1)

    console.print(f"[green]✓ {provider} credentials saved successfully.[/green]")


@app.command()
def start(
    host: str = typer.Option("127.0.0.1", "--host", help="Gateway host"),
    port: int = typer.Option(3001, "--port", "-p", help="Gateway port"),
):
    """Start the local API gateway."""
    import uvicorn
    from gateway.app import app as fastapi_app
    console.print(f"[bold green]Starting Zero Token Gateway on http://{host}:{port}[/bold green]")
    uvicorn.run(fastapi_app, host=host, port=port)


@app.command()
def status():
    """Check credential status for all providers."""
    from auth.store import load_credentials
    import time

    providers = ["deepseek", "claude", "doubao"]
    console.print("\n[bold]Provider Credential Status[/bold]")
    console.print("─" * 40)

    for p in providers:
        creds = load_credentials(p)
        if creds is None:
            console.print(f"  {p:<12} [red]✗ Not configured[/red]")
        else:
            age_hours = (time.time() - creds.captured_at) / 3600
            console.print(f"  {p:<12} [green]✓ Configured[/green]  (captured {age_hours:.1f}h ago)")

    console.print()


if __name__ == "__main__":
    app()

