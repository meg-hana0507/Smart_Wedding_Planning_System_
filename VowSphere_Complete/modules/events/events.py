
import streamlit as st
import pandas as pd

from datetime import date, time

from services.event_service import (
    get_events,
    add_event,
    update_event,
    delete_event,
)

from modules.wedding_profile import get_wedding_profile


# ============================================================
# EVENT MANAGEMENT PAGE
# ============================================================

def render_events_module(user):

    st.title("💍 Event Management")
    st.write(
        "Plan, organize and manage all your wedding ceremonies "
        "and special occasions in one place."
    )

    # --------------------------------------------------------
    # WEDDING PROFILE
    # --------------------------------------------------------

    profile = get_wedding_profile(user["id"])

    if not profile:
        st.warning("Please create your Wedding Profile first.")
        return

    wedding_id = profile.id

    # --------------------------------------------------------
    # SUCCESS MESSAGE
    # --------------------------------------------------------

    success_message = st.session_state.pop(
        "event_success_message", None
    )

    if success_message:
        st.success(success_message)

    # --------------------------------------------------------
    # FETCH EVENTS
    # --------------------------------------------------------

    events = get_events(wedding_id)

    total_events = len(events)

    upcoming_events = sum(
        1 for event in events
        if event.event_date and event.event_date >= date.today()
    )

    completed_events = sum(
        1 for event in events
        if event.event_date and event.event_date < date.today()
    )

    # --------------------------------------------------------
    # EVENT SUMMARY
    # --------------------------------------------------------

    st.markdown("### Your Wedding Events")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Events", total_events)
    col2.metric("Upcoming Events", upcoming_events)
    col3.metric("Past Events", completed_events)

    st.divider()

    # --------------------------------------------------------
    # TABS
    # --------------------------------------------------------

    add_tab, list_tab, manage_tab = st.tabs(
        ["Add Event", "All Events", "Manage Events"]
    )

    # ========================================================
    # ADD EVENT
    # ========================================================

    with add_tab:

        st.subheader("Create a New Wedding Event")
        st.caption("Enter the details of your ceremony or occasion.")

        with st.form("add_event_form"):

            event_name = st.text_input(
                "Event Name",
                placeholder="Example: Haldi Ceremony",
            )

            event_date = st.date_input(
                "Event Date",
                value=date.today(),
            )

            col1, col2 = st.columns(2)

            with col1:
                start_time = st.time_input(
                    "Start Time",
                    value=time(9, 0),
                )

            with col2:
                end_time = st.time_input(
                    "End Time",
                    value=time(11, 0),
                )

            location = st.text_input(
                "Event Location",
                placeholder="Example: Grand Palace Hall",
            )

            submitted = st.form_submit_button(
                "Add Event",
                width="stretch",
            )

        if submitted:

            try:

                if not event_name.strip():
                    st.error("Please enter an event name.")

                elif end_time <= start_time:
                    st.error("End time must be later than start time.")

                else:

                    add_event(
                        wedding_id=wedding_id,
                        event_name=event_name,
                        event_date=event_date,
                        start_time=start_time,
                        end_time=end_time,
                        location=location,
                    )

                    st.session_state["event_success_message"] = (
                        f"{event_name.strip()} added successfully!"
                    )

                    st.rerun()

            except ValueError as error:
                st.warning(str(error))

            except Exception as error:
                st.error(f"Unable to add event: {error}")

    # ========================================================
    # ALL EVENTS
    # ========================================================

    with list_tab:

        st.subheader("Your Wedding Event List")

        if events:

            rows = []

            for event in events:

                rows.append({
                    "Event Name": event.event_name,
                    "Date": (
                        event.event_date.strftime("%d-%m-%Y")
                        if event.event_date else "Not specified"
                    ),
                    "Start Time": (
                        event.start_time.strftime("%I:%M %p")
                        if event.start_time else "-"
                    ),
                    "End Time": (
                        event.end_time.strftime("%I:%M %p")
                        if event.end_time else "-"
                    ),
                    "Location": event.location or "Not specified",
                })

            st.dataframe(
                rows,
                width="stretch",
                hide_index=True,
            )

            st.caption(f"Showing {total_events} wedding event(s).")

        else:

            st.info(
                "No events added yet. Go to Add Event to create your "
                "first wedding event."
            )

    # ========================================================
    # MANAGE EVENTS
    # ========================================================

    with manage_tab:

        st.subheader("Update or Delete an Event")

        if not events:

            st.info("Add an event before managing it.")

        else:

            event_options = {
                f"{event.event_name} "
                f"({event.event_date.strftime('%d-%m-%Y') if event.event_date else 'No date'}) "
                f"[ID: {event.id}]": event
                for event in events
            }

            selected_label = st.selectbox(
                "Select an event",
                list(event_options.keys()),
            )

            selected_event = event_options[selected_label]

            st.markdown("#### Edit Event Details")

            with st.form(f"edit_event_form_{selected_event.id}"):

                updated_name = st.text_input(
                    "Event Name",
                    value=selected_event.event_name,
                    key=f"edit_name_{selected_event.id}",
                )

                updated_date = st.date_input(
                    "Event Date",
                    value=selected_event.event_date or date.today(),
                    key=f"edit_date_{selected_event.id}",
                )

                col1, col2 = st.columns(2)

                with col1:

                    updated_start = st.time_input(
                        "Start Time",
                        value=selected_event.start_time or time(9, 0),
                        key=f"edit_start_{selected_event.id}",
                    )

                with col2:

                    updated_end = st.time_input(
                        "End Time",
                        value=selected_event.end_time or time(11, 0),
                        key=f"edit_end_{selected_event.id}",
                    )

                updated_location = st.text_input(
                    "Event Location",
                    value=selected_event.location or "",
                    key=f"edit_location_{selected_event.id}",
                )

                update_submitted = st.form_submit_button(
                    "Save Changes",
                    width="stretch",
                )

            if update_submitted:

                try:

                    if not updated_name.strip():
                        st.error("Event name is required.")

                    elif updated_end <= updated_start:
                        st.error(
                            "End time must be later than start time."
                        )

                    else:

                        updated = update_event(
                            event_id=selected_event.id,
                            wedding_id=wedding_id,
                            event_name=updated_name,
                            event_date=updated_date,
                            start_time=updated_start,
                            end_time=updated_end,
                            location=updated_location,
                        )

                        if updated:

                            st.session_state["event_success_message"] = (
                                "Event details updated successfully!"
                            )

                            st.rerun()

                        else:
                            st.error("Event could not be found.")

                except ValueError as error:
                    st.warning(str(error))

                except Exception as error:
                    st.error(f"Unable to update event: {error}")

            st.divider()

            st.markdown("#### Delete Event")

            st.warning(
                "Deleting an event will not delete its tasks. "
                "Tasks linked to this event will remain in your system "
                "without an event association."
            )

            if st.button(
                "Delete Selected Event",
                type="secondary",
                width="stretch",
            ):

                try:

                    deleted = delete_event(
                        selected_event.id,
                        wedding_id,
                    )

                    if deleted:

                        st.session_state["event_success_message"] = (
                            "Event deleted successfully!"
                        )

                        st.rerun()

                    else:
                        st.error("Event could not be found.")

                except Exception as error:
                    st.error(f"Unable to delete event: {error}")


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def render_events(user):
    render_events_module(user)
