import sys
import argparse
import click
import typer
import storage as st
import core


def format_stash(stash):
    """Return stash as one line of text."""
    return (
        f"{stash['number']} | {stash['city']} | {stash['x']}, {stash['y']} "
        f"| {stash['hint']} | found: {stash['found']}"
    )


def repl():
    stashes = st.load_stashes()
    while True:
        print("1 - add, 2 - search, 3 - edit stash, 4 - delete stash, 5 - show, 0 - exit")
        choice = input("Command: ").strip()
        if choice == "1":
            try:
                number = int(input("Enter number: "))
                city = input("Enter city: ")
                x = float(input("Enter x: "))
                y = float(input("Enter y: "))
                hint = input("Enter hint: ")
                core.add_stash(stashes, number, city, x, y, hint, False)
                print("Added")
            except ValueError as error:
                print("error:", error)

        elif choice == "2":
            city = input("Enter city: ")
            result = core.search_by_city(stashes, city)
            if not result:
                print("Nothing found")
            for stash in result:
                print(format_stash(stash))

        elif choice == "3":
            try:
                number = int(input("Enter number: "))
                city = input("Enter city: ")
                x = float(input("Enter x: "))
                y = float(input("Enter y: "))
                hint = input("Enter hint: ")
                found = input("Found? (y/n): ").strip().lower() == "y"
                core.edit_stash(stashes, number, city, x, y, hint, found)
                print("Edit done!")
            except ValueError as error:
                print("error:", error)

        elif choice == "4":
            try:
                number = int(input("Enter number: "))
                core.del_stash(stashes, number)
                print("Deleted!")
            except ValueError as error:
                print("error:", error)

        elif choice == "5":
            if not stashes:
                print("Nothing found")
            for stash in stashes:
                print(format_stash(stash))

        elif choice == "0":
            return

        else:
            print("wrong command!")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python cli.py", description="Stash tracker"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new stash")
    p_add.add_argument("number", type=int, help="Stash number")
    p_add.add_argument("city", help="City")
    p_add.add_argument("x", type=float, help="Coordinate x")
    p_add.add_argument("y", type=float, help="Coordinate y")
    p_add.add_argument("hint", nargs="+", help="Hint (one or more words)")

    sub.add_parser("show", help="Show all stashes")

    p_search = sub.add_parser("search", help="Search stashes by city")
    p_search.add_argument("city", help="City")

    p_edit = sub.add_parser("edit", help="Edit a stash")
    p_edit.add_argument("number", type=int, help="Stash number")
    p_edit.add_argument("city", help="City")
    p_edit.add_argument("x", type=float, help="Coordinate x")
    p_edit.add_argument("y", type=float, help="Coordinate y")
    p_edit.add_argument("hint", nargs="+", help="Hint (one or more words)")
    p_edit.add_argument("--found", action="store_true", help="Mark stash as found")

    p_delete = sub.add_parser("delete", help="Delete a stash")
    p_delete.add_argument("number", type=int, help="Stash number")

    sub.add_parser("repl", help="Start interactive mode")

    return parser


def run_from_args(args):
    if args.command == "repl":
        repl()
        return

    stashes = st.load_stashes()
    try:
        if args.command == "add":
            core.add_stash(
                stashes, args.number, args.city, args.x, args.y,
                " ".join(args.hint), False,
            )
            print("Added")
        elif args.command == "show":
            if not stashes:
                print("Nothing found")
            for stash in stashes:
                print(format_stash(stash))
        elif args.command == "search":
            result = core.search_by_city(stashes, args.city)
            if not result:
                print("Nothing found")
            for stash in result:
                print(format_stash(stash))
        elif args.command == "edit":
            core.edit_stash(
                stashes, args.number, args.city, args.x, args.y,
                " ".join(args.hint), args.found,
            )
            print("Edit done!")
        elif args.command == "delete":
            core.del_stash(stashes, args.number)
            print("Deleted!")
    except ValueError as error:
        print("error:", error)


@click.group(help="Stash tracker via Click")
def click_cli():
    pass


@click_cli.command("add")
@click.argument("number", type=int)
@click.argument("city")
@click.argument("x", type=float)
@click.argument("y", type=float)
@click.argument("hint", nargs=-1, required=True)
def click_add(number, city, x, y, hint):
    stashes = st.load_stashes()
    try:
        core.add_stash(stashes, number, city, x, y, " ".join(hint), False)
        click.echo("Added")
    except ValueError as error:
        click.echo(f"error: {error}")


@click_cli.command("show")
def click_show():
    stashes = st.load_stashes()
    if not stashes:
        click.echo("Nothing found")
    for stash in stashes:
        click.echo(format_stash(stash))


@click_cli.command("search")
@click.argument("city")
def click_search(city):
    stashes = st.load_stashes()
    result = core.search_by_city(stashes, city)
    if not result:
        click.echo("Nothing found")
    for stash in result:
        click.echo(format_stash(stash))


@click_cli.command("edit")
@click.argument("number", type=int)
@click.argument("city")
@click.argument("x", type=float)
@click.argument("y", type=float)
@click.argument("hint", nargs=-1, required=True)
@click.option("--found", is_flag=True, help="Mark stash as found")
def click_edit(number, city, x, y, hint, found):
    stashes = st.load_stashes()
    try:
        core.edit_stash(stashes, number, city, x, y, " ".join(hint), found)
        click.echo("Edit done!")
    except ValueError as error:
        click.echo(f"error: {error}")


@click_cli.command("delete")
@click.argument("number", type=int)
def click_delete(number):
    stashes = st.load_stashes()
    try:
        core.del_stash(stashes, number)
        click.echo("Deleted!")
    except ValueError as error:
        click.echo(f"error: {error}")


@click_cli.command("repl")
def click_repl():
    repl()


typer_app = typer.Typer(help="Stash tracker via Typer")


@typer_app.command("add")
def typer_add(number: int, city: str, x: float, y: float, hint: list[str]):
    stashes = st.load_stashes()
    try:
        core.add_stash(stashes, number, city, x, y, " ".join(hint), False)
        print("Added")
    except ValueError as error:
        print("error:", error)


@typer_app.command("show")
def typer_show():
    stashes = st.load_stashes()
    if not stashes:
        print("Nothing found")
    for stash in stashes:
        print(format_stash(stash))


@typer_app.command("search")
def typer_search(city: str):
    stashes = st.load_stashes()
    result = core.search_by_city(stashes, city)
    if not result:
        print("Nothing found")
    for stash in result:
        print(format_stash(stash))


@typer_app.command("edit")
def typer_edit(
    number: int,
    city: str,
    x: float,
    y: float,
    hint: list[str],
    found: bool = typer.Option(False, "--found", help="Mark stash as found"),
):
    stashes = st.load_stashes()
    try:
        core.edit_stash(stashes, number, city, x, y, " ".join(hint), found)
        print("Edit done!")
    except ValueError as error:
        print("error:", error)


@typer_app.command("delete")
def typer_delete(number: int):
    stashes = st.load_stashes()
    try:
        core.del_stash(stashes, number)
        print("Deleted!")
    except ValueError as error:
        print("error:", error)


@typer_app.command("repl")
def typer_repl():
    repl()


def main():
    if len(sys.argv) == 1:
        repl()
        return

    if sys.argv[1] == "click":
        click_cli(args=sys.argv[2:], prog_name="python cli.py click")
        return

    if sys.argv[1] == "typer":
        typer_app(args=sys.argv[2:], prog_name="python cli.py typer")
        return

    parser = build_parser()
    args = parser.parse_args()
    run_from_args(args)


if __name__ == "__main__":
    main()
    print("All good!")