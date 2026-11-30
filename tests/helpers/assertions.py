from typing import Literal, overload

import httpx


@overload
def verify_json_response(
    response: httpx.Response,
    key: str,
    expected_value: str | int,
    *,
    return_json: Literal[True],
    expected_status: int = 200,
) -> dict[str, object]: ...


@overload
def verify_json_response(
    response: httpx.Response,
    key: str,
    expected_value: str | int,
    *,
    return_json: Literal[False] = False,
    expected_status: int = 200,
) -> None: ...


def verify_json_response(
    response: httpx.Response,
    key: str,
    expected_value: str | int,
    *,
    return_json: bool = False,
    expected_status: int = 200,
) -> dict[str, object] | None:
    assert response.status_code == expected_status, (
        f"Expected HTTP {expected_status}, got {response.status_code}: {response.text}"
    )
    body: dict[str, object] = response.json()
    if return_json:
        return body
    assert body[key] == expected_value, (
        f"Expected {key}={expected_value!r}, got {body.get(key)!r}"
    )
    return None
