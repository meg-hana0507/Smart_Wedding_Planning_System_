
import streamlit as st
from datetime import date
from html import escape

from database.database import SessionLocal
from database.models import Venue, Vendor, VendorBooking, WeddingProfile


def render_venue_vendors():

    st.markdown("""
        <div class="venue-hero">
            <div class="venue-hero-label">FIND YOUR PERFECT PLACE</div>
            <h1>Venue &amp; Vendor Management</h1>
            <p>Discover, organize, and manage wedding venues, service providers, and bookings.</p>
        </div>
    """, unsafe_allow_html=True)

    db = SessionLocal()

    try:
        venues_tab, vendors_tab, bookings_tab = st.tabs([
            "🏛️ Venues",
            "🤝 Vendors",
            "📋 Vendor Bookings"
        ])

        # ==================================================
        # VENUE MANAGEMENT
        # ==================================================

        with venues_tab:

            st.subheader("Venue Directory")

            venues = db.query(Venue).order_by(Venue.name).all()

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Venues", len(venues))

            with col2:
                st.metric(
                    "Average Capacity",
                    round(sum(v.capacity or 0 for v in venues) / len(venues))
                    if venues else 0
                )

            with col3:
                st.metric(
                    "Average Price",
                    f"₹{sum(v.price or 0 for v in venues) / len(venues):,.0f}"
                    if venues else "₹0"
                )

            st.divider()

            with st.expander("➕ Add New Venue", expanded=not venues):

                with st.form("add_venue_form", clear_on_submit=True):

                    name = st.text_input("Venue Name *")
                    location = st.text_input("Location *")

                    col1, col2 = st.columns(2)

                    with col1:
                        capacity = st.number_input(
                            "Guest Capacity",
                            min_value=0,
                            step=50
                        )

                        price = st.number_input(
                            "Venue Price (₹)",
                            min_value=0.0,
                            step=10000.0
                        )

                    with col2:
                        contact = st.text_input("Contact Number")

                    description = st.text_area("Description")

                    submitted = st.form_submit_button(
                        "Save Venue",
                        type="primary",
                        use_container_width=True
                    )

                    if submitted:

                        if not name.strip() or not location.strip():
                            st.error("Venue name and location are required.")
                        else:
                            try:
                                venue = Venue(
                                    name=name.strip(),
                                    location=location.strip(),
                                    capacity=int(capacity),
                                    price=price,
                                    contact=contact.strip(),
                                    description=description.strip()
                                )

                                db.add(venue)
                                db.commit()
                                st.success("Venue added successfully!")
                                st.rerun()

                            except Exception as error:
                                db.rollback()
                                st.error(f"Unable to add venue: {error}")

            st.subheader("All Venues")

            if not venues:
                st.info("No venues added yet.")
            else:
                for venue in venues:

                    with st.expander(
                        f"🏛️ {venue.name} — {venue.location}"
                    ):

                        st.write(f"**Capacity:** {venue.capacity or 0}")
                        st.write(f"**Price:** ₹{venue.price or 0:,.2f}")
                        st.write(f"**Contact:** {venue.contact or 'Not provided'}")
                        st.write(f"**Description:** {venue.description or 'No description'}")

                        with st.form(f"edit_venue_{venue.id}"):

                            st.markdown("**Edit venue details**")

                            edit_name = st.text_input(
                                "Venue Name",
                                value=venue.name or "",
                                key=f"venue_name_{venue.id}"
                            )

                            edit_location = st.text_input(
                                "Location",
                                value=venue.location or "",
                                key=f"venue_location_{venue.id}"
                            )

                            edit_capacity = st.number_input(
                                "Capacity",
                                min_value=0,
                                value=int(venue.capacity or 0),
                                key=f"venue_capacity_{venue.id}"
                            )

                            edit_price = st.number_input(
                                "Price (₹)",
                                min_value=0.0,
                                value=float(venue.price or 0),
                                key=f"venue_price_{venue.id}"
                            )

                            edit_contact = st.text_input(
                                "Contact",
                                value=venue.contact or "",
                                key=f"venue_contact_{venue.id}"
                            )

                            edit_description = st.text_area(
                                "Description",
                                value=venue.description or "",
                                key=f"venue_description_{venue.id}"
                            )

                            update = st.form_submit_button("Update Venue")

                            if update:

                                if not edit_name.strip() or not edit_location.strip():
                                    st.error("Venue name and location are required.")
                                else:
                                    try:
                                        venue.name = edit_name.strip()
                                        venue.location = edit_location.strip()
                                        venue.capacity = int(edit_capacity)
                                        venue.price = edit_price
                                        venue.contact = edit_contact.strip()
                                        venue.description = edit_description.strip()

                                        db.commit()
                                        st.success("Venue updated successfully!")
                                        st.rerun()

                                    except Exception as error:
                                        db.rollback()
                                        st.error(f"Update failed: {error}")

                        if st.button(
                            "🗑️ Delete Venue",
                            key=f"delete_venue_{venue.id}"
                        ):
                            try:
                                db.delete(venue)
                                db.commit()
                                st.success("Venue deleted.")
                                st.rerun()

                            except Exception as error:
                                db.rollback()
                                st.error(f"Unable to delete venue: {error}")

        # ==================================================
        # VENDOR MANAGEMENT
        # ==================================================

        with vendors_tab:

            st.subheader("Vendor Directory")

            vendors = db.query(Vendor).order_by(Vendor.name).all()

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Vendors", len(vendors))

            with col2:
                categories = {
                    vendor.category for vendor in vendors
                    if vendor.category
                }
                st.metric("Vendor Categories", len(categories))

            st.divider()

            with st.expander("➕ Add New Vendor", expanded=not vendors):

                with st.form("add_vendor_form", clear_on_submit=True):

                    vendor_name = st.text_input("Vendor Name *")

                    vendor_category = st.selectbox(
                        "Category",
                        [
                            "Photography",
                            "Videography",
                            "Catering",
                            "Decoration",
                            "Makeup Artist",
                            "Music & Entertainment",
                            "Transportation",
                            "Wedding Planning",
                            "Other"
                        ]
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        vendor_contact = st.text_input("Contact Number")
                        vendor_location = st.text_input("Location")

                    with col2:
                        vendor_price = st.number_input(
                            "Service Price (₹)",
                            min_value=0.0,
                            step=1000.0
                        )

                        vendor_rating = st.number_input(
                            "Rating (0–5)",
                            min_value=0.0,
                            max_value=5.0,
                            step=0.5
                        )

                    submitted = st.form_submit_button(
                        "Save Vendor",
                        type="primary",
                        use_container_width=True
                    )

                    if submitted:

                        if not vendor_name.strip():
                            st.error("Vendor name is required.")
                        else:
                            try:
                                vendor = Vendor(
                                    name=vendor_name.strip(),
                                    category=vendor_category,
                                    contact=vendor_contact.strip(),
                                    location=vendor_location.strip(),
                                    price=vendor_price,
                                    rating=vendor_rating
                                )

                                db.add(vendor)
                                db.commit()
                                st.success("Vendor added successfully!")
                                st.rerun()

                            except Exception as error:
                                db.rollback()
                                st.error(f"Unable to add vendor: {error}")

            st.subheader("All Vendors")

            if not vendors:
                st.info("No vendors added yet.")
            else:
                for vendor in vendors:

                    with st.expander(
                        f"🤝 {vendor.name} — {vendor.category or 'Other'}"
                    ):

                        st.write(f"**Contact:** {vendor.contact or 'Not provided'}")
                        st.write(f"**Location:** {vendor.location or 'Not provided'}")
                        st.write(f"**Price:** ₹{vendor.price or 0:,.2f}")
                        st.write(f"**Rating:** {vendor.rating or 0}/5")

                        with st.form(f"edit_vendor_{vendor.id}"):

                            edit_vendor_name = st.text_input(
                                "Vendor Name",
                                value=vendor.name or "",
                                key=f"vendor_name_{vendor.id}"
                            )

                            edit_category = st.text_input(
                                "Category",
                                value=vendor.category or "",
                                key=f"vendor_category_{vendor.id}"
                            )

                            edit_contact = st.text_input(
                                "Contact",
                                value=vendor.contact or "",
                                key=f"vendor_contact_{vendor.id}"
                            )

                            edit_location = st.text_input(
                                "Location",
                                value=vendor.location or "",
                                key=f"vendor_location_{vendor.id}"
                            )

                            edit_price = st.number_input(
                                "Price (₹)",
                                min_value=0.0,
                                value=float(vendor.price or 0),
                                key=f"vendor_price_{vendor.id}"
                            )

                            edit_rating = st.number_input(
                                "Rating",
                                min_value=0.0,
                                max_value=5.0,
                                value=float(vendor.rating or 0),
                                step=0.5,
                                key=f"vendor_rating_{vendor.id}"
                            )

                            update = st.form_submit_button("Update Vendor")

                            if update:

                                if not edit_vendor_name.strip():
                                    st.error("Vendor name is required.")
                                else:
                                    try:
                                        vendor.name = edit_vendor_name.strip()
                                        vendor.category = edit_category.strip()
                                        vendor.contact = edit_contact.strip()
                                        vendor.location = edit_location.strip()
                                        vendor.price = edit_price
                                        vendor.rating = edit_rating

                                        db.commit()
                                        st.success("Vendor updated successfully!")
                                        st.rerun()

                                    except Exception as error:
                                        db.rollback()
                                        st.error(f"Update failed: {error}")

                        if st.button(
                            "🗑️ Delete Vendor",
                            key=f"delete_vendor_{vendor.id}"
                        ):
                            try:
                                db.delete(vendor)
                                db.commit()
                                st.success("Vendor deleted.")
                                st.rerun()

                            except Exception as error:
                                db.rollback()
                                st.error(
                                    "Unable to delete vendor. "
                                    "Check whether it has existing bookings. "
                                    f"Details: {error}"
                                )

        # ==================================================
        # VENDOR BOOKINGS
        # ==================================================

        with bookings_tab:

            st.subheader("Vendor Booking Management")

            profiles = (
                db.query(WeddingProfile)
                .order_by(WeddingProfile.id)
                .all()
            )

            vendors = db.query(Vendor).order_by(Vendor.name).all()

            if not profiles:
                st.warning("Create a Wedding Profile before booking vendors.")

            elif not vendors:
                st.warning("Add vendors before creating bookings.")

            else:

                profile_options = {
                    f"{p.bride_name} & {p.groom_name} (ID: {p.id})": p.id
                    for p in profiles
                }

                selected_profile_label = st.selectbox(
                    "Select Wedding Profile",
                    list(profile_options.keys()),
                    key="booking_profile_selection"
                )

                wedding_id = profile_options[selected_profile_label]

                vendor_options = {
                    f"{v.name} — {v.category or 'Other'} (ID: {v.id})": v.id
                    for v in vendors
                }

                with st.form("vendor_booking_form"):

                    selected_vendor_label = st.selectbox(
                        "Select Vendor",
                        list(vendor_options.keys())
                    )

                    agreed_price = st.number_input(
                        "Agreed Price (₹)",
                        min_value=0.0,
                        step=1000.0
                    )

                    booking_status = st.selectbox(
                        "Booking Status",
                        ["Pending", "Confirmed", "Cancelled", "Completed"]
                    )

                    booking_date = st.date_input(
                        "Booking Date",
                        value=date.today()
                    )

                    submitted = st.form_submit_button(
                        "Create Vendor Booking",
                        type="primary",
                        use_container_width=True
                    )

                    if submitted:

                        try:
                            booking = VendorBooking(
                                wedding_id=wedding_id,
                                vendor_id=vendor_options[selected_vendor_label],
                                agreed_price=agreed_price,
                                booking_status=booking_status,
                                booking_date=booking_date
                            )

                            db.add(booking)
                            db.commit()
                            st.success("Vendor booking created successfully!")
                            st.rerun()

                        except Exception as error:
                            db.rollback()
                            st.error(f"Booking failed: {error}")

                st.divider()
                st.subheader("Existing Bookings")

                bookings = (
                    db.query(VendorBooking)
                    .filter(VendorBooking.wedding_id == wedding_id)
                    .order_by(VendorBooking.id.desc())
                    .all()
                )

                if not bookings:
                    st.info("No vendor bookings for this wedding yet.")

                for booking in bookings:

                    vendor = db.query(Vendor).filter(
                        Vendor.id == booking.vendor_id
                    ).first()

                    vendor_name = vendor.name if vendor else "Unknown Vendor"

                    with st.expander(
                        f"{vendor_name} — {booking.booking_status}"
                    ):

                        st.write(f"**Agreed Price:** ₹{booking.agreed_price or 0:,.2f}")
                        st.write(f"**Booking Date:** {booking.booking_date or 'Not specified'}")

                        with st.form(f"update_booking_{booking.id}"):

                            new_status = st.selectbox(
                                "Update Status",
                                ["Pending", "Confirmed", "Cancelled", "Completed"],
                                index=(
                                    ["Pending", "Confirmed", "Cancelled", "Completed"]
                                    .index(booking.booking_status)
                                    if booking.booking_status in
                                    ["Pending", "Confirmed", "Cancelled", "Completed"]
                                    else 0
                                ),
                                key=f"booking_status_{booking.id}"
                            )

                            new_price = st.number_input(
                                "Agreed Price (₹)",
                                min_value=0.0,
                                value=float(booking.agreed_price or 0),
                                key=f"booking_price_{booking.id}"
                            )

                            update = st.form_submit_button("Update Booking")

                            if update:
                                try:
                                    booking.booking_status = new_status
                                    booking.agreed_price = new_price
                                    db.commit()
                                    st.success("Booking updated!")
                                    st.rerun()

                                except Exception as error:
                                    db.rollback()
                                    st.error(f"Unable to update booking: {error}")

    except Exception as error:
        st.error(f"Unable to load Venue & Vendors module: {error}")

    finally:
        db.close()
