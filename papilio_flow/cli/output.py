from papilio_cli import Terminal
from rich.pretty import Pretty


def show(data: dict, as_json: bool) -> None:
    terminal = Terminal()
    if as_json:
        terminal.json(data)
    else:
        terminal.out.print(Pretty(data, expand_all=True))
