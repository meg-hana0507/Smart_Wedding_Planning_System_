
from database.connection import SessionLocal
from database.models import Vendor, VendorBooking


# ============================================================
# CONSTANTS
# ============================================================

VENDOR_CATEGORIES = [
    "Photography",
    "Catering",
    "Decoration",
    "Makeup",
    "Music & Entertainment",
    "Transportation",
    "Wedding Planning",
    "Florist",
    "Other",
]

BOOKING_STATUSES = [
    "Pending",
    "Confirmed",
    "Cancelled",
    "Completed",
]


# ============================================================
# VALIDATION
# ============================================================

def _validate_vendor(name, category, price, rating):
    if not name or not name.strip():
        raise ValueError("Vendor name cannot be empty.")

    if not category or not category.strip():
        raise ValueError("Please select a vendor category.")

    if price < 0:
        raise ValueError("Price cannot be negative.")

    if not 0 <= rating <= 5:
        raise ValueError("Rating must be between 0 and 5.")


def _normalize_name(name):
    """Normalize vendor names for duplicate checking."""
    return " ".join(name.split()).casefold()


def _check_duplicate_vendor(db, name, exclude_vendor_id=None):
    """Prevent duplicate vendor names, ignoring case and extra spaces."""

    normalized_name = _normalize_name(name)

    vendors = db.query(Vendor.id, Vendor.name).all()

    for vendor in vendors:
        if exclude_vendor_id is not None and vendor.id == exclude_vendor_id:
            continue

        if _normalize_name(vendor.name) == normalized_name:
            raise ValueError(
                f"Vendor '{vendor.name}' already exists! "
                "Please enter a different vendor name."
            )


# ============================================================
# GET VENDORS
# ============================================================

def get_vendors(search=None, category=None):
    db = SessionLocal()

    try:
        query = db.query(Vendor)

        if search and search.strip():
            keyword = f"%{search.strip()}%"
            query = query.filter(
                Vendor.name.ilike(keyword)
                | Vendor.location.ilike(keyword)
            )

        if category and category != "All":
            query = query.filter(Vendor.category == category)

        return query.order_by(Vendor.name.asc()).all()

    finally:
        db.close()


def get_vendor_by_id(vendor_id):
    db = SessionLocal()

    try:
        return db.query(Vendor).filter(
            Vendor.id == vendor_id
        ).first()

    finally:
        db.close()


# ============================================================
# ADD VENDOR
# ============================================================

def add_vendor(name, category, contact, price, rating, location):
    _validate_vendor(name, category, price, rating)

    db = SessionLocal()

    try:
        _check_duplicate_vendor(db, name)

        vendor = Vendor(
            name=" ".join(name.split()),
            category=category.strip(),
            contact=contact.strip() if contact else None,
            price=price,
            rating=rating,
            location=location.strip() if location else None,
        )

        db.add(vendor)
        db.commit()
        db.refresh(vendor)

        return vendor.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# UPDATE VENDOR
# ============================================================

def update_vendor(
    vendor_id,
    name,
    category,
    contact,
    price,
    rating,
    location,
):
    _validate_vendor(name, category, price, rating)

    db = SessionLocal()

    try:
        vendor = db.query(Vendor).filter(
            Vendor.id == vendor_id
        ).first()

        if not vendor:
            raise ValueError("Vendor not found.")

        # Check duplicate names, excluding the current vendor.
        _check_duplicate_vendor(
            db,
            name,
            exclude_vendor_id=vendor_id,
        )

        vendor.name = " ".join(name.split())
        vendor.category = category.strip()
        vendor.contact = contact.strip() if contact else None
        vendor.price = price
        vendor.rating = rating
        vendor.location = location.strip() if location else None

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# DELETE VENDOR
# ============================================================

def delete_vendor(vendor_id):
    db = SessionLocal()

    try:
        vendor = db.query(Vendor).filter(
            Vendor.id == vendor_id
        ).first()

        if not vendor:
            raise ValueError("Vendor not found.")

        existing_booking = db.query(VendorBooking).filter(
            VendorBooking.vendor_id == vendor_id
        ).first()

        if existing_booking:
            raise ValueError(
                "This vendor has booking records. "
                "Cancel or remove the bookings before deleting the vendor."
            )

        db.delete(vendor)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# GET WEDDING VENDOR BOOKINGS
# ============================================================

def get_vendor_bookings(wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(VendorBooking)
            .filter(VendorBooking.wedding_id == wedding_id)
            .order_by(VendorBooking.id.desc())
            .all()
        )

    finally:
        db.close()


def get_booking_by_id(booking_id, wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(VendorBooking)
            .filter(
                VendorBooking.id == booking_id,
                VendorBooking.wedding_id == wedding_id,
            )
            .first()
        )

    finally:
        db.close()


# ============================================================
# ADD VENDOR BOOKING
# ============================================================

def add_vendor_booking(
    wedding_id,
    vendor_id,
    booking_status,
    agreed_price,
    booking_date=None,
):
    if agreed_price < 0:
        raise ValueError("Agreed price cannot be negative.")

    if booking_status not in BOOKING_STATUSES:
        raise ValueError("Invalid booking status.")

    db = SessionLocal()

    try:
        vendor = db.query(Vendor).filter(
            Vendor.id == vendor_id
        ).first()

        if not vendor:
            raise ValueError("Selected vendor does not exist.")

        existing = db.query(VendorBooking).filter(
            VendorBooking.wedding_id == wedding_id,
            VendorBooking.vendor_id == vendor_id,
        ).first()

        if existing:
            raise ValueError(
                "This vendor is already linked to this wedding."
            )

        booking = VendorBooking(
            wedding_id=wedding_id,
            vendor_id=vendor_id,
            booking_status=booking_status,
            agreed_price=agreed_price,
            booking_date=booking_date,
        )

        db.add(booking)
        db.commit()
        db.refresh(booking)

        return booking.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# UPDATE BOOKING
# ============================================================

def update_vendor_booking(
    booking_id,
    wedding_id,
    booking_status,
    agreed_price,
    booking_date=None,
):
    if agreed_price < 0:
        raise ValueError("Agreed price cannot be negative.")

    if booking_status not in BOOKING_STATUSES:
        raise ValueError("Invalid booking status.")

    db = SessionLocal()

    try:
        booking = db.query(VendorBooking).filter(
            VendorBooking.id == booking_id,
            VendorBooking.wedding_id == wedding_id,
        ).first()

        if not booking:
            raise ValueError("Booking not found.")

        booking.booking_status = booking_status
        booking.agreed_price = agreed_price
        booking.booking_date = booking_date

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# DELETE BOOKING
# ============================================================

def delete_vendor_booking(booking_id, wedding_id):
    db = SessionLocal()

    try:
        booking = db.query(VendorBooking).filter(
            VendorBooking.id == booking_id,
            VendorBooking.wedding_id == wedding_id,
        ).first()

        if not booking:
            raise ValueError("Booking not found.")

        db.delete(booking)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
