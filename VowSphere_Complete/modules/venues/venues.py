
import html
import streamlit as st
import pandas as pd

from database.connection import SessionLocal
from database.models import Venue


# ============================================================
# PAGE HEADER
# ============================================================

def configure_venue_page():
    st.markdown("""
        <div class="venue-hero">
            <div class="venue-hero-label">FIND YOUR PERFECT PLACE</div>
            <h1>Venue Management</h1>
            <p>Discover, organize and manage beautiful wedding venues.</p>
        </div>
    """, unsafe_allow_html=True)


# ============================================================
# DATABASE HELPERS
# ============================================================

def get_all_venues():
    db = SessionLocal()

    try:
        return db.query(Venue).order_by(Venue.id.desc()).all()
    except Exception as e:
        st.error(f"Unable to fetch venues: {e}")
        return []
    finally:
        db.close()


def get_venue_by_id(venue_id):
    db = SessionLocal()

    try:
        venue = db.query(Venue).filter(
            Venue.id == venue_id
        ).first()

        if venue:
            return {
                "id": venue.id,
                "name": venue.name,
                "location": venue.location,
                "capacity": venue.capacity,
                "price": venue.price,
                "contact": venue.contact,
                "description": venue.description,
            }

        return None

    except Exception as e:
        st.error(f"Unable to fetch venue: {e}")
        return None
    finally:
        db.close()


# ============================================================
# VENUE OVERVIEW
# ============================================================

def show_venue_dashboard(venues):

    total_venues = len(venues)

    total_capacity = sum(
        venue.capacity or 0 for venue in venues
    )

    average_price = (
        sum(venue.price or 0 for venue in venues) / total_venues
        if total_venues else 0
    )

    locations = len(set(
        venue.location.strip().lower()
        for venue in venues
        if venue.location
    ))

    st.markdown(
        "<div class='venue-section-title'>Your Venue Overview</div>",
        unsafe_allow_html=True
    )

    metrics = [
        ("⌂", "Total Venues", total_venues, "Available venues"),
        ("♧", "Total Capacity", f"{total_capacity:,}", "Guest capacity"),
        ("₹", "Average Price", f"₹{average_price:,.0f}", "Average venue cost"),
        ("♡", "Locations", locations, "Different locations"),
    ]

    columns = st.columns(4)

    for column, (symbol, label, value, description) in zip(columns, metrics):
        with column:
            st.markdown(f"""
                <div class="venue-metric-card">
                    <div class="venue-metric-icon">{symbol}</div>
                    <div class="venue-metric-label">{label}</div>
                    <div class="venue-metric-value">{value}</div>
                    <div class="venue-metric-description">{description}</div>
                </div>
            """, unsafe_allow_html=True)

    st.write("")


# ============================================================
# ADD NEW VENUE
# ============================================================

def add_venue():

    st.markdown("### ♡ Add a New Venue")
    st.caption("Enter the details of the wedding venue below.")

    with st.form("add_venue_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Venue Name",
                placeholder="Enter venue name"
            )

        with col2:
            location = st.text_input(
                "Location",
                placeholder="Enter city or area"
            )

        col3, col4 = st.columns(2)

        with col3:
            capacity = st.number_input(
                "Guest Capacity",
                min_value=1,
                max_value=100000,
                value=100,
                step=10
            )

        with col4:
            price = st.number_input(
                "Venue Price (₹)",
                min_value=0.0,
                value=0.0,
                step=1000.0
            )

        contact = st.text_input(
            "Contact Information",
            placeholder="Phone number or contact details"
        )

        description = st.text_area(
            "Venue Description",
            placeholder="Describe the venue, facilities and other details"
        )

        submitted = st.form_submit_button(
            "♡  Save Venue",
            use_container_width=True
        )

    if submitted:

        if not name.strip():
            st.error("Please enter the venue name.")

        elif not location.strip():
            st.error("Please enter the venue location.")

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
# SEARCH AND FILTER
# ============================================================

