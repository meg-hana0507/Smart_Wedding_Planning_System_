

import streamlit as st
import pandas as pd

from database.connection import SessionLocal
from database.models import Venue


# ============================================================
# PAGE CONFIGURATION
# ============================================================

def configure_venue_page():
    st.title("🏛️ Venue Management")
    st.write("Find, manage and organize wedding venues in one place.")

    st.divider()


# ============================================================
# DATABASE HELPER
# ============================================================

def get_all_venues():
    """Fetch all venues from the database."""

    db = SessionLocal()

    try:
        return db.query(Venue).order_by(Venue.id.desc()).all()

    except Exception as e:
        st.error(f"Unable to fetch venues: {e}")
        return []

    finally:
        db.close()


def get_venue_by_id(venue_id):
    """Fetch one venue using its ID."""

    db = SessionLocal()

    try:
        return db.query(Venue).filter(
            Venue.id == venue_id
        ).first()

    except Exception as e:
        st.error(f"Unable to fetch venue: {e}")
        return None

    finally:
        db.close()


# ============================================================
# VENUE DASHBOARD
# ============================================================

def show_venue_dashboard(venues):

    total_venues = len(venues)

    total_capacity = sum(
        venue.capacity or 0 for venue in venues
    )

    average_price = (
        sum(venue.price or 0 for venue in venues) / total_venues
        if total_venues > 0 else 0
    )

    locations = len(set(
        venue.location.strip().lower()
        for venue in venues
        if venue.location
    ))

    st.subheader("Venue Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Venues", total_venues)
    col2.metric("Total Capacity", f"{total_capacity:,}")
    col3.metric("Average Price", f"₹{average_price:,.0f}")
    col4.metric("Locations", locations)

    st.divider()


# ============================================================
# ADD NEW VENUE
# ============================================================

def add_venue():

    st.subheader("➕ Add New Venue")

    with st.form("add_venue_form", clear_on_submit=True):

        name = st.text_input(
            "Venue Name",
            placeholder="Enter venue name"
        )

        location = st.text_input(
            "Location",
            placeholder="Enter city or area"
        )

        capacity = st.number_input(
            "Guest Capacity",
            min_value=1,
            max_value=100000,
            value=100,
            step=10
        )

        price = st.number_input(
            "Venue Price (₹)",
            min_value=0.0,
            value=0.0,
            step=1000.0
        )

        contact = st.text_input(
            "Contact Information",
            placeholder="Enter phone number or contact details"
        )

        description = st.text_area(
            "Description",
            placeholder="Enter venue details, facilities and other information"
        )

        submitted = st.form_submit_button(
            "Save Venue",
            use_container_width=True
        )

        if submitted:

            if not name.strip():
                st.error("Please enter the venue name.")

            elif not location.strip():
                st.error("Please enter the venue location.")

            elif price < 0:
                st.error("Price cannot be negative.")

            else:

                db = SessionLocal()

                try:

                    new_venue = Venue(
                        name=name.strip(),
                        location=location.strip(),
                        capacity=int(capacity),
                        price=float(price),
                        contact=contact.strip(),
                        description=description.strip()
                    )

                    db.add(new_venue)
                    db.commit()

                    st.success("Venue added successfully!")
                    st.rerun()

                except Exception as e:

                    db.rollback()
                    st.error(f"Unable to add venue: {e}")

                finally:
                    db.close()


# ============================================================
# SEARCH AND FILTER VENUES
# ============================================================

def filter_venues(venues):

    st.subheader("🔍 Search and Filter Venues")

    col1, col2 = st.columns(2)

    with col1:

        search_text = st.text_input(
            "Search by venue name",
            placeholder="Enter venue name"
        )

    with col2:

        location_options = sorted(set(
            venue.location
            for venue in venues
            if venue.location
        ))

        selected_location = st.selectbox(
            "Filter by Location",
            ["All Locations"] + location_options
        )

    col3, col4 = st.columns(2)

    with col3:

        min_capacity = st.number_input(
            "Minimum Guest Capacity",
            min_value=0,
            value=0,
            step=50
        )

    with col4:

        max_price = st.number_input(
            "Maximum Venue Price (₹)",
            min_value=0.0,
            value=10000000.0,
            step=10000.0
        )

    filtered = []

    for venue in venues:

        if search_text.strip().lower() not in venue.name.lower():
            continue

        if (
            selected_location != "All Locations"
            and venue.location != selected_location
        ):
            continue

        if (venue.capacity or 0) < min_capacity:
            continue

        if (venue.price or 0) > max_price:
            continue

        filtered.append(venue)

    st.caption(f"{len(filtered)} venue(s) found.")

    return filtered


# ============================================================
# DISPLAY ALL VENUES
# ============================================================

