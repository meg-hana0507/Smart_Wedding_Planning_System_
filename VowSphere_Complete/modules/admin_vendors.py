
import streamlit as st

from services.vendor_service import (
    VENDOR_CATEGORIES,
    get_vendors,
    get_vendor_by_id,
    add_vendor,
    update_vendor,
    delete_vendor,
)


def render_admin_vendors():

    st.title("Vendor Management")
    st.caption("Add, view, update and manage vendors available on VowSphere.")

    tab_add, tab_view, tab_edit, tab_delete = st.tabs(
        ["Add Vendor", "All Vendors", "Edit Vendor", "Delete Vendor"]
    )

    # ADD VENDOR
    with tab_add:
        st.subheader("Register a Vendor")

        with st.form("admin_add_vendor_form"):
            name = st.text_input("Vendor Name")
            category = st.selectbox("Category", VENDOR_CATEGORIES)
            contact = st.text_input("Contact Number")
            location = st.text_input("Location")
            price = st.number_input("Starting Price (₹)", min_value=0.0, step=500.0)
            rating = st.number_input("Rating", min_value=0.0, max_value=5.0, step=0.1)

            submitted = st.form_submit_button("Add Vendor", use_container_width=True)

            if submitted:
                try:
                    add_vendor(name, category, contact, price, rating, location)
                    st.success("Vendor added successfully!")
                    st.rerun()
                except Exception as error:
                    st.error(str(error))

    # VIEW VENDORS
    with tab_view:
        st.subheader("Registered Vendors")

        vendors = get_vendors()

        if vendors:
            st.dataframe(
                [
                    {
                        "ID": v.id,
                        "Vendor Name": v.name,
                        "Category": v.category,
                        "Contact": v.contact,
                        "Location": v.location,
                        "Price (₹)": v.price,
                        "Rating": v.rating,
                    }
                    for v in vendors
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No vendors have been registered yet.")

    # EDIT VENDOR
    with tab_edit:
        st.subheader("Update Vendor Details")

        vendors = get_vendors()

        if vendors:
            selected = st.selectbox(
                "Select Vendor",
                vendors,
                format_func=lambda v: f"{v.name} (ID: {v.id})",
                key="admin_edit_vendor",
            )

            vendor = get_vendor_by_id(selected.id)

            if vendor:
                with st.form("admin_edit_vendor_form"):
                    name = st.text_input("Vendor Name", value=vendor.name)
                    category_index = (
                        VENDOR_CATEGORIES.index(vendor.category)
                        if vendor.category in VENDOR_CATEGORIES else 0
                    )
                    category = st.selectbox(
                        "Category",
                        VENDOR_CATEGORIES,
                        index=category_index,
                    )
                    contact = st.text_input("Contact Number", value=vendor.contact or "")
                    location = st.text_input("Location", value=vendor.location or "")
                    price = st.number_input(
                        "Starting Price (₹)",
                        min_value=0.0,
                        value=float(vendor.price or 0),
                        step=500.0,
                    )
                    rating = st.number_input(
                        "Rating",
                        min_value=0.0,
                        max_value=5.0,
                        value=float(vendor.rating or 0),
                        step=0.1,
                    )

                    submitted = st.form_submit_button(
                        "Save Changes",
                        use_container_width=True,
                    )

                    if submitted:
                        try:
                            update_vendor(
                                vendor.id,
                                name,
                                category,
                                contact,
                                price,
                                rating,
                                location,
                            )
                            st.success("Vendor details updated!")
                            st.rerun()
                        except Exception as error:
                            st.error(str(error))
        else:
            st.info("No vendors are available to edit.")

    # DELETE VENDOR
    with tab_delete:
        st.subheader("Remove a Vendor")

        vendors = get_vendors()

        if vendors:
            selected = st.selectbox(
                "Select Vendor to Delete",
                vendors,
                format_func=lambda v: f"{v.name} (ID: {v.id})",
                key="admin_delete_vendor",
            )

            st.warning(
                "A vendor with existing booking records cannot be deleted."
            )

            if st.button("Delete Selected Vendor", type="primary"):
                try:
                    delete_vendor(selected.id)
                    st.success("Vendor deleted successfully!")
                    st.rerun()
                except Exception as error:
                    st.error(str(error))
        else:
            st.info("No vendors are available to delete.")
