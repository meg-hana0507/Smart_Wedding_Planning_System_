
import streamlit as st
import pandas as pd
from datetime import date

from services.vendor_service import (
    VENDOR_CATEGORIES,
    BOOKING_STATUSES,
    get_vendors,
    get_vendor_by_id,
    add_vendor,
    update_vendor,
    delete_vendor,
    get_vendor_bookings,
    add_vendor_booking,
    update_vendor_booking,
    delete_vendor_booking,
)

from modules.wedding_profile import get_wedding_profile


def render_vendors_module(user):

    st.title("🤝 Vendor Management")
    st.write("Find, compare and manage wedding service providers and bookings.")

    # --------------------------------------------------------
    # WEDDING PROFILE
    # --------------------------------------------------------

    profile = get_wedding_profile(user["id"])

    if not profile:
        st.warning("Please complete your Wedding Profile first.")
        return

    wedding_id = profile.id

    # --------------------------------------------------------
    # SUCCESS MESSAGE
    # --------------------------------------------------------

    if st.session_state.get("vendor_success_message"):
        st.success(st.session_state.vendor_success_message)
        del st.session_state.vendor_success_message

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    vendors = get_vendors()
    bookings = get_vendor_bookings(wedding_id)

    total_vendors = len(vendors)
    total_bookings = len(bookings)
    confirmed_bookings = sum(
        1 for booking in bookings
        if booking.booking_status == "Confirmed"
    )
    pending_bookings = sum(
        1 for booking in bookings
        if booking.booking_status == "Pending"
    )

    # --------------------------------------------------------
    # SUMMARY METRICS
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Vendors", total_vendors)
    col2.metric("My Bookings", total_bookings)
    col3.metric("Confirmed", confirmed_bookings)
    col4.metric("Pending", pending_bookings)

    st.divider()

    # --------------------------------------------------------
    # TABS
    # --------------------------------------------------------

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Add Vendor",
        "All Vendors",
        "Manage Vendors",
        "Bookings",
        "Compare Vendors",
    ])

    # ========================================================
    # TAB 1: ADD VENDOR
    # ========================================================

    with tab1:

        st.subheader("Register a New Vendor")

        with st.form("add_vendor_form"):

            name = st.text_input("Vendor Name")

            category = st.selectbox(
                "Vendor Category",
                VENDOR_CATEGORIES,
            )

            contact = st.text_input("Contact Number")

            location = st.text_input("Location")

            col1, col2 = st.columns(2)

            with col1:
                price = st.number_input(
                    "Service Price (₹)",
                    min_value=0.0,
                    value=0.0,
                    step=500.0,
                )

            with col2:
                rating = st.number_input(
                    "Rating",
                    min_value=0.0,
                    max_value=5.0,
                    value=0.0,
                    step=0.5,
                )

            submitted = st.form_submit_button(
                "Add Vendor",
                width="stretch",
            )

            if submitted:

                try:
                    add_vendor(
                        name=name,
                        category=category,
                        contact=contact,
                        price=price,
                        rating=rating,
                        location=location,
                    )

                    st.session_state.vendor_success_message = (
                        "Vendor added successfully!"
                    )
                    st.rerun()

                except ValueError as e:
                    st.warning(str(e))

                except Exception as e:
                    st.error(f"Unable to add vendor: {e}")

    # ========================================================
    # TAB 2: ALL VENDORS
    # ========================================================

    with tab2:

        st.subheader("Available Wedding Vendors")

        search = st.text_input(
            "Search by vendor name or location",
            key="vendor_search",
        )

        selected_category = st.selectbox(
            "Filter by Category",
            ["All"] + VENDOR_CATEGORIES,
            key="vendor_category_filter",
        )

        filtered_vendors = get_vendors(
            search=search,
            category=selected_category,
        )

        if filtered_vendors:

            vendor_data = []

            for vendor in filtered_vendors:
                vendor_data.append({
                    "ID": vendor.id,
                    "Vendor Name": vendor.name,
                    "Category": vendor.category,
                    "Contact": vendor.contact or "-",
                    "Price (₹)": vendor.price,
                    "Rating": vendor.rating,
                    "Location": vendor.location or "-",
                })

            st.dataframe(
                pd.DataFrame(vendor_data),
                hide_index=True,
                width="stretch",
            )

            st.caption(
                f"Showing {len(filtered_vendors)} vendor(s)."
            )

        else:
            st.info("No vendors found. Try another search or add a vendor.")

    # ========================================================
    # TAB 3: MANAGE VENDORS
    # ========================================================

    with tab3:

        st.subheader("Edit or Delete Vendors")

        if not vendors:

            st.info("No vendors available to manage.")

        else:

            vendor_labels = {
                f"{vendor.name} (ID: {vendor.id})": vendor.id
                for vendor in vendors
            }

            selected_label = st.selectbox(
                "Select Vendor",
                list(vendor_labels.keys()),
                key="manage_vendor_select",
            )

            selected_vendor_id = vendor_labels[selected_label]
            selected_vendor = get_vendor_by_id(selected_vendor_id)

            if selected_vendor:

                with st.form("edit_vendor_form"):

                    st.markdown("**Update Vendor Details**")

                    edit_name = st.text_input(
                        "Vendor Name",
                        value=selected_vendor.name,
                    )

                    category_index = (
                        VENDOR_CATEGORIES.index(selected_vendor.category)
                        if selected_vendor.category in VENDOR_CATEGORIES
                        else 0
                    )

                    edit_category = st.selectbox(
                        "Category",
                        VENDOR_CATEGORIES,
                        index=category_index,
                    )

                    edit_contact = st.text_input(
                        "Contact Number",
                        value=selected_vendor.contact or "",
                    )

                    edit_location = st.text_input(
                        "Location",
                        value=selected_vendor.location or "",
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        edit_price = st.number_input(
                            "Price (₹)",
                            min_value=0.0,
                            value=float(selected_vendor.price),
                            step=500.0,
                        )

                    with col2:
                        edit_rating = st.number_input(
                            "Rating",
                            min_value=0.0,
                            max_value=5.0,
                            value=float(selected_vendor.rating or 0),
                            step=0.5,
                        )

                    save_vendor = st.form_submit_button(
                        "Save Changes",
                        width="stretch",
                    )

                    if save_vendor:

                        try:
                            update_vendor(
                                vendor_id=selected_vendor_id,
                                name=edit_name,
                                category=edit_category,
                                contact=edit_contact,
                                price=edit_price,
                                rating=edit_rating,
                                location=edit_location,
                            )

                            st.session_state.vendor_success_message = (
                                "Vendor details updated successfully!"
                            )
                            st.rerun()

                        except ValueError as e:
                            st.warning(str(e))

                        except Exception as e:
                            st.error(f"Unable to update vendor: {e}")

                st.divider()

                st.markdown("**Delete Vendor**")

                st.warning(
                    "Vendors with existing booking records cannot be deleted."
                )

                confirm_delete = st.checkbox(
                    f"I want to delete {selected_vendor.name}",
                    key="confirm_vendor_delete",
                )

                if st.button(
                    "Delete Vendor",
                    disabled=not confirm_delete,
                    width="stretch",
                ):

                    try:
                        delete_vendor(selected_vendor_id)

                        st.session_state.vendor_success_message = (
                            "Vendor deleted successfully!"
                        )
                        st.rerun()

                    except ValueError as e:
                        st.error(str(e))

                    except Exception as e:
                        st.error(f"Unable to delete vendor: {e}")

    # ========================================================
    # TAB 4: VENDOR BOOKINGS
    # ========================================================

    with tab4:

        st.subheader("Book a Vendor")

        if not vendors:

            st.info("Add vendors before creating bookings.")

        else:

            with st.form("add_vendor_booking_form"):

                booking_vendor_labels = {
                    f"{vendor.name} - {vendor.category} (ID: {vendor.id})":
                    vendor.id
                    for vendor in vendors
                }

                selected_booking_vendor = st.selectbox(
                    "Select Vendor",
                    list(booking_vendor_labels.keys()),
                )

                selected_vendor_id = booking_vendor_labels[
                    selected_booking_vendor
                ]

                selected_booking_vendor_data = get_vendor_by_id(
                    selected_vendor_id
                )

                default_price = (
                    float(selected_booking_vendor_data.price)
                    if selected_booking_vendor_data else 0.0
                )

                agreed_price = st.number_input(
                    "Agreed Price (₹)",
                    min_value=0.0,
                    value=default_price,
                    step=500.0,
                )

                booking_status = st.selectbox(
                    "Booking Status",
                    BOOKING_STATUSES,
                )

                booking_date = st.date_input(
                    "Booking Date",
                    value=date.today(),
                )

                create_booking = st.form_submit_button(
                    "Create Booking",
                    width="stretch",
                )

                if create_booking:

                    try:
                        add_vendor_booking(
                            wedding_id=wedding_id,
                            vendor_id=selected_vendor_id,
                            booking_status=booking_status,
                            agreed_price=agreed_price,
                            booking_date=booking_date,
                        )

                        st.session_state.vendor_success_message = (
                            "Vendor booking created successfully!"
                        )
                        st.rerun()

                    except ValueError as e:
                        st.warning(str(e))

                    except Exception as e:
                        st.error(f"Unable to create booking: {e}")

        st.divider()

        st.subheader("My Vendor Bookings")

        bookings = get_vendor_bookings(wedding_id)

        if bookings:

            booking_labels = {}

            for booking in bookings:

                booking_vendor = get_vendor_by_id(booking.vendor_id)

                vendor_name = (
                    booking_vendor.name
                    if booking_vendor else "Unknown Vendor"
                )

                booking_labels[
                    f"{vendor_name} - {booking.booking_status} "
                    f"(Booking ID: {booking.id})"
                ] = booking.id

            booking_data = []

            for booking in bookings:

                booking_vendor = get_vendor_by_id(booking.vendor_id)

                booking_data.append({
                    "Booking ID": booking.id,
                    "Vendor": (
                        booking_vendor.name
                        if booking_vendor else "Unknown Vendor"
                    ),
                    "Status": booking.booking_status,
                    "Agreed Price (₹)": booking.agreed_price,
                    "Booking Date": (
                        booking.booking_date.strftime("%d-%m-%Y")
                        if booking.booking_date else "-"
                    ),
                })

            st.dataframe(
                pd.DataFrame(booking_data),
                hide_index=True,
                width="stretch",
            )

            st.markdown("**Update or Remove a Booking**")

            selected_booking_label = st.selectbox(
                "Select Booking",
                list(booking_labels.keys()),
            )

            selected_booking_id = booking_labels[
                selected_booking_label
            ]

            selected_booking = next(
                (
                    booking for booking in bookings
                    if booking.id == selected_booking_id
                ),
                None,
            )

            if selected_booking:

                status_index = (
                    BOOKING_STATUSES.index(
                        selected_booking.booking_status
                    )
                    if selected_booking.booking_status in BOOKING_STATUSES
                    else 0
                )

                with st.form("edit_vendor_booking_form"):

                    edit_booking_status = st.selectbox(
                        "Booking Status",
                        BOOKING_STATUSES,
                        index=status_index,
                    )

                    edit_agreed_price = st.number_input(
                        "Agreed Price (₹)",
                        min_value=0.0,
                        value=float(selected_booking.agreed_price),
                        step=500.0,
                    )

                    edit_booking_date = st.date_input(
                        "Booking Date",
                        value=selected_booking.booking_date or date.today(),
                    )

                    update_booking_button = st.form_submit_button(
                        "Update Booking",
                        width="stretch",
                    )

                    if update_booking_button:

                        try:
                            update_vendor_booking(
                                booking_id=selected_booking_id,
                                wedding_id=wedding_id,
                                booking_status=edit_booking_status,
                                agreed_price=edit_agreed_price,
                                booking_date=edit_booking_date,
                            )

                            st.session_state.vendor_success_message = (
                                "Booking updated successfully!"
                            )
                            st.rerun()

                        except ValueError as e:
                            st.warning(str(e))

                        except Exception as e:
                            st.error(f"Unable to update booking: {e}")

                if st.button(
                    "Delete Selected Booking",
                    width="stretch",
                ):

                    try:
                        delete_vendor_booking(
                            booking_id=selected_booking_id,
                            wedding_id=wedding_id,
                        )

                        st.session_state.vendor_success_message = (
                            "Booking deleted successfully!"
                        )
                        st.rerun()

                    except Exception as e:
                        st.error(f"Unable to delete booking: {e}")

        else:
            st.info("You haven't booked any vendors yet.")

    # ========================================================
    # TAB 5: COMPARE VENDORS
    # ========================================================

    with tab5:

        st.subheader("Compare Vendors")

        comparison_category = st.selectbox(
            "Choose a Category to Compare",
            ["All"] + VENDOR_CATEGORIES,
            key="compare_vendor_category",
        )

        comparison_vendors = get_vendors(
            category=comparison_category,
        )

        if comparison_vendors:

            comparison_data = []

            for vendor in comparison_vendors:

                comparison_data.append({
                    "Vendor": vendor.name,
                    "Category": vendor.category,
                    "Price (₹)": vendor.price,
                    "Rating": vendor.rating,
                    "Location": vendor.location or "-",
                    "Contact": vendor.contact or "-",
                })

            comparison_df = pd.DataFrame(comparison_data)

            comparison_df = comparison_df.sort_values(
                by=["Price (₹)", "Rating"],
                ascending=[True, False],
            )

            st.dataframe(
                comparison_df,
                hide_index=True,
                width="stretch",
            )

            cheapest_vendor = min(
                comparison_vendors,
                key=lambda vendor: vendor.price,
            )

            st.success(
                f"Lowest listed price: {cheapest_vendor.name} "
                f"— ₹{cheapest_vendor.price:,.2f}"
            )

            st.caption(
                "Compare prices and ratings before choosing a vendor. "
                "The lowest price is not necessarily the best choice."
            )

        else:
            st.info("No vendors available for comparison.")


def render_vendors(user):
    render_vendors_module(user)
