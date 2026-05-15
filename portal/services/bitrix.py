from dataclasses import dataclass
from typing import Mapping
from urllib.parse import urlparse

import requests
from django.conf import settings


class BitrixAuthError(RuntimeError):
    pass


@dataclass(frozen=True)
class BitrixLaunch:
    auth_id: str
    refresh_id: str
    domain: str
    member_id: str


@dataclass(frozen=True)
class BitrixProfile:
    bitrix_user_id: int
    login: str = ""
    first_name: str = ""
    last_name: str = ""
    email: str = ""


def extract_launch(data: Mapping[str, str]) -> BitrixLaunch:
    auth_id = data.get("AUTH_ID") or data.get("auth[access_token]") or data.get("access_token")
    refresh_id = data.get("REFRESH_ID") or data.get("auth[refresh_token]") or data.get("refresh_token")
    domain = data.get("DOMAIN") or data.get("domain") or data.get("auth[domain]")
    member_id = data.get("member_id") or data.get("MEMBER_ID") or data.get("auth[member_id]")

    missing = [
        name
        for name, value in {
            "AUTH_ID": auth_id,
            "DOMAIN": domain,
            "member_id": member_id,
        }.items()
        if not value
    ]
    if missing:
        raise BitrixAuthError(f"Missing Bitrix launch fields: {', '.join(missing)}")

    return BitrixLaunch(
        auth_id=str(auth_id),
        refresh_id=str(refresh_id or ""),
        domain=normalize_domain(str(domain)),
        member_id=str(member_id),
    )


def normalize_domain(domain: str) -> str:
    parsed = urlparse(domain if "://" in domain else f"//{domain}")
    host = parsed.netloc or parsed.path
    if not host:
        raise BitrixAuthError("Empty Bitrix domain")
    return host.strip("/")


class BitrixClient:
    def __init__(self, launch: BitrixLaunch):
        self.launch = launch

    def profile(self) -> BitrixProfile:
        result = self.call("profile")
        raw_user_id = result.get("ID")
        if raw_user_id is None:
            raise BitrixAuthError("Bitrix profile response does not contain user ID")

        return BitrixProfile(
            bitrix_user_id=int(raw_user_id),
            login=str(result.get("LOGIN") or ""),
            first_name=str(result.get("NAME") or ""),
            last_name=str(result.get("LAST_NAME") or ""),
            email=str(result.get("EMAIL") or ""),
        )

    def call(self, method: str, params: dict | None = None) -> dict:
        rest_domain = settings.BITRIX_REST_DOMAIN_OVERRIDES.get(
            self.launch.domain,
            self.launch.domain,
        )
        url = f"{settings.BITRIX_REST_SCHEME}://{rest_domain}/rest/{method}.json"
        payload = {"auth": self.launch.auth_id}
        if params:
            payload.update(params)

        headers = {}
        if rest_domain != self.launch.domain:
            headers["Host"] = self.launch.domain

        try:
            response = requests.post(
                url,
                data=payload,
                headers=headers,
                timeout=settings.BITRIX_REST_TIMEOUT,
            )
            response.raise_for_status()
            body = response.json()
        except requests.RequestException as exc:
            raise BitrixAuthError(f"Bitrix REST request failed: {exc}") from exc
        except ValueError as exc:
            raise BitrixAuthError("Bitrix REST response is not JSON") from exc

        if "error" in body:
            description = body.get("error_description") or body["error"]
            raise BitrixAuthError(f"Bitrix REST error: {description}")

        result = body.get("result")
        if not isinstance(result, dict):
            raise BitrixAuthError("Bitrix REST response does not contain object result")
        return result
