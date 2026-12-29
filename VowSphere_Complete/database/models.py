from sqlalchemy import (
    Column, Integer, String, Float, Date, Time,
    DateTime, ForeignKey, Text, func
)
from sqlalchemy.orm import relationship
from database.connection import Base



# 1. USERS
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="couple", server_default="couple")
    created_at = Column(DateTime, server_default=func.current_timestamp())

    wedding_profile = relationship(
        "WeddingProfile",
        back_populates="user",
        uselist=False
    )

# 2. WEDDING PROFILES
class WeddingProfile(Base):
    __tablename__ = "wedding_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    bride_name = Column(String, nullable=False)
    groom_name = Column(String, nullable=False)
    wedding_date = Column(Date)
    location = Column(String)
    total_budget = Column(Float, default=0)

    user = relationship("User", back_populates="wedding_profile")

    vendor_bookings = relationship("VendorBooking", back_populates="wedding")
    venue_bookings = relationship("VenueBooking", back_populates="wedding")
    budget_categories = relationship("BudgetCategory", back_populates="wedding")
    guests = relationship("Guest", back_populates="wedding")
    events = relationship("Event", back_populates="wedding")
    tasks = relationship("Task", back_populates="wedding")


# 3. VENUES
class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    location = Column(String, nullable=False)
    capacity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text)
    contact = Column(String)

    bookings = relationship("VenueBooking", back_populates="venue")


# 3A. VENUE BOOKINGS
class VenueBooking(Base):
    __tablename__ = "venue_bookings"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False)
    booking_date = Column(Date, nullable=False)
    booking_status = Column(String, nullable=False, default="Pending", server_default="Pending")
    requested_price = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.current_timestamp())

    wedding = relationship("WeddingProfile", back_populates="venue_bookings")
    venue = relationship("Venue", back_populates="bookings")


# 4. VENDORS
class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    contact = Column(String)
    price = Column(Float, nullable=False)
    rating = Column(Float, default=0)
    location = Column(String)

    bookings = relationship("VendorBooking", back_populates="vendor")


# 5. VENDOR BOOKINGS
class VendorBooking(Base):
    __tablename__ = "vendor_bookings"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    booking_status = Column(String, default="Pending")
    agreed_price = Column(Float, nullable=False)
    booking_date = Column(Date)

    wedding = relationship("WeddingProfile", back_populates="vendor_bookings")
    vendor = relationship("Vendor", back_populates="bookings")


# 6. BUDGET CATEGORIES
class BudgetCategory(Base):
    __tablename__ = "budget_categories"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    category_name = Column(String, nullable=False)
    allocated_amount = Column(Float, nullable=False)

    wedding = relationship("WeddingProfile", back_populates="budget_categories")
    expenses = relationship("Expense", back_populates="category")


# 7. EXPENSES
class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("budget_categories.id"), nullable=False)
    description = Column(Text)
    amount = Column(Float, nullable=False)
    expense_date = Column(Date)

    category = relationship("BudgetCategory", back_populates="expenses")


# 8. GUESTS
class Guest(Base):
    __tablename__ = "guests"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String)
    email = Column(String)
    category = Column(String)
    food_preference = Column(String)

    wedding = relationship("WeddingProfile", back_populates="guests")
    invitations = relationship("Invitation", back_populates="guest")


# 9. INVITATIONS
class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)
    guest_id = Column(Integer, ForeignKey("guests.id"), nullable=False)
    invitation_status = Column(String, default="Pending")
    rsvp_status = Column(String, default="Pending")
    response_date = Column(Date)

    guest = relationship("Guest", back_populates="invitations")


# 10. EVENTS
class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    event_name = Column(String, nullable=False)
    event_date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    location = Column(String)

    wedding = relationship("WeddingProfile", back_populates="events")
    tasks = relationship("Task", back_populates="event")


# 11. TASKS
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("wedding_profiles.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    task_name = Column(String, nullable=False)
    deadline = Column(Date)
    status = Column(String, default="Pending")
    priority = Column(String, default="Medium")

    wedding = relationship("WeddingProfile", back_populates="tasks")
    event = relationship("Event", back_populates="tasks")