import streamlit as st
from database.connection import SessionLocal
from database.models import VenueBooking, Venue, WeddingProfile, User


def render_admin_venue_bookings():
    st.markdown("""
        <div class="dashboard-hero">
            <div class="hero-label">VENUE RESERVATIONS</div>
            <h1>Venue Booking Requests</h1>
            <p>Review couple requests and confirm venue availability.</p>
        </div>
    """, unsafe_allow_html=True)
    db = SessionLocal()
    try:
        rows = (db.query(VenueBooking, Venue, WeddingProfile, User)
                .join(Venue, Venue.id == VenueBooking.venue_id)
                .join(WeddingProfile, WeddingProfile.id == VenueBooking.wedding_id)
                .join(User, User.id == WeddingProfile.user_id)
                .order_by(VenueBooking.id.desc()).all())
        st.metric("Total venue requests", len(rows))
        if not rows:
            st.info("No venue booking requests have been submitted yet.")
            return
        st.dataframe([{"Request ID": b.id, "Couple": f"{w.bride_name} & {w.groom_name}",
                       "Account": u.email, "Venue": v.name, "Location": v.location,
                       "Date": b.booking_date.strftime("%d %b %Y"),
                       "Price": f"₹{b.requested_price:,.0f}", "Status": b.booking_status}
                      for b, v, w, u in rows], use_container_width=True, hide_index=True)
        options = {f"#{b.id} · {v.name} · {b.booking_date:%d %b %Y} · {b.booking_status}": b.id
                   for b, v, w, u in rows}
        selected = st.selectbox("Select a request to update", list(options.keys()))
        booking = db.query(VenueBooking).filter(VenueBooking.id == options[selected]).first()
        new_status = st.selectbox("Booking status", ["Pending", "Approved", "Rejected"],
                                  index=["Pending", "Approved", "Rejected"].index(booking.booking_status or "Pending"))
        if st.button("Update booking status", type="primary"):
            if new_status == "Approved":
                clash = db.query(VenueBooking).filter(
                    VenueBooking.venue_id == booking.venue_id,
                    VenueBooking.booking_date == booking.booking_date,
                    VenueBooking.id != booking.id,
                    VenueBooking.booking_status == "Approved"
                ).first()
                if clash:
                    st.error("Another approved booking already exists for this venue and date.")
                    return
            booking.booking_status = new_status
            db.commit()
            st.success("Booking status updated.")
            st.rerun()
    except Exception as exc:
        db.rollback()
        st.error(f"Unable to manage venue booking requests: {exc}")
    finally:
        db.close()
