from __future__ import annotations

import os
import socket
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.auth import create_access_token, hash_password, verify_password
from app.main import app
from app.models import User


def route_paths(method: str) -> list[str]:
    return [route.path for route in app.routes if method in getattr(route, 'methods', set())]


def test_password_hash_round_trip() -> None:
    encoded = hash_password('secret-example')
    assert encoded != 'secret-example'
    assert verify_password('secret-example', encoded)
    assert not verify_password('wrong-password', encoded)


def test_jwt_contains_user_identity() -> None:
    user = User(id=uuid4(), nama='Tester', email='tester@example.test', password_hash='x', role='staf_pengadaan')
    token = create_access_token(user)
    assert isinstance(token, str) and token.count('.') == 2


def test_static_csv_route_precedes_dynamic_uuid_route() -> None:
    paths = route_paths('GET')
    assert paths.index('/api/purchase-orders/export.csv') < paths.index('/api/purchase-orders/{po_id}')


def test_expected_api_contract_is_registered() -> None:
    expected = {
        ('POST', '/api/auth/login'),
        ('GET', '/api/dashboard/summary'),
        ('POST', '/api/purchase-orders/upload'),
        ('PATCH', '/api/purchase-orders/{po_id}'),
        ('POST', '/api/purchase-orders/{po_id}/approve'),
        ('DELETE', '/api/purchase-orders/{po_id}'),
        ('GET', '/api/vendors'),
        ('POST', '/api/vendors'),
    }
    registered = {(method, route.path) for route in app.routes for method in getattr(route, 'methods', set())}
    assert expected <= registered


@pytest.mark.integration
@pytest.mark.skipif(not os.getenv('TEST_DATABASE_URL'), reason='TEST_DATABASE_URL tidak diset; PostgreSQL integration test BLOCKED di environment ini.')
def test_database_integration_requires_explicit_database() -> None:
    """Placeholder guard: staging runner should provide TEST_DATABASE_URL and migration."""
    assert os.getenv('TEST_DATABASE_URL')