def filter_venues(venues):

    st.markdown("### ♡ Find Your Ideal Venue")
    st.caption("Search and narrow down venues using your requirements.")

    col1, col2 = st.columns(2)

    with col1:
        search_text = st.text_input(
            "Search Venue Name",
            placeholder="Type a venue name",
            key="venue_search"
        )

    with col2:
        location_options = sorted(set(
            venue.location
            for venue in venues
            if venue.location
        ))

        selected_location = st.selectbox(
            "Select Location",
            ["All Locations"] + location_options,
            key="venue_location_filter"
        )

    col3, col4 = st.columns(2)

    with col3:
        min_capacity = st.number_input(
            "Minimum Guest Capacity",
            min_value=0,
            value=0,
            step=50,
            key="venue_min_capacity"
        )

    with col4:
        max_price = st.number_input(
            "Maximum Venue Price (₹)",
            min_value=0.0,
            value=10000000.0,
            step=10000.0,
            key="venue_max_price"
        )

    filtered = []

    for venue in venues:

        if search_text.strip().lower() not in (venue.name or "").lower():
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

    st.markdown(
        f"<div class='venue-result-count'>{len(filtered)} venue(s) found</div>",
        unsafe_allow_html=True
    )

    return filtered


# ============================================================
# DISPLAY ALL VENUES
# ============================================================

def show_venue_list(venues):

    st.markdown("### ♡ Available Wedding Venues")

    if not venues:
        st.info("No venues found. Try changing your filters or add a venue.")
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

    st.caption(f"Showing {len(venues)} venue(s).")


# ============================================================
# VIEW VENUE DETAILS
# ============================================================

def show_venue_details(venue):

    if venue is None:
        st.warning("Please select a valid venue.")
        return

    name = html.escape(str(venue["name"] or "Unnamed Venue"))
    location = html.escape(str(venue["location"] or "Not provided"))
    contact = html.escape(str(venue["contact"] or "Not provided"))
    description = html.escape(
        str(venue["description"] or "No description available.")
    )

    capacity = (
        f'{venue["capacity"]:,}'
        if venue["capacity"] is not None else "Not provided"
    )

    price = (
        f'₹{venue["price"]:,.2f}'
        if venue["price"] is not None else "Not provided"
    )

    st.markdown(f"""
        <div class="venue-detail-card">
            <div class="venue-detail-label">VENUE INFORMATION</div>
            <div class="venue-detail-name">♡ &nbsp; {name}</div>
            <div class="venue-detail-location">⌖ &nbsp; {location}</div>
            <div class="venue-detail-grid">
                <div>
                    <small>GUEST CAPACITY</small>
                    <strong>{capacity}</strong>
                </div>
                <div>
                    <small>VENUE PRICE</small>
                    <strong>{price}</strong>
                </div>
                <div>
                    <small>CONTACT</small>
                    <strong>{contact}</strong>
                </div>
                <div>
                    <small>VENUE ID</small>
                    <strong>{venue["id"]}</strong>
                </div>
            </div>
            <div class="venue-description">
                <small>DESCRIPTION</small>
                <p>{description}</p>
            </div>
        </div>
    """, unsafe_allow_html=True)


def view_venue_details(venues):

    st.markdown("### ♡ Explore Venue Details")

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
# EDIT VENUE
# ============================================================

def edit_venue(venues):

    st.markdown("### ♡ Edit Venue Information")

    if not venues:
        st.info("No venues available to edit.")
        return

    venue_options = {
        f"{venue.name} - {venue.location} (ID: {venue.id})": venue.id
        for venue in venues
    }

    selected = st.selectbox(
        "Select a venue to edit",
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

            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input(
                    "Venue Name",
                    value=venue.name or ""
                )

            with col2:
                location = st.text_input(
                    "Location",
                    value=venue.location or ""
                )

            col3, col4 = st.columns(2)

            with col3:
                capacity = st.number_input(
                    "Guest Capacity",
                    min_value=1,
                    max_value=100000,
                    value=max(1, venue.capacity or 1),
                    step=10
                )

            with col4:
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

    st.markdown("### ♡ Remove a Venue")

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
        disabled=not confirm,
        use_container_width=True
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

    show_venue_dashboard(venues)

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Add Venue",
        "All Venues",
        "Search & Filter",
        "Venue Details",
        "Edit Venue",
        "Delete Venue"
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


def render_venues():
    render_venues_module()
