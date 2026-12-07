from ipaddress import ip_address

import typer


def is_loopback(host: str | None) -> bool:
    """Only trust explicit loopback IPs, without resolving an arbitrary hostname."""
    if host is None:
        return False
    try:
        return ip_address(host.strip("[]")).is_loopback
    except ValueError:
        return False


def confirm(prompt: str) -> bool:
    try:
        return input(prompt) == "y"
    except (EOFError, KeyboardInterrupt):
        return False


def approve_transfer(destination: str, host: str | None, data: str) -> bool:
    if is_loopback(host):
        return True
    typer.echo(f"Destination: {destination}", err=True)
    typer.echo(f"Data to send: {data}", err=True)
    if confirm("Send to this provider? Type y to confirm: "):
        return True
    typer.echo("Transfer declined.", err=True)
    return False
