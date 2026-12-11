"""Result types returned by the DataDome generate_* methods of Session and SessionAsync.

Each method returns one of these instead of a tuple or a bare string, so fields
the API adds later become new attributes rather than breaking changes.
"""

from dataclasses import dataclass
from typing import Dict, Optional

# The Accept-CH client hint headers for the device a payload was generated for,
# keyed by lowercase header name, values ready to send verbatim (already
# serialized the way Chrome sends them; do not re-quote). Send sec-ch-ua,
# sec-ch-ua-mobile and sec-ch-ua-platform on every request, and any other hint
# only if the site asked for it in its Accept-CH response header. None when the
# API returned none.
ClientHints = Optional[Dict[str, str]]

__all__ = [
    "ClientHints", "DataDomeInterstitialResult", "DataDomeSliderResult", "DataDomeTagsResult",
]


def _client_hints(data: dict) -> ClientHints:
    # The API answers an empty object when it has no hints; None says so more plainly.
    return data.get("headers") or None


@dataclass
class DataDomeInterstitialResult:
    """Returned by generate_interstitial_payload."""
    payload: str
    """The body to POST to https://geo.captcha-delivery.com/interstitial/."""
    client_hints: ClientHints = None


@dataclass
class DataDomeSliderResult:
    """Returned by generate_slider_payload."""
    payload: str
    """The URL to GET for a solved datadome cookie."""
    client_hints: ClientHints = None


@dataclass
class DataDomeTagsResult:
    """Returned by generate_tags_payload."""
    payload: str
    """The tags payload to POST to DataDome's collector."""
    client_hints: ClientHints = None
