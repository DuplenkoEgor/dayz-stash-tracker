import FreeSimpleGUI as sg
import storage as st
import core
from cli import format_stash


def format_list(stashes):
    return [format_stash(s) for s in stashes]


def main():
    stashes = st.load_stashes()
    displayed_stashes = list(stashes)

    layout = [
        [
            sg.Text("№:", size=(4, 1)),
            sg.Input(key="number", size=(8, 1)),
            sg.Text("Місто:", size=(6, 1)),
            sg.Input(key="city", size=(18, 1)),
            sg.Checkbox("Знайдено", key="found"),
        ],
        [
            sg.Text("X:", size=(4, 1)),
            sg.Input(key="x", size=(10, 1)),
            sg.Text("Y:", size=(4, 1)),
            sg.Input(key="y", size=(10, 1)),
        ],
        [
            sg.Text("Підказка:", size=(8, 1)),
            sg.Input(key="hint", size=(38, 1)),
        ],
        [
            sg.Button("Додати", key="add"),
            sg.Button("Редагувати", key="edit"),
            sg.Button("Видалити", key="delete"),
            sg.Button("Очистити поля", key="clear_fields"),
        ],
        [
            sg.Text("Пошук по місту:"),
            sg.Input(key="search_city", size=(20, 1)),
            sg.Button("Знайти", key="search"),
            sg.Button("Показати всі", key="show_all"),
        ],
        [
            sg.Listbox(
                values=format_list(displayed_stashes),
                key="stashes_list",
                size=(60, 10),
                enable_events=True,
            )
        ],
        [sg.Button("Вихід", key="exit")],
    ]

    window = sg.Window("Stash Tracker", layout, font=("Helvetica", 13))

    def refresh_list(items):
        nonlocal displayed_stashes
        displayed_stashes = list(items)
        window["stashes_list"].update(values=format_list(displayed_stashes))

    def clear_inputs():
        window["number"].update(value="")
        window["city"].update(value="")
        window["x"].update(value="")
        window["y"].update(value="")
        window["hint"].update(value="")
        window["found"].update(value=False)

    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, "exit"):
            break

        # Клик по строке в списке — заполняем поля для удобного редактирования/удаления
        if event == "stashes_list":
            indexes = window["stashes_list"].get_indexes()
            if indexes:
                selected = displayed_stashes[indexes[0]]
                window["number"].update(value=str(selected["number"]))
                window["city"].update(value=selected["city"])
                window["x"].update(value=str(selected["x"]))
                window["y"].update(value=str(selected["y"]))
                window["hint"].update(value=selected["hint"])
                window["found"].update(value=selected["found"])

        elif event == "clear_fields":
            clear_inputs()

        elif event == "add":
            city = values["city"].strip()
            hint = values["hint"].strip()
            if not city or not hint:
                sg.popup_error("Заповніть місто та підказку")
                continue

            try:
                number = int(values["number"].strip())
                x = float(values["x"].strip())
                y = float(values["y"].strip())
            except ValueError:
                sg.popup_error("Номер має бути цілим числом, а координати X, Y — числами")
                continue

            try:
                core.add_stash(stashes, number, city, x, y, hint, values["found"])
                refresh_list(stashes)
                clear_inputs()
            except ValueError as err:
                sg.popup_error(str(err))

        elif event == "edit":
            indexes = window["stashes_list"].get_indexes()
            if not indexes:
                sg.popup_error("Оберіть тайник зі списку для редагування")
                continue

            selected = displayed_stashes[indexes[0]]
            city = values["city"].strip()
            hint = values["hint"].strip()
            if not city or not hint:
                sg.popup_error("Місто та підказка не можуть бути порожніми")
                continue

            try:
                x = float(values["x"].strip())
                y = float(values["y"].strip())
            except ValueError:
                sg.popup_error("Координати X та Y мають бути числами")
                continue

            try:
                core.edit_stash(
                    stashes, selected["number"], city, x, y, hint, values["found"]
                )
                refresh_list(stashes)
                clear_inputs()
            except ValueError as err:
                sg.popup_error(str(err))

        elif event == "delete":
            indexes = window["stashes_list"].get_indexes()
            if not indexes:
                sg.popup_error("Оберіть тайник зі списку для видалення")
                continue

            selected = displayed_stashes[indexes[0]]
            try:
                core.del_stash(stashes, selected["number"])
                refresh_list(stashes)
                clear_inputs()
            except ValueError as err:
                sg.popup_error(str(err))

        elif event == "search":
            query = values["search_city"].strip()
            if not query:
                sg.popup_error("Введіть назву міста для пошуку")
                continue
            found_items = core.search_by_city(stashes, query)
            refresh_list(found_items)
            if not found_items:
                sg.popup("Нічого не знайдено")

        elif event == "show_all":
            window["search_city"].update(value="")
            refresh_list(stashes)

    window.close()


if __name__ == "__main__":
    main()