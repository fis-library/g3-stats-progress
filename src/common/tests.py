"""Pruebas del JWT. Los tokens se firman aquí: no hace falta levantar Auth ni MongoDB."""

from datetime import UTC, datetime, timedelta

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIRequestFactory

from src.common.authentication import BearerAuthentication

API = "/api/v1/stats-progress"
USER_ID = "675f1a2b3c4d5e6f7a8b9c01"

PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PUBLIC_PEM = (
    PRIVATE_KEY.public_key()
    .public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    .decode()
)


def make_token(key=PRIVATE_KEY, algorithm="RS256", without=None, **claims):
    now = datetime.now(UTC)
    payload = {
        "sub": USER_ID,
        "username": "ana",
        "roles": ["user"],
        "iss": "buks-auth",
        "aud": "buks",
        "iat": now,
        "exp": now + timedelta(minutes=15),
        **claims,
    }
    payload.pop(without, None)
    return jwt.encode(payload, key, algorithm=algorithm)


@override_settings(JWT_PUBLIC_KEY=PUBLIC_PEM, ALLOW_DUMMY_TOKEN=True)
class AuthenticationTests(SimpleTestCase):
    def get(self, path, token=None):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        return self.client.get(f"{API}{path}", headers=headers)

    def assert_unauthorized(self, response):
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "UNAUTHORIZED")

    def test_health_and_docs_are_public(self):
        for path in ("/health/", "/docs/", "/openapi.json/"):
            with self.subTest(path):
                self.assertEqual(self.get(path).status_code, 200)

    def test_every_other_route_needs_a_token(self):
        for path in ("/progress/", "/progress/1", "/statistics/"):
            with self.subTest(path):
                self.assert_unauthorized(self.get(path))
                self.assertEqual(self.get(path, make_token()).status_code, 200)

    def test_token_identifies_the_user(self):
        request = APIRequestFactory().get("/", headers={"Authorization": f"Bearer {make_token()}"})
        user, _ = BearerAuthentication().authenticate(request)
        self.assertEqual(user.id, USER_ID)

    def test_invalid_tokens_are_rejected(self):
        tokens = {
            "caducado": make_token(exp=datetime.now(UTC) - timedelta(minutes=1)),
            "otro emisor": make_token(iss="otro"),
            "otra audiencia": make_token(aud="otra"),
            "otra clave": make_token(key=OTHER_KEY),
            "otro algoritmo": make_token(key="x" * 32, algorithm="HS256"),
            "sin usuario": make_token(without="sub"),
            "no es un JWT": "basura",
            "dummy sin usuario": "dummy-",
        }
        for name, token in tokens.items():
            with self.subTest(name):
                self.assert_unauthorized(self.get("/progress/", token))

    def test_dummy_token_only_works_outside_production(self):
        self.assertEqual(self.get("/progress/", "dummy-ana").status_code, 200)
        with override_settings(ALLOW_DUMMY_TOKEN=False):
            self.assert_unauthorized(self.get("/progress/", "dummy-ana"))

    def test_validation_errors_use_the_common_format(self):
        response = self.get("/statistics/?period=decade", make_token())
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "VALIDATION_ERROR")
