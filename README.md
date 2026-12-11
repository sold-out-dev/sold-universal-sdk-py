# Universal SDK — Python

Python SDK for **Akamai Bot Manager** (sensor data generation, pixel and SBSD challenges, sec-cpt solving and `_abck` cookie validation) and **DataDome** (interstitial, slider and tags). Sync and async clients included.

## 🔑 Getting API Access

Before using this SDK you need an API key:

1. Go to [sold-out.dev](https://sold-out.dev/), create an account and link your API key.
2. You can even ask for a **free trial** on our [Discord](https://discord.gg/NMRfsunxZ4).

## 📦 Installation

```bash
pip install sold-universal-sdk
```

## 🔧 Basic Usage

```python
from universal_sdk import Session, SensorInput

session = Session("your-api-key")

sensor_data, sensor_context = session.generate_sensor_data(SensorInput(
    # sensor input fields
))
```

Async version:

```python
from universal_sdk.session_async import SessionAsync

async with SessionAsync("your-api-key") as session:
    sensor_data, sensor_context = await session.generate_sensor_data(SensorInput(...))
```

### Session options

```python
session = Session(
    api_key="your-api-key",
    compression=True,
)
```

For drop-in compatibility with the upstream SDK, `jwt_key`, `app_key` and `app_secret` are
still accepted (positionally or by keyword) and ignored: this API authenticates with the
API key alone.

### Custom base URL

The API base url defaults to `DEFAULT_BASE_URL` (`https://sold-out.dev`). Override it with the `base_url` argument:

```python
from universal_sdk.session import DEFAULT_BASE_URL

session = Session("your-api-key", base_url="https://akamai.example.com")  # trailing slashes are stripped
print(session.base_url, DEFAULT_BASE_URL)
```

`SessionAsync` accepts the same argument.

## 🛡️ Akamai Bot Manager


### Handling Sec-Cpt Challenges

```python
from universal_sdk.akamai import SecCptChallenge

challenge = SecCptChallenge.parse(html_content)
# or: challenge = SecCptChallenge.parse_from_json(json_response)

payload = challenge.generate_sec_cpt_payload(sec_cpt_cookie)
challenge.sleep()
```

### Cookie Validation

```python
from universal_sdk.akamai import is_cookie_valid, is_cookie_invalidated

is_valid = is_cookie_valid(cookie_value, request_count)
needs_refresh = is_cookie_invalidated(cookie_value)
```


### Pixel Challenge Solving

```python
from universal_sdk import PixelInput
from universal_sdk.akamai import parse_pixel_html_var, parse_pixel_script_url, parse_pixel_script_var

html_var = parse_pixel_html_var(html_content)
script_url, post_url = parse_pixel_script_url(html_content)
script_var = parse_pixel_script_var(script_content)

pixel_data = session.generate_pixel_data(PixelInput(
    # pixel input fields
))
```

### SBSD Challenge Solving

```python
from universal_sdk import SbsdInput

# First request: send the script, keep the returned context.
sbsd_data, context = session.generate_sbsd_data(SbsdInput(
    index=0, user_agent=ua, uuid=uuid, page_url=page_url, o_cookie=o_cookie,
    script=script, accept_language=accept_language, ip=ip,
))

# Subsequent requests: send the context instead of the script.
sbsd_data, context = session.generate_sbsd_data(SbsdInput(
    index=1, user_agent=ua, uuid=uuid, page_url=page_url, o_cookie=o_cookie,
    script="", accept_language=accept_language, ip=ip, context=context,
))
```

### Script Path Parsing

```python
from universal_sdk.akamai import parse_akamai_script_path

script_path = parse_akamai_script_path(html_content)
```

## 🎯 DataDome

Solve **DataDome** interstitial pages and slider captchas, and generate tags payloads. Every DataDome method returns a
result object (`payload` plus `client_hints`), so fields the API adds later arrive without breaking your code.

### Device check link

Build the device check link from the blocked page (the response that carried the `dd` object):

```python
from universal_sdk import parse_interstitial_device_check_link, parse_slider_device_check_link

device_link = parse_interstitial_device_check_link(blocked_html, datadome_cookie, referer)
# or, for a captcha: parse_slider_device_check_link(blocked_html, datadome_cookie, referer)
# GET device_link with your own client and keep the body as html
```

### Challenge bundle

DataDome serves the challenge bundle either inlined in the page or with a `<script defer src="...">` tag, switching per
request, so check every challenge page:

```python
from universal_sdk import parse_challenge_script_url

script = ""
script_url = parse_challenge_script_url(html)
if script_url is not None:
    script = your_client.get(script_url).text  # same client, proxy and headers as the challenge page
```

Pass the bundle as `script`. The SDK sends only its sha256 first and the bundle itself only when the API has not seen
it yet, so a bundle crosses the network once for every client, not once per solve.

### Interstitial

```python
from universal_sdk import DataDomeInterstitialInput

result = session.generate_interstitial_payload(DataDomeInterstitialInput(
    user_agent=user_agent,
    device_link=device_link,
    html=html,
    accept_language=accept_language,
    ip=ip,
    script=script,
))

# POST result.payload to https://geo.captcha-delivery.com/interstitial/
```

### Slider

```python
from universal_sdk import DataDomeSliderInput

result = session.generate_slider_payload(DataDomeSliderInput(
    user_agent=user_agent,
    device_link=device_link,
    html=html,
    puzzle=puzzle_b64,  # the .jpg image, base64 encoded
    piece=piece_b64,    # the .frag.png image, base64 encoded
    parent_url=parent_url,
    accept_language=accept_language,
    ip=ip,
    script=script,
))

# GET result.payload (the check URL)
```

### Tags

```python
from universal_sdk import DataDomeTagsInput

result = session.generate_tags_payload(DataDomeTagsInput(
    user_agent=user_agent,
    ddk=ddk,                # the site key, from the /js/ request
    referer=referer,
    tags_type="ch",         # "ch" the first time, "le" the second
    version=version,        # the ddv form field
    accept_language=accept_language,
    ip=ip,
    cid=datadome_cookie,
))

# POST result.payload to DataDome's collector
```

### HTTP/1.1 (`h1`)

`h1` is an optional field specific to this API (code written for the upstream SDK never sends it, and works
unchanged). Set `h1=True` on `DataDomeInterstitialInput` or `DataDomeSliderInput` when your connection to
`geo.captcha-delivery.com` speaks HTTP/1.1: some exits answer in it, and the payload POST then goes over it too. The
payload then declares `http/1.1` instead of `h2`, so it matches the connection that carries it. Leave it unset on
HTTP/2, which is what its absence means.

### Client hints

`result.client_hints` holds the Accept-CH headers of the device the payload was generated for, keyed by lowercase
header name and ready to send verbatim. Send `sec-ch-ua`, `sec-ch-ua-mobile` and `sec-ch-ua-platform` on every
request, and any other hint only if the site asked for it in its `Accept-CH` response header:

```python
always = {"sec-ch-ua", "sec-ch-ua-mobile", "sec-ch-ua-platform"}
requested = {h.strip().lower() for h in response.headers.get("accept-ch", "").split(",") if h.strip()}
hints = {name: value for name, value in (result.client_hints or {}).items() if name in always | requested}
```

## 📄 License

MIT — see [LICENSE](LICENSE).

---

Fork of the Hyper Solutions SDK, trimmed down to the Akamai part and pointed at our own API.