def show_venue_list(venues):

    st.subheader("📋 Available Venues")

    if not venues:

        st.info("No venues found. Try changing your filters.")
        return

    venue_data = []

    for venue in venues:

        venue_data.append({
            "ID": venue.id,
            "Venue Name": venue.name,
            "Location": venue.location,
            "Capacity": venue.capacity,
            "Price (₹)": venue.price,
            "Contact": venue.contact or "Not provided"
        })

    df = pd.DataFrame(venue_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# VIEW COMPLETE VENUE DETAILS
# ============================================================

def show_venue_details(venue):

    if venue is None:

        st.warning("Please select a valid venue.")
        return

    st.subheader("🏛️ Venue Details")

    st.markdown(f"### {venue.name}")

    col1, col2 = st.columns(2)

    with col1:

        st.write("📍 **Location**")
        st.write(venue.location or "Not provided")

        st.write("👥 **Guest Capacity**")
        st.write(f"{venue.capacity:,}" if venue.capacity is not None else "Not provided")

        st.write("💰 **Venue Price**")
        st.write(
            f"₹{venue.price:,.2f}"
            if venue.price is not None else "Not provided"
        )

    with col2:

        st.write("📞 **Contact Information**")
        st.write(venue.contact or "Not provided")

        st.write("🆔 **Venue ID**")
        st.write(venue.id)

    st.write("📝 **Description**")
    st.write(venue.description or "No description available.")

    st.divider()


def view_venue_details(venues):

    st.subheader("View Individual Venue")

    if not venues:
        st.info("No venues are available.")
        return

    venue_options = {
        f"{venue.name} - {venue.location} (ID: {venue.id})": venue.id
        for venue in venues
    }

    selected = st.selectbox(
        "Select a venue",
        list(venue_options.keys()),
        key="venue_details_selection"
    )

    if selected:

        venue = get_venue_by_id(venue_options[selected])

        show_venue_details(venue)


# ============================================================
# EDIT EXISTING VENUE
# ============================================================

def edit_venue(venues):

    st.subheader("✏️ Edit Venue Information")

    if not venues:

        st.info("No venues available to edit.")
        return

    venue_options = {
        f"{venue.name} - {venue.location} (ID: {venue.id})": venue.id
        for venue in venues
    }

    selected = st.selectbox(
        "Select venue to edit",
        list(venue_options.keys()),
        key="edit_venue_selection"
    )

    venue_id = venue_options[selected]

    db = SessionLocal()

    try:

        venue = db.query(Venue).filter(
            Venue.id == venue_id
        ).first()

        if venue is None:
            st.error("Venue not found.")
            return

        with st.form("edit_venue_form"):

            name = st.text_input(
                "Venue Name",
                value=venue.name or ""
            )

            location = st.text_input(
                "Location",
                value=venue.location or ""
            )

            capacity = st.number_input(
                "Guest Capacity",
                min_value=1,
                max_value=100000,
                value=max(1, venue.capacity or 1),
                step=10
            )

            price = st.number_input(
                "Venue Price (₹)",
                min_value=0.0,
                value=float(venue.price or 0),
                step=1000.0
            )

            contact = st.text_input(
                "Contact Information",
                value=venue.contact or ""
            )

            description = st.text_area(
                "Description",
                value=venue.description or ""
            )

            submitted = st.form_submit_button(
                "Update Venue",
                use_container_width=True
            )

            if submitted:

                if not name.strip():
                    st.error("Venue name cannot be empty.")

                elif not location.strip():
                    st.error("Location cannot be empty.")

                else:

                    venue.name = name.strip()
                    venue.location = location.strip()
                    venue.capacity = int(capacity)
                    venue.price = float(price)
                    venue.contact = contact.strip()
                    venue.description = description.strip()

                    db.commit()

                    st.success("Venue updated successfully!")
                    st.rerun()

    except Exception as e:

        db.rollback()
        st.error(f"Unable to update venue: {e}")

    finally:
        db.close()


# ============================================================
# DELETE VENUE
# ============================================================

def delete_venue(venues):

    st.subheader("🗑️ Delete Venue")

    if not venues:

        st.info("No venues available to delete.")
        return

    venue_options = {
        f"{venue.name} - {venue.location} (ID: {venue.id})": venue.id
        for venue in venues
    }

    selected = st.selectbox(
        "Select venue to delete",
        list(venue_options.keys()),
        key="delete_venue_selection"
    )

    venue_id = venue_options[selected]

    st.warning(
        "Deleting a venue will permanently remove its record from the database."
    )

    confirm = st.checkbox(
        "I confirm that I want to delete this venue.",
        key="confirm_delete_venue"
    )

    if st.button(
        "Delete Selected Venue",
        type="primary",
        disabled=not confirm
    ):

        db = SessionLocal()

        try:

            venue = db.query(Venue).filter(
                Venue.id == venue_id
            ).first()

            if venue:

                db.delete(venue)
                db.commit()

                st.success("Venue deleted successfully!")

                st.rerun()

            else:

                st.error("Venue not found.")

        except Exception as e:

            db.rollback()
            st.error(f"Unable to delete venue: {e}")

        finally:
            db.close()


# ============================================================
# MAIN VENUE MODULE
# ============================================================

def render_venues_module():

    configure_venue_page()

    venues = get_all_venues()

    # Dashboard summary
    show_venue_dashboard(venues)

    # Module navigation
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "➕ Add Venue",
        "📋 All Venues",
        "🔍 Search & Filter",
        "👁️ Venue Details",
        "✏️ Edit Venue",
        "🗑️ Delete Venue"
    ])

    with tab1:

        add_venue()

    with tab2:

        show_venue_list(venues)

    with tab3:

        filtered_venues = filter_venues(venues)

        show_venue_list(filtered_venues)

    with tab4:

        view_venue_details(venues)

    with tab5:

        edit_venue(venues)

    with tab6:

        delete_venue(venues)


# ============================================================
# ALTERNATIVE FUNCTION NAME FOR INTEGRATION
# ============================================================

def render_venues():

    render_venues_module()
