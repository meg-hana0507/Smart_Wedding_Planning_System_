
import csv
import io
import uuid
import traceback

from database.initialize_db import SessionLocal
from database.models import WeddingProfile

from modules.attendees.guest import (
    add_guest,
    get_guests,
    get_guest_by_id,
    update_guest,
    delete_guest,
    search_guests,
    filter_guests_by_category,
    import_guests_csv,
    export_guests_csv,
)


def test_module4():

    print("\n========== MODULE 4 TESTING ==========")

    user_id = None
    wedding_id = None
    imported_guest_email = None
    test_guest_id = None

    try:

        # 1. FIND EXISTING WEDDING
        db = SessionLocal()

        try:
            wedding = db.query(WeddingProfile).first()

            if not wedding:
                print("FAIL: No existing wedding found.")
                return

            user_id = wedding.user_id
            wedding_id = wedding.id

        finally:
            db.close()

        print("PASS: Existing wedding found.")

        unique_id = uuid.uuid4().hex[:8]

        guest_name = f"Test Guest {unique_id}"
        guest_email = f"test_{unique_id}@example.com"
        imported_guest_email = f"import_{unique_id}@example.com"

        # 2. ADD GUEST
        success, result = add_guest(
            user_id,
            wedding_id,
            guest_name,
            "9876543210",
            guest_email,
            "Friends",
            "Veg"
        )

        assert success, result

        test_guest_id = result["guest"]["id"]

        print("PASS: Guest added successfully.")

        # 3. VIEW ALL GUESTS
        success, guests = get_guests(user_id, wedding_id)

        assert success, guests
        assert any(g["id"] == test_guest_id for g in guests)

        print("PASS: View all guests.")

        # 4. VIEW ONE GUEST
        success, guest = get_guest_by_id(
            user_id, wedding_id, test_guest_id
        )

        assert success, guest
        assert guest["id"] == test_guest_id

        print("PASS: View guest by ID.")

        # 5. UPDATE GUEST
        success, message = update_guest(
            user_id,
            wedding_id,
            test_guest_id,
            name="Updated Test Guest",
            category="Family",
            food_preference="Vegan"
        )

        assert success, message

        print("PASS: Guest updated successfully.")

        # Verify update
        success, guest = get_guest_by_id(
            user_id, wedding_id, test_guest_id
        )

        assert success
        assert guest["name"] == "Updated Test Guest"
        assert guest["category"] == "Family"
        assert guest["food_preference"] == "Vegan"

        print("PASS: Updated details verified.")

        # 6. SEARCH GUESTS
        success, results = search_guests(
            user_id, wedding_id, "Updated Test Guest"
        )

        assert success, results
        assert any(g["id"] == test_guest_id for g in results)

        print("PASS: Guest search.")

        # 7. FILTER GUESTS
        success, results = filter_guests_by_category(
            user_id, wedding_id, "Family"
        )

        assert success, results
        assert any(g["id"] == test_guest_id for g in results)

        print("PASS: Filter guests by category.")

        # 8. IMPORT CSV
        csv_content = (
            "name,phone,email,category,food_preference\n"
            f"CSV Test Guest,9876501234,"
            f"{imported_guest_email},Friends,Veg\n"
        )

        success, result = import_guests_csv(
            user_id, wedding_id, csv_content
        )

        assert success, result
        assert result["imported"] == 1
        assert result["skipped"] == 0

        print("PASS: CSV import.")

        # Verify imported guest
        success, results = search_guests(
            user_id, wedding_id, imported_guest_email
        )

        assert success, results
        assert len(results) == 1

        print("PASS: Imported guest verified.")

        # 9. EXPORT CSV
        success, csv_data = export_guests_csv(
            user_id, wedding_id
        )

        assert success, csv_data

        reader = csv.DictReader(io.StringIO(csv_data))
        exported_guests = list(reader)

        assert any(
            row["id"] == str(test_guest_id)
            for row in exported_guests
        )

        assert any(
            row["email"] == imported_guest_email
            for row in exported_guests
        )

        print("PASS: CSV export.")

        # 10. DELETE GUEST
        deleted_guest_id = test_guest_id

        success, message = delete_guest(
            user_id, wedding_id, deleted_guest_id
        )

        assert success, message

        test_guest_id = None

        # Verify deletion
        success, result = get_guest_by_id(
            user_id, wedding_id, deleted_guest_id
        )

        assert not success

        print("PASS: Guest deleted and deletion verified.")

        print("\n========== ALL TESTS PASSED ==========")

    except Exception as error:

        print("\nTEST FAILED:", error)
        traceback.print_exc()

    finally:

        # CLEAN UP TEMPORARY IMPORTED GUEST
        if user_id is not None and wedding_id is not None:
            if imported_guest_email:

                try:
                    success, results = search_guests(
                        user_id,
                        wedding_id,
                        imported_guest_email
                    )

                    if success:
                        for guest in results:
                            delete_guest(
                                user_id,
                                wedding_id,
                                guest["id"]
                            )

                except Exception as cleanup_error:
                    print("WARNING: Cleanup failed:", cleanup_error)

        print("\nTest execution finished.")


if __name__ == "__main__":
    test_module4()
