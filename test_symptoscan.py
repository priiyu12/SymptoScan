"""
SymptoScan Consolidated Automated Test Suite (30 Tests)

Covers all manual/automated test cases documented in Symptoscan_SoftwareTesting:
- Login & Auth Validation (TC_LOGIN_01 - TC_LOGIN_08)
- System Foundations (INT_01 - INT_03)
- Authentication (INT_04 - INT_08)
- Users & Doctors (INT_09 - INT_11)
- Prediction / ML (INT_12 - INT_14)
- Consultation (INT_15 - INT_17)
- Admin Dashboard (INT_18 - INT_20)
- Performance Benchmarks (INT_21 - INT_22)

Run with:
    python -m pytest test_symptoscan.py -v --tb=short
"""

import os
import time
import pytest
import requests

BASE_URL = os.environ.get("SYMPTO_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
LOGIN_URL = f"{BASE_URL}/api/auth/jwt/create/"
REFRESH_URL = f"{BASE_URL}/api/auth/jwt/refresh/"
REGISTER_URL = f"{BASE_URL}/api/auth/users/"

VALID_EMAIL = os.environ.get("SYMPTO_USER_EMAIL", "1@gmail.com")
VALID_PASSWORD = os.environ.get("SYMPTO_USER_PASSWORD", "d12345678")
ADMIN_EMAIL = os.environ.get("SYMPTO_ADMIN_EMAIL", "admin@symptoscan.com")
ADMIN_PASSWORD = os.environ.get("SYMPTO_ADMIN_PASSWORD", "admin123")


# ─────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────

@pytest.fixture(scope="module")
def user_tokens():
    """Acquire JWT tokens for the regular user once per module."""
    resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": VALID_PASSWORD})
    assert resp.status_code == 200, f"User login failed: {resp.text}"
    return resp.json()


@pytest.fixture(scope="module")
def admin_tokens():
    """Acquire JWT tokens for the admin user once per module."""
    resp = requests.post(LOGIN_URL, json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert resp.status_code == 200, f"Admin login failed: {resp.text}"
    return resp.json()


@pytest.fixture(scope="module")
def user_auth_headers(user_tokens):
    return {"Authorization": f"Bearer {user_tokens['access']}"}


@pytest.fixture(scope="module")
def admin_auth_headers(admin_tokens):
    return {"Authorization": f"Bearer {admin_tokens['access']}"}


# ─────────────────────────────────────────────────
# LOGIN SUITE (TC_LOGIN_01 - TC_LOGIN_08)
# ─────────────────────────────────────────────────

class TestLogin:
    def test_TC_LOGIN_01_valid_credentials_login(self):
        """TC_LOGIN_01: Valid credentials login -> HTTP 200 + access & refresh tokens"""
        resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": VALID_PASSWORD})
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        data = resp.json()
        assert "access" in data
        assert "refresh" in data

    def test_TC_LOGIN_02_wrong_password_login(self):
        """TC_LOGIN_02: Wrong password login attempt -> HTTP 401 Unauthorized"""
        resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": "wrongpassword123"})
        assert resp.status_code == 401, f"Expected 401, got {resp.status_code}"

    def test_TC_LOGIN_03_empty_email_and_password(self):
        """TC_LOGIN_03: Empty email & password submission -> HTTP 400 or 401"""
        resp = requests.post(LOGIN_URL, json={"email": "", "password": ""})
        assert resp.status_code in [400, 401], f"Expected 400/401, got {resp.status_code}"

    def test_TC_LOGIN_04_unregistered_email_login(self):
        """TC_LOGIN_04: Unregistered email login -> HTTP 401 Unauthorized"""
        resp = requests.post(
            LOGIN_URL,
            json={"email": "nonexistent_user_999@example.com", "password": "somepassword123"},
        )
        assert resp.status_code == 401, f"Expected 401, got {resp.status_code}"

    def test_TC_LOGIN_05_admin_user_login(self):
        """TC_LOGIN_05: Admin user login -> HTTP 200 + valid access token"""
        resp = requests.post(LOGIN_URL, json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        assert "access" in resp.json()

    def test_TC_LOGIN_06_whitespace_only_email_login(self):
        """TC_LOGIN_06: Whitespace-only email in login -> No 500 Internal Server Error"""
        resp = requests.post(LOGIN_URL, json={"email": "   ", "password": "somepassword123"})
        assert resp.status_code < 500, f"Got unexpected 5xx: {resp.status_code}"

    def test_TC_LOGIN_07_register_empty_payload(self):
        """TC_LOGIN_07: Register endpoint with empty payload -> HTTP 400 validation error"""
        resp = requests.post(REGISTER_URL, json={})
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"

    def test_TC_LOGIN_08_login_response_time_benchmark(self):
        """TC_LOGIN_08: Login response time benchmark -> Response time < 10 seconds"""
        start = time.time()
        resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": VALID_PASSWORD})
        elapsed = time.time() - start
        assert elapsed < 10, f"Login took {elapsed:.2f}s — exceeds 10s limit"
        assert resp.status_code == 200


# ─────────────────────────────────────────────────
# MODULE 1: System Foundations
# ─────────────────────────────────────────────────

class TestSystemFoundations:
    def test_INT_01_backend_reachable(self):
        """INT_01: Backend reachable (not 5xx)"""
        resp = requests.get(
            f"{BASE_URL}/api/auth/users/me/",
            headers={"Authorization": "Bearer invalid"},
        )
        assert resp.status_code < 500, f"Got unexpected 5xx: {resp.status_code}"

    def test_INT_02_jwt_login_endpoint_up(self):
        """INT_02: JWT login endpoint returns expected response"""
        resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": VALID_PASSWORD})
        assert resp.status_code == 200
        assert "access" in resp.json()

    def test_INT_03_register_endpoint_up(self):
        """INT_03: Djoser /api/auth/users/ endpoint up"""
        resp = requests.post(REGISTER_URL, json={})
        # Empty payload should return 400 (validation) not 404 or 500
        assert resp.status_code not in [404, 500], f"Endpoint might be down: {resp.status_code}"


# ─────────────────────────────────────────────────
# MODULE 2: Authentication
# ─────────────────────────────────────────────────

class TestAuthentication:
    def test_INT_04_user_token_acquired(self, user_tokens):
        """INT_04: User token acquired successfully"""
        assert "access" in user_tokens
        assert "refresh" in user_tokens

    def test_INT_05_admin_token_acquired(self, admin_tokens):
        """INT_05: Admin token acquired successfully"""
        assert "access" in admin_tokens

    def test_INT_06_wrong_password_returns_401(self):
        """INT_06: Wrong password -> 401"""
        resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": "wrongpass999"})
        assert resp.status_code == 401

    def test_INT_07_protected_route_without_token(self):
        """INT_07: Protected route without token -> 401/403"""
        resp = requests.get(f"{BASE_URL}/api/users/doctors/")
        assert resp.status_code in [401, 403], f"Expected 401/403, got {resp.status_code}"

    def test_INT_08_jwt_refresh_works(self, user_tokens):
        """INT_08: JWT refresh token works -> 200 + new access token"""
        resp = requests.post(REFRESH_URL, json={"refresh": user_tokens["refresh"]})
        assert resp.status_code == 200, f"Refresh failed: {resp.text}"
        assert "access" in resp.json()


# ─────────────────────────────────────────────────
# MODULE 3: Users & Doctors
# ─────────────────────────────────────────────────

class TestUsersAndDoctors:
    def test_INT_09_authenticated_user_gets_doctors_list(self, user_auth_headers):
        """INT_09: Authenticated user gets doctors list -> 200 + list"""
        resp = requests.get(f"{BASE_URL}/api/users/doctors/", headers=user_auth_headers)
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        data = resp.json()
        # Accept both paginated (results key) and plain list
        doctors = data.get("results", data) if isinstance(data, dict) else data
        assert isinstance(doctors, list), "Doctors response should be a list"

    def test_INT_10_doctor_availability_endpoint(self, user_auth_headers):
        """INT_10: Doctor availability endpoint -> 200 or 403"""
        resp = requests.get(f"{BASE_URL}/api/users/availability/", headers=user_auth_headers)
        assert resp.status_code in [200, 403], f"Expected 200/403, got {resp.status_code}"

    def test_INT_11_admin_dashboard_blocked_for_regular_user(self, user_auth_headers):
        """INT_11: Admin dashboard blocked for regular user -> 401/403"""
        resp = requests.get(f"{BASE_URL}/api/users/admin-dashboard/", headers=user_auth_headers)
        assert resp.status_code in [401, 403], f"Expected 401/403, got {resp.status_code}"


# ─────────────────────────────────────────────────
# MODULE 4: Prediction / ML
# ─────────────────────────────────────────────────

class TestPredictionML:
    def test_INT_12_predict_endpoint_reachable(self, user_auth_headers):
        """INT_12: Predict endpoint reachable when authenticated -> 200/400"""
        resp = requests.post(
            f"{BASE_URL}/api/prediction/predict/",
            json={"symptoms": ["fever", "cough", "headache"]},
            headers=user_auth_headers,
        )
        assert resp.status_code in [200, 400], f"Unexpected status: {resp.status_code}: {resp.text}"

    def test_INT_13_prediction_history(self, user_auth_headers):
        """INT_13: Prediction history -> 200"""
        resp = requests.get(f"{BASE_URL}/api/prediction/history/", headers=user_auth_headers)
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    def test_INT_14_prediction_blocked_without_auth(self):
        """INT_14: Prediction blocked without auth -> 401/403"""
        resp = requests.post(
            f"{BASE_URL}/api/prediction/predict/",
            json={"symptoms": ["fever"]},
        )
        assert resp.status_code in [401, 403], f"Expected 401/403, got {resp.status_code}"


# ─────────────────────────────────────────────────
# MODULE 5: Consultation
# ─────────────────────────────────────────────────

class TestConsultation:
    def test_INT_15_consultation_history(self, user_auth_headers):
        """INT_15: Consultation history -> 200/404"""
        resp = requests.get(f"{BASE_URL}/api/consultation/history/", headers=user_auth_headers)
        assert resp.status_code in [200, 404], f"Expected 200/404, got {resp.status_code}"

    def test_INT_16_payment_history(self, admin_auth_headers):
        """INT_16: Payment history (admin) -> 200/404"""
        resp = requests.get(f"{BASE_URL}/api/consultation/payments/", headers=admin_auth_headers)
        assert resp.status_code in [200, 404], f"Expected 200/404, got {resp.status_code}"

    def test_INT_17_consultation_blocked_without_token(self):
        """INT_17: Consultation blocked without token -> 401/403"""
        resp = requests.get(f"{BASE_URL}/api/consultation/history/")
        assert resp.status_code in [401, 403], f"Expected 401/403, got {resp.status_code}"


# ─────────────────────────────────────────────────
# MODULE 6: Admin Dashboard
# ─────────────────────────────────────────────────

class TestAdminDashboard:
    def test_INT_18_admin_gets_dashboard_stats(self, admin_auth_headers):
        """INT_18: Admin gets dashboard stats -> 200 with total_patients etc."""
        resp = requests.get(f"{BASE_URL}/api/users/admin-dashboard/", headers=admin_auth_headers)
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        data = resp.json()
        # At least one expected metric key should be present
        expected_keys = ["total_patients", "total_doctors", "total_users", "total_consultations"]
        found = [k for k in expected_keys if k in data]
        assert len(found) > 0, f"No expected stat keys found in response: {list(data.keys())}"

    def test_INT_19_admin_gets_all_users(self, admin_auth_headers):
        """INT_19: Admin gets all users -> 200"""
        resp = requests.get(f"{BASE_URL}/api/users/all/", headers=admin_auth_headers)
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    def test_INT_20_manage_nonexistent_user(self, admin_auth_headers):
        """INT_20: Manage non-existent user -> 404"""
        resp = requests.get(f"{BASE_URL}/api/users/manage/999999/", headers=admin_auth_headers)
        assert resp.status_code == 404, f"Expected 404 for non-existent user, got {resp.status_code}"


# ─────────────────────────────────────────────────
# MODULE 7: Performance
# ─────────────────────────────────────────────────

class TestPerformance:
    def test_INT_21_login_under_10_seconds(self):
        """INT_21: Login under 10 seconds"""
        start = time.time()
        resp = requests.post(LOGIN_URL, json={"email": VALID_EMAIL, "password": VALID_PASSWORD})
        elapsed = time.time() - start
        assert elapsed < 10, f"Login took {elapsed:.2f}s — exceeds 10s limit"
        assert resp.status_code == 200

    def test_INT_22_doctors_list_under_10_seconds(self, user_auth_headers):
        """INT_22: Doctors list under 10 seconds"""
        start = time.time()
        resp = requests.get(f"{BASE_URL}/api/users/doctors/", headers=user_auth_headers)
        elapsed = time.time() - start
        assert elapsed < 10, f"Doctors list took {elapsed:.2f}s — exceeds 10s limit"
        assert resp.status_code == 200
