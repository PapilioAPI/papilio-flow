from .cli.app import app
from .cli.errors import ERRORS, report


def main() -> None:
    try:
        app()
    except ERRORS as error:
        report(error)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
