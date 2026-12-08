import argparse
import storage as st
import core
from cli import format_stash


def build_parser():
    """Створює парсер із підкомандами: add, show, search, edit, delete"""
    parser = argparse.ArgumentParser(
        prog="python argparse_cli.py", description="Stash tracker"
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
    # store_true: True, якщо прапорець вказано, інакше False
    p_edit.add_argument("--found", action="store_true", help="Mark stash as found")

    p_delete = sub.add_parser("delete", help="Delete a stash")
    p_delete.add_argument("number", type=int, help="Stash number")

    return parser


def run_from_args(args):
    """Виконує команду, яку розібрав парсер.

    Список тайників завантажується один раз на запуск,
    уся логіка лишається в core.py, тут лише ввід і вивід.
    """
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


def main():
    """Розбирає аргументи командного рядка й запускає команду"""
    parser = build_parser()
    args = parser.parse_args()
    run_from_args(args)


if __name__ == "__main__":
    main()