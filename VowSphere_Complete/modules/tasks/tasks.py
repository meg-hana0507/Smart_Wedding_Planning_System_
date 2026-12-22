
import streamlit as st
from datetime import date

from services.task_service import (
    get_tasks,
    add_task,
    update_task,
    delete_task,
    TASK_STATUSES,
    TASK_PRIORITIES,
)

from services.event_service import get_events
from modules.wedding_profile import get_wedding_profile


def render_tasks_module(user):

    st.title("📋 Task Management")
    st.write(
        "Organize your wedding preparations, assign priorities "
        "and keep track of every important task."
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
        "task_success_message", None
    )

    if success_message:
        st.success(success_message)

    # --------------------------------------------------------
    # FETCH DATA
    # --------------------------------------------------------

    tasks = get_tasks(wedding_id)
    events = get_events(wedding_id)

    total_tasks = len(tasks)

    completed_tasks = sum(
        1 for task in tasks if task.status == "Completed"
    )

    pending_tasks = sum(
        1 for task in tasks if task.status == "Pending"
    )

    in_progress_tasks = sum(
        1 for task in tasks if task.status == "In Progress"
    )

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    st.markdown("### Your Wedding Tasks")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Tasks", total_tasks)
    c2.metric("Pending", pending_tasks)
    c3.metric("In Progress", in_progress_tasks)
    c4.metric("Completed", completed_tasks)

    st.divider()

    # --------------------------------------------------------
    # EVENT OPTIONS
    # --------------------------------------------------------

    event_options = {
        f"{event.event_name} (ID: {event.id})": event.id
        for event in events
    }

    event_labels = ["No event linked"] + list(event_options.keys())

    event_ids = [None] + list(event_options.values())

    # --------------------------------------------------------
    # TABS
    # --------------------------------------------------------

    add_tab, list_tab, manage_tab = st.tabs(
        ["Add Task", "All Tasks", "Manage Tasks"]
    )

    # ========================================================
    # ADD TASK
    # ========================================================

    with add_tab:

        st.subheader("Create a New Task")

        with st.form("add_task_form"):

            task_name = st.text_input(
                "Task Name",
                placeholder="Example: Book wedding photographer",
            )

            deadline = st.date_input(
                "Deadline",
                value=date.today(),
            )

            event_selection = st.selectbox(
                "Link to Wedding Event",
                event_labels,
            )

            priority = st.selectbox(
                "Priority",
                TASK_PRIORITIES,
                index=1,
            )

            status = st.selectbox(
                "Task Status",
                TASK_STATUSES,
            )

            submitted = st.form_submit_button(
                "Add Task",
                width="stretch",
            )

        if submitted:

            try:

                if not task_name.strip():
                    st.error("Please enter a task name.")

                else:

                    selected_event_id = event_options.get(
                        event_selection
                    )

                    add_task(
                        wedding_id=wedding_id,
                        task_name=task_name,
                        deadline=deadline,
                        status=status,
                        priority=priority,
                        event_id=selected_event_id,
                    )

                    st.session_state["task_success_message"] = (
                        f"{task_name.strip()} added successfully!"
                    )

                    st.rerun()

            except ValueError as error:
                st.warning(str(error))

            except Exception as error:
                st.error(f"Unable to add task: {error}")

    # ========================================================
    # ALL TASKS
    # ========================================================

    with list_tab:

        st.subheader("Your Wedding Task List")

        if tasks:

            rows = []

            for task in tasks:

                linked_event = next(
                    (
                        event.event_name
                        for event in events
                        if event.id == task.event_id
                    ),
                    "Not linked",
                )

                rows.append({
                    "Task": task.task_name,
                    "Deadline": (
                        task.deadline.strftime("%d-%m-%Y")
                        if task.deadline else "Not specified"
                    ),
                    "Event": linked_event,
                    "Priority": task.priority,
                    "Status": task.status,
                })

            st.dataframe(
                rows,
                width="stretch",
                hide_index=True,
            )

            st.caption(f"Showing {total_tasks} task(s).")

        else:

            st.info(
                "No tasks added yet. Create your first task "
                "using the Add Task tab."
            )

    # ========================================================
    # MANAGE TASKS
    # ========================================================

    with manage_tab:

        st.subheader("Update or Delete Tasks")

        if not tasks:

            st.info("Add tasks before managing them.")

        else:

            task_options = {
                f"{task.task_name} (ID: {task.id})": task
                for task in tasks
            }

            selected_label = st.selectbox(
                "Select a Task",
                list(task_options.keys()),
            )

            selected_task = task_options[selected_label]

            st.markdown("#### Edit Task Details")

            current_event_index = (
                event_ids.index(selected_task.event_id)
                if selected_task.event_id in event_ids
                else 0
            )

            with st.form(f"edit_task_form_{selected_task.id}"):

                updated_name = st.text_input(
                    "Task Name",
                    value=selected_task.task_name,
                    key=f"task_name_{selected_task.id}",
                )

                updated_deadline = st.date_input(
                    "Deadline",
                    value=selected_task.deadline or date.today(),
                    key=f"task_deadline_{selected_task.id}",
                )

                updated_event = st.selectbox(
                    "Link to Wedding Event",
                    event_labels,
                    index=current_event_index,
                    key=f"task_event_{selected_task.id}",
                )

                updated_priority = st.selectbox(
                    "Priority",
                    TASK_PRIORITIES,
                    index=TASK_PRIORITIES.index(
                        selected_task.priority
                    ) if selected_task.priority in TASK_PRIORITIES else 1,
                    key=f"task_priority_{selected_task.id}",
                )

                updated_status = st.selectbox(
                    "Task Status",
                    TASK_STATUSES,
                    index=TASK_STATUSES.index(
                        selected_task.status
                    ) if selected_task.status in TASK_STATUSES else 0,
                    key=f"task_status_{selected_task.id}",
                )

                update_submitted = st.form_submit_button(
                    "Save Changes",
                    width="stretch",
                )

            if update_submitted:

                try:

                    updated_event_id = event_options.get(
                        updated_event
                    )

                    updated = update_task(
                        task_id=selected_task.id,
                        wedding_id=wedding_id,
                        task_name=updated_name,
                        deadline=updated_deadline,
                        status=updated_status,
                        priority=updated_priority,
                        event_id=updated_event_id,
                    )

                    if updated:

                        st.session_state["task_success_message"] = (
                            "Task updated successfully!"
                        )

                        st.rerun()

                    else:
                        st.error("Task could not be found.")

                except ValueError as error:
                    st.warning(str(error))

                except Exception as error:
                    st.error(f"Unable to update task: {error}")

            st.divider()

            st.markdown("#### Delete Task")

            if st.button(
                "Delete Selected Task",
                type="secondary",
                width="stretch",
            ):

                try:

                    deleted = delete_task(
                        selected_task.id,
                        wedding_id,
                    )

                    if deleted:

                        st.session_state["task_success_message"] = (
                            "Task deleted successfully!"
                        )

                        st.rerun()

                    else:
                        st.error("Task could not be found.")

                except Exception as error:
                    st.error(f"Unable to delete task: {error}")


def render_tasks(user):
    render_tasks_module(user)
