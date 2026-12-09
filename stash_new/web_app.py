import streamlit as st
import storage
import core
import printer

st.set_page_config(page_title="Stash Tracker", layout="wide")
st.title("Stash Tracker")

stashes = storage.load_stashes()

with st.sidebar:
    st.header("Printer Service (PDF)")
    qr_link = st.text_input(
        "QR code data:",
        value=f"Stashes total: {len(stashes)}, found: {sum(1 for s in stashes if s['found'])}",
    )
    pdf_filename = st.text_input("Output file path:", value="data/stashes_report.pdf")

    if st.button("Generate PDF", use_container_width=True):
        if not pdf_filename.strip():
            st.error("Please specify a file name.")
        else:
            saved_path = printer.create_stashes_pdf(
                stashes,
                output_path=pdf_filename.strip(),
                qr_data=qr_link.strip() or "Stash Tracker",
            )
            st.success(f"Saved to {saved_path}")

            with open(saved_path, "rb") as f:
                st.download_button(
                    label="Download PDF",
                    data=f.read(),
                    file_name=saved_path.split("/")[-1],
                    mime="application/pdf",
                    use_container_width=True,
                )

total = len(stashes)
found_count = sum(1 for s in stashes if s["found"])
c1, c2, c3 = st.columns(3)
c1.metric("Total Stashes", total)
c2.metric("Found", found_count)
c3.metric("Remaining", total - found_count)

st.divider()

tab_list, tab_add, tab_edit = st.tabs(["List & Search", "Add Stash", "Edit / Delete"])

with tab_list:
    col_f1, col_f2 = st.columns([2, 1])
    search_city = col_f1.text_input("Search by city (leave empty to show all):")
    status_filter = col_f2.selectbox("Status:", ["All", "Not Found Only", "Found Only"])

    displayed = core.search_by_city(stashes, search_city.strip()) if search_city.strip() else stashes

    if status_filter == "Not Found Only":
        displayed = [s for s in displayed if not s["found"]]
    elif status_filter == "Found Only":
        displayed = [s for s in displayed if s["found"]]

    if not displayed:
        st.info("No stashes found.")
    else:
        st.dataframe(
            displayed,
            use_container_width=True,
            hide_index=True,
            column_config={
                "number": st.column_config.NumberColumn("#", format="%d"),
                "city": "City",
                "x": st.column_config.NumberColumn("X", format="%.2f"),
                "y": st.column_config.NumberColumn("Y", format="%.2f"),
                "hint": "Hint",
                "found": st.column_config.CheckboxColumn("Found"),
            },
        )

with tab_add:
    next_num = max((s["number"] for s in stashes), default=0) + 1
    with st.form("add_form", clear_on_submit=True):
        number = st.number_input("Stash number", min_value=1, step=1, value=next_num)
        city = st.text_input("City")
        col1, col2 = st.columns(2)
        x = col1.number_input("Coordinate X", format="%.4f", value=0.0)
        y = col2.number_input("Coordinate Y", format="%.4f", value=0.0)
        hint = st.text_area("Hint")
        found = st.checkbox("Already found")

        if st.form_submit_button("Add"):
            if not city.strip() or not hint.strip():
                st.error("Error: city and hint cannot be empty.")
            else:
                try:
                    core.add_stash(stashes, int(number), city.strip(), float(x), float(y), hint.strip(), found)
                    st.success(f"Stash #{int(number)} added!")
                    st.rerun()
                except ValueError as err:
                    st.error(f"Error: {err}")

with tab_edit:
    if not stashes:
        st.warning("The list is empty — nothing to edit.")
    else:
        options = {f"#{s['number']} — {s['city']} ({s['hint'][:30]})": s for s in stashes}
        selected_label = st.selectbox("Select stash:", list(options.keys()))
        selected = options[selected_label]

        with st.form("edit_form"):
            edit_city = st.text_input("City", value=selected["city"])
            col1, col2 = st.columns(2)
            edit_x = col1.number_input("Coordinate X", format="%.4f", value=float(selected["x"]))
            edit_y = col2.number_input("Coordinate Y", format="%.4f", value=float(selected["y"]))
            edit_hint = st.text_area("Hint", value=selected["hint"])
            edit_found = st.checkbox("Found", value=bool(selected["found"]))

            if st.form_submit_button("Save Changes"):
                if not edit_city.strip() or not edit_hint.strip():
                    st.error("Error: city and hint cannot be empty.")
                else:
                    try:
                        core.edit_stash(
                            stashes,
                            selected["number"],
                            edit_city.strip(),
                            float(edit_x),
                            float(edit_y),
                            edit_hint.strip(),
                            edit_found,
                        )
                        st.success("Changes saved!")
                        st.rerun()
                    except ValueError as err:
                        st.error(f"Error: {err}")

        if st.button(f"Delete Stash #{selected['number']}", type="primary"):
            try:
                core.del_stash(stashes, selected["number"])
                st.success("Deleted!")
                st.rerun()
            except ValueError as err:
                st.error(f"Error: {err}")