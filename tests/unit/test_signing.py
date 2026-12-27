# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""FR-10, FR-12: signatures of inbound and outbound webhooks. Owner: Nurbol."""
import pytest

from paybridge.notifications.signing import InvalidSignature, sign, verify

SECRET, BODY, NOW = "whsec_test", b'{"id":"evt_1"}', 1_800_000_000


def test_valid_signature_is_accepted():
    verify(SECRET, BODY, sign(SECRET, BODY, NOW), now=NOW + 299)


def test_known_value():
    # computed independently: printf '1800000000.{"id":"evt_1"}' | openssl dgst -sha256 -hmac whsec_test
    assert sign(SECRET, BODY, NOW) == "t=1800000000,v1=45705be2a45ab5acdd1395cc695e9e7073125385ec24194921c401dff44176f8"


def test_second_signature_is_accepted_during_secret_rotation():
    good = sign(SECRET, BODY, NOW).split("v1=")[1]
    verify(SECRET, BODY, f"t={NOW},v1={'0' * 64},v1={good}", now=NOW)


@pytest.mark.parametrize("i", range(100))
def test_metric_m4_tampered_body_is_rejected(i):
    header = sign(SECRET, BODY, NOW)
    tampered = bytearray(BODY)
    tampered[i % len(BODY)] ^= 1 + i % 7
    with pytest.raises(InvalidSignature):
        verify(SECRET, bytes(tampered), header, now=NOW)


@pytest.mark.parametrize("header", [
    None, "", "v1=abc", f"t={NOW}", "t=abc,v1=00", f"t={NOW},v1=é", f"t={NOW},t={NOW},v1=00",
    sign("other_secret", BODY, NOW),
    sign(SECRET, BODY, NOW - 301),  # replay of an old request
])
def test_bad_headers_are_rejected(header):
    with pytest.raises(InvalidSignature):
        verify(SECRET, BODY, header, now=NOW)
