import streamlit as st
from datetime import date
from sqlalchemy import func

from database.connection import SessionLocal
from database.models import Venue, VenueBooking, WeddingProfile, User


def render_venue_booking(user):
    st.markdown("""
        <div class="dashboard-hero">
            <div class="hero-label">FIND YOUR CELEBRATION SPACE</div>
            <h1>Find & Book Your Venue</h1>
            <p>Search wedding venues by location, budget and guest capacity.</p>
        </div>
    """, unsafe_allow_html=True)

    db = SessionLocal()
    try:
        profile = db.query(WeddingProfile).filter(
            WeddingProfile.user_id == user["id"]
        ).first()
        if not profile:
            st.warning("Please complete your Wedding Profile before booking a venue.")
            return

        st.markdown("### Tell us what you are looking for")
        c1, c2, c3 = st.columns(3)
        with c1:
            location = st.text_input("Location", placeholder="e.g. Kurnool, Hyderabad")
        with c2:
            max_budget = st.number_input("Maximum budget (₹)", min_value=0, value=100000, step=5000)
        with c3:
            guests = st.number_input("Expected guests", min_value=1, value=100, step=10)

        venues = db.query(Venue).order_by(Venue.price.asc()).all()
        matches = [v for v in venues
                   if (not location.strip() or location.strip().lower() in (v.location or "").lower())
                   and (max_budget <= 0 or (v.price or 0) <= max_budget)
                   and (v.capacity or 0) >= guests]

        st.markdown(f"### {len(matches)} matching venue(s)")
        if not matches:
            st.info("No venues match all these filters. Try increasing your budget or changing the location or guest count.")
        for venue in matches:
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.subheader(venue.name)
                    st.write(f"📍 {venue.location}")
                    st.write(venue.description or "Venue details have not been added yet.")
                    st.caption(f"Capacity: {venue.capacity:,} guests  ·  Contact: {venue.contact or 'Not provided'}")
                with right:
                    st.metric("Venue price", f"₹{venue.price:,.0f}")
                    if st.button("Book this venue", key=f"book_venue_{venue.id}", use_container_width=True):
                        st.session_state["selected_venue_to_book"] = venue.id

        selected_id = st.session_state.get("selected_venue_to_book")
        selected_venue = db.query(Venue).filter(Venue.id == selected_id).first() if selected_id else None
        if selected_venue:
            st.divider()
            st.markdown(f"### Request booking: {selected_venue.name}")
            default_date = profile.wedding_date if profile.wedding_date and profile.wedding_date >= date.today() else date.today()
            with st.form("venue_booking_request_form"):
                booking_date = st.date_input("Wedding / booking date", value=default_date, min_value=date.today())
                st.write(f"Requested venue price: **₹{selected_venue.price:,.0f}**")
                submitted = st.form_submit_button("Submit booking request", use_container_width=True)
                if submitted:
                    conflict = db.query(VenueBooking).filter(
                        VenueBooking.venue_id == selected_venue.id,
                        VenueBooking.booking_date == booking_date,
                        VenueBooking.booking_status.in_(["Pending", "Approved"])
                    ).first()
                    if conflict:
                        st.error("This venue already has a pending or approved request for that date. Please choose another date or venue.")
                    else:
                        request = VenueBooking(
                            wedding_id=profile.id, venue_id=selected_venue.id,
                            booking_date=booking_date, booking_status="Pending",
                            requested_price=float(selected_venue.price)
                        )
                        db.add(request)
                        db.commit()
                        st.session_state.pop("selected_venue_to_book", None)
                        st.success("Your venue booking request has been submitted. You can track its status below.")
                        st.rerun()

        st.divider()
        st.markdown("### My venue booking requests")
        requests = (db.query(VenueBooking, Venue)
                    .join(Venue, Venue.id == VenueBooking.venue_id)
                    .filter(VenueBooking.wedding_id == profile.id)
                    .order_by(VenueBooking.id.desc()).all())
        if requests:
            st.dataframe([{"Venue": venue.name, "Location": venue.location,
                           "Date": request.booking_date.strftime("%d %b %Y"),
                           "Price": f"₹{request.requested_price:,.0f}",
                           "Status": request.booking_status}
                          for request, venue in requests],
                         use_container_width=True, hide_index=True)
        else:
            st.caption("You have not submitted any venue booking requests yet.")
    except Exception as exc:
        db.rollback()
        st.error(f"Unable to load venue booking: {exc}")
    finally:
        db.close()
