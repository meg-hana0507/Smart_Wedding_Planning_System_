
import streamlit as st
import pandas as pd
from datetime import date

from services.expense_service import (
    get_budget_categories,
    get_budget_category_by_id,
    add_budget_category,
    update_budget_category,
    delete_budget_category,
    get_expenses,
    get_expense_by_id,
    add_expense,
    update_expense,
    delete_expense,
    get_budget_summary,
)

from modules.wedding_profile import get_wedding_profile


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def show_success_message():
    message = st.session_state.pop("expense_success_message", None)

    if message:
        st.success(message)


def format_currency(amount):
    return f"₹{amount:,.2f}"


def save_success(message):
    st.session_state["expense_success_message"] = message
    st.rerun()


# ============================================================
# MAIN EXPENSE MANAGEMENT PAGE
# ============================================================

def render_expenses_module(user):

    st.title("💰 Expense Management")
    st.write(
        "Manage your wedding budget, organize expenses, "
        "and keep track of your spending."
    )

    show_success_message()

    profile = get_wedding_profile(user["id"])

    if not profile:
        st.warning("Please create your Wedding Profile first.")
        return

    wedding_id = profile.id

    categories = get_budget_categories(wedding_id)
    expenses = get_expenses(wedding_id)
    summary = get_budget_summary(wedding_id)

    # --------------------------------------------------------
    # BUDGET OVERVIEW
    # --------------------------------------------------------

    st.subheader("Budget Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Budget",
        format_currency(summary["total_budget"])
    )

    col2.metric(
        "Total Spent",
        format_currency(summary["total_spent"])
    )

    col3.metric(
        "Remaining Budget",
        format_currency(summary["remaining_budget"])
    )

    st.progress(
        min(
            summary["total_spent"] / summary["total_budget"],
            1.0
        ) if summary["total_budget"] > 0 else 0.0
    )

    st.caption(
        f"Budget Categories: {summary['total_categories']} | "
        f"Total Expenses: {summary['total_expenses']}"
    )

    st.divider()

    # --------------------------------------------------------
    # CATEGORY SPENDING OVERVIEW
    # --------------------------------------------------------

    st.subheader("Category-wise Budget")

    if categories:

        category_rows = []

        for category in categories:

            spent = sum(
                expense.amount
                for expense in expenses
                if expense.category_id == category.id
            )

            category_rows.append({
                "Category": category.category_name,
                "Allocated Budget": format_currency(
                    category.allocated_amount
                ),
                "Amount Spent": format_currency(spent),
                "Remaining": format_currency(
                    category.allocated_amount - spent
                ),
            })

        st.dataframe(
            pd.DataFrame(category_rows),
            width="stretch",
            hide_index=True
        )

    else:
        st.info(
            "No budget categories available. "
            "Create your first category below."
        )

    st.divider()

    # --------------------------------------------------------
    # MANAGEMENT TABS
    # --------------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Add Category",
        "Manage Categories",
        "Add Expense",
        "Manage Expenses",
    ])

    # ========================================================
    # TAB 1 - ADD BUDGET CATEGORY
    # ========================================================

    with tab1:

        st.subheader("Create Budget Category")
        st.write("Set an amount for each wedding expense category.")

        with st.form("add_budget_category_form"):

            category_name = st.text_input(
                "Category Name",
                placeholder="Example: Catering"
            )

            allocated_amount = st.number_input(
                "Allocated Budget (₹)",
                min_value=0.0,
                step=1000.0,
                format="%.2f"
            )

            submitted = st.form_submit_button(
                "Add Category",
                width="stretch"
            )

            if submitted:

                try:

                    add_budget_category(
                        wedding_id,
                        category_name,
                        allocated_amount
                    )

                    save_success("Budget category added successfully!")

                except ValueError as error:
                    st.error(str(error))

                except Exception as error:
                    st.error(f"Unable to add category: {error}")

    # ========================================================
    # TAB 2 - MANAGE BUDGET CATEGORIES
    # ========================================================

    with tab2:

        st.subheader("Manage Budget Categories")

        if not categories:

            st.info("No budget categories to manage.")

        else:

            category_options = {
                f"{category.category_name} (ID: {category.id})":
                    category.id
                for category in categories
            }

            selected_category_label = st.selectbox(
                "Select Category",
                list(category_options.keys()),
                key="manage_category_select"
            )

            selected_category_id = category_options[
                selected_category_label
            ]

            selected_category = get_budget_category_by_id(
                selected_category_id,
                wedding_id
            )

            if selected_category:

                with st.form("edit_budget_category_form"):

                    new_category_name = st.text_input(
                        "Category Name",
                        value=selected_category.category_name
                    )

                    new_allocated_amount = st.number_input(
                        "Allocated Budget (₹)",
                        min_value=0.0,
                        value=float(selected_category.allocated_amount),
                        step=1000.0,
                        format="%.2f"
                    )

                    update_category = st.form_submit_button(
                        "Save Changes",
                        width="stretch"
                    )

                    if update_category:

                        try:

                            update_budget_category(
                                selected_category_id,
                                wedding_id,
                                new_category_name,
                                new_allocated_amount
                            )

                            save_success(
                                "Budget category updated successfully!"
                            )

                        except ValueError as error:
                            st.error(str(error))

                        except Exception as error:
                            st.error(f"Unable to update category: {error}")

                st.divider()

                st.markdown("**Delete Budget Category**")

                st.warning(
                    "A category cannot be deleted while expenses "
                    "are linked to it."
                )

                if st.button(
                    "Delete Selected Category",
                    key="delete_budget_category",
                    type="secondary"
                ):

                    try:

                        delete_budget_category(
                            selected_category_id,
                            wedding_id
                        )

                        save_success(
                            "Budget category deleted successfully!"
                        )

                    except ValueError as error:
                        st.error(str(error))

                    except Exception as error:
                        st.error(f"Unable to delete category: {error}")

    # ========================================================
    # TAB 3 - ADD EXPENSE
    # ========================================================

    with tab3:

        st.subheader("Add New Expense")

        if not categories:

            st.warning(
                "Please create a budget category before adding expenses."
            )

        else:

            category_options = {
                f"{category.category_name}":
                    category.id
                for category in categories
            }

            with st.form("add_expense_form"):

                selected_category = st.selectbox(
                    "Expense Category",
                    list(category_options.keys())
                )

                description = st.text_input(
                    "Expense Description",
                    placeholder="Example: Wedding stage decoration"
                )

                amount = st.number_input(
                    "Expense Amount (₹)",
                    min_value=0.0,
                    step=500.0,
                    format="%.2f"
                )

                expense_date = st.date_input(
                    "Expense Date",
                    value=date.today()
                )

                submitted = st.form_submit_button(
                    "Add Expense",
                    width="stretch"
                )

                if submitted:

                    try:

                        add_expense(
                            wedding_id,
                            category_options[selected_category],
                            description,
                            amount,
                            expense_date
                        )

                        save_success("Expense added successfully!")

                    except ValueError as error:
                        st.error(str(error))

                    except Exception as error:
                        st.error(f"Unable to add expense: {error}")

    # ========================================================
    # TAB 4 - VIEW, EDIT AND DELETE EXPENSES
    # ========================================================

    with tab4:

        st.subheader("All Wedding Expenses")

        if not expenses:

            st.info("No expenses have been added yet.")

        else:

            category_names = {
                category.id: category.category_name
                for category in categories
            }

            expense_rows = []

            for expense in expenses:

                expense_rows.append({
                    "ID": expense.id,
                    "Category": category_names.get(
                        expense.category_id,
                        "Unknown"
                    ),
                    "Description": expense.description or "-",
                    "Amount": format_currency(expense.amount),
                    "Date": (
                        expense.expense_date.strftime("%d-%m-%Y")
                        if expense.expense_date else "-"
                    ),
                })

            st.dataframe(
                pd.DataFrame(expense_rows),
                width="stretch",
                hide_index=True
            )

            st.divider()

            expense_options = {
                f"ID {expense.id} - "
                f"{expense.description or 'Expense'} "
                f"({format_currency(expense.amount)})":
                    expense.id
                for expense in expenses
            }

            selected_expense_label = st.selectbox(
                "Select Expense to Manage",
                list(expense_options.keys())
            )

            selected_expense_id = expense_options[
                selected_expense_label
            ]

            selected_expense = get_expense_by_id(
                selected_expense_id,
                wedding_id
            )

            if selected_expense:

                st.markdown("**Edit Expense Details**")

                category_options = {
                    category.category_name: category.id
                    for category in categories
                }

                current_category_name = category_names.get(
                    selected_expense.category_id
                )

                if current_category_name not in category_options:
                    st.error("The expense category could not be found.")
                    return

                with st.form("edit_expense_form"):

                    category_names_list = list(category_options.keys())

                    current_index = category_names_list.index(
                        current_category_name
                    )

                    new_category_name = st.selectbox(
                        "Category",
                        category_names_list,
                        index=current_index
                    )

                    new_description = st.text_input(
                        "Description",
                        value=selected_expense.description or ""
                    )

                    new_amount = st.number_input(
                        "Amount (₹)",
                        min_value=0.0,
                        value=float(selected_expense.amount),
                        step=500.0,
                        format="%.2f"
                    )

                    new_expense_date = st.date_input(
                        "Expense Date",
                        value=selected_expense.expense_date or date.today()
                    )

                    update_expense_button = st.form_submit_button(
                        "Save Expense Changes",
                        width="stretch"
                    )

                    if update_expense_button:

                        try:

                            update_expense(
                                selected_expense_id,
                                wedding_id,
                                category_options[new_category_name],
                                new_description,
                                new_amount,
                                new_expense_date
                            )

                            save_success("Expense updated successfully!")

                        except ValueError as error:
                            st.error(str(error))

                        except Exception as error:
                            st.error(f"Unable to update expense: {error}")

                st.divider()

                st.markdown("**Delete Expense**")

                if st.button(
                    "Delete Selected Expense",
                    key="delete_selected_expense",
                    type="secondary"
                ):

                    try:

                        delete_expense(
                            selected_expense_id,
                            wedding_id
                        )

                        save_success("Expense deleted successfully!")

                    except ValueError as error:
                        st.error(str(error))

                    except Exception as error:
                        st.error(f"Unable to delete expense: {error}")


# Alternative function name
def render_expenses(user):
    render_expenses_module(user)
