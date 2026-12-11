"""Shared utility functions for both sync and async Session classes."""

import hashlib
from typing import Any, Dict, Optional


def build_headers(api_key: str) -> Dict[str, str]:
    """
    Builds the headers dictionary used for every API request.

    Args:
        api_key (str): The API key for authentication

    Returns:
        Dict[str, str]: Headers dictionary with all required authentication headers

    Raises:
        ValueError: If api_key is not provided
    """
    if not api_key:
        raise ValueError("Missing API key")

    return {
        'Content-Type': 'application/json',
        'X-Api-Key': api_key,
    }


def validate_response(response_data: dict, status_code: int) -> None:
    """
    Validates the API response and raises exceptions if there are errors.

    Args:
        response_data (dict): The parsed JSON response
        status_code (int): The HTTP status code

    Raises:
        Exception: If there's an error in the response or status code is not 200
    """
    if "error" in response_data and response_data["error"]:
        raise Exception(f"API returned with error: {response_data['error']}")

    if status_code != 200:
        raise Exception(f"API returned with status code: {status_code}")


def script_hash(script: str) -> str:
    """
    Returns the hash the API identifies a challenge script by: the lowercase hex sha256 of the script's UTF-8 bytes,
    exactly as the site served it.
    """
    return hashlib.sha256(script.encode('utf-8')).hexdigest()


def with_script_hash(payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Returns a copy of payload with its script replaced by a "scriptHash" field, or None when payload has no script.
    The hash stays out of the public input types, so callers always pass the script.
    """
    script = payload.get('script')
    if not script:
        return None
    hashed = {key: value for key, value in payload.items() if key != 'script'}
    hashed['scriptHash'] = script_hash(script)
    return hashed


def is_script_required(response_data: Any, status_code: int) -> bool:
    """
    Reports whether the API answered that it has not seen a script hash yet and needs the script itself.

    Both spellings of that answer are accepted: "script_required", and "no cached script for this hash: ...".
    """
    if status_code != 422 or not isinstance(response_data, dict):
        return False
    error = str(response_data.get('error') or '')
    return error == 'script_required' or error.startswith('no cached script')
