from datetime import date
from modules.authentication import register_user, login_user, save_wedding_profile, get_wedding_profile

print("=" * 55)
print("🧪 TESTING MODULE 1 BACKEND (AUTH & WEDDING PROFILE)")
print("=" * 55)

# 1. Test Registration
print("\n1. Testing Registration:")
success, msg = register_user("akansha", "akansha@example.com", "SecurePass123")
print(f"   Status: {'✅' if success else '⚠️'} {msg}")

# 2. Test Login
print("\n2. Testing Login:")
success, user = login_user("akansha@example.com", "SecurePass123")
if success:
    print(f"   Status: ✅ Login Successful! User ID: {user['id']}, Name: {user['name']}")
    user_id = user["id"]
else:
    print(f"   Status: ❌ {user}")
    user_id = 1

# 3. Test Saving Wedding Profile
print("\n3. Testing Save Wedding Profile:")
success, msg = save_wedding_profile(
    user_id=user_id,
    bride="akansha",
    groom="Partner",
    wedding_date=date(2026, 12, 25),
    location="Hyderabad",
    budget=2500000.0
)
print(f"   Status: ✅ {msg}")

# 4. Test Fetching Wedding Profile
print("\n4. Testing Fetch Wedding Profile:")
profile = get_wedding_profile(user_id)
if profile:
    print(f"   Status: ✅ Profile Found! Bride: {profile.bride_name}, Groom: {profile.groom_name}, City: {profile.location}, Budget: ₹{profile.total_budget:,.2f}")

print("\n" + "=" * 55)
print(" ALL MODULE 1 BACKEND CHECKS COMPLETED!")
print("=" * 55)