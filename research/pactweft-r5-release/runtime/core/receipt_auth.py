"""Offline R4 TEST_ONLY canonical SSHSIG receipt authentication.
No trust enrollment, live authority, network access or production signing.
"""
import base64
import binascii
import json
import pathlib
import re
import struct
import subprocess
import tempfile

MAX_RAW = 65536
MAX_SIGNATURE = 8192
MAX_DEPTH = 24
MAX_MEMBERS = 4096
MAX_INT = (1 << 53) - 1
NAMESPACES = frozenset({
    "pactweft-r4-ack-builder", "pactweft-r4-ack-replayer",
    "pactweft-r4-closure", "pactweft-r4-retirement", "pactweft-r4-settlement",
    "pactweft-r4-usage-builder", "pactweft-r4-usage-replayer",
})
DOMAIN_RULES = {
    "pactweft-r4-ack-builder": ("builder","ack"),
    "pactweft-r4-ack-replayer": ("replayer","ack"),
    "pactweft-r4-closure": ("replayer","closure"),
    "pactweft-r4-retirement": ("replayer","retirement"),
    "pactweft-r4-settlement": ("replayer","settlement"),
    "pactweft-r4-usage-builder": ("builder","usage"),
    "pactweft-r4-usage-replayer": ("replayer","usage"),
}
HEX = re.compile(r"[0-9a-f]{64}\Z")
ACTOR = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}\Z")
KEY = re.compile(r"ssh-ed25519 ([A-Za-z0-9+/]+={0,2})\Z")
BEGIN = b"-----BEGIN SSH SIGNATURE-----\n"
END = b"-----END SSH SIGNATURE-----\n"


class ReceiptError(ValueError):
    """Invalid/unavailable receipt evidence; never authorization."""


def require(ok, code):
    if not ok:
        raise ReceiptError(code)


def canonical_payload(payload):
    """Strict JSON subset: exact native types, bounded Nat, ASCII strings.
    Bool remains a distinct JSON type; policy must type-check each field.
    """
    require(type(payload) is dict, "PAYLOAD_OBJECT")
    count = 0

    def walk(v, depth):
        nonlocal count
        count += 1
        require(depth <= MAX_DEPTH and count <= MAX_MEMBERS, "JSON_BOUND")
        t = type(v)
        if t is dict:
            for key, item in v.items():
                require(type(key) is str and key.isascii() and 0 < len(key) <= 128, "JSON_KEY")
                walk(item, depth+1)
        elif t is list:
            for item in v:
                walk(item, depth+1)
        elif t is str:
            require(v.isascii() and len(v) <= MAX_RAW, "JSON_ASCII_STRING")
        elif t is int:
            require(0 <= v <= MAX_INT, "JSON_NAT")
        else:
            require(t is bool or v is None, "JSON_TYPE")
    walk(payload, 0)
    try:
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
                         allow_nan=False).encode("ascii")
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise ReceiptError("JSON_INVALID") from exc
    require(0 < len(raw) <= MAX_RAW, "JSON_BYTES_BOUND")
    return raw


def _unique_pairs(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "JSON_DUPLICATE_KEY")
        obj[key] = value
    return obj


def parse_payload(raw):
    """Call on input bytes before conversion to dict; no duplicate collapse."""
    require(type(raw) is bytes and 0 < len(raw) <= MAX_RAW, "JSON_BYTES_BOUND")
    try:
        obj = json.loads(raw.decode("ascii"), object_pairs_hook=_unique_pairs)
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise ReceiptError("JSON_INVALID") from exc
    require(canonical_payload(obj) == raw, "JSON_NONCANONICAL")
    return obj


def validate_public_key(public_key):
    require(type(public_key) is str, "PUBLIC_KEY_TYPE")
    m = KEY.fullmatch(public_key)
    require(m is not None, "PUBLIC_KEY_FORMAT")
    try:
        b = base64.b64decode(m.group(1), validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ReceiptError("PUBLIC_KEY_FORMAT") from exc
    expected_prefix = struct.pack(">I", 11) + b"ssh-ed25519" + struct.pack(">I", 32)
    require(len(b) == len(expected_prefix)+32 and b.startswith(expected_prefix) and
            base64.b64encode(b).decode("ascii") == m.group(1), "PUBLIC_KEY_FORMAT")
    return public_key


def _bound_payload(payload, actor, namespace):
    raw = canonical_payload(payload)
    require(type(namespace) is str and namespace in NAMESPACES, "NAMESPACE")
    require(type(actor) is str and ACTOR.fullmatch(actor), "ACTOR")
    require(type(payload.get("actor")) is str and payload["actor"] == actor, "ACTOR_BINDING")
    role,kind=DOMAIN_RULES[namespace]
    require(type(payload.get("role")) is str and payload["role"] == role, "ROLE_NAMESPACE")
    require(type(payload.get("kind")) is str and payload["kind"] == kind, "KIND_NAMESPACE")
    require(type(payload.get("occurrence")) is str and HEX.fullmatch(payload["occurrence"]), "OCCURRENCE")
    require(type(payload.get("root_id")) is str and HEX.fullmatch(payload["root_id"]), "ROOT_ID")
    require(type(payload.get("config_sha")) is str and HEX.fullmatch(payload["config_sha"]), "CONFIG_PIN")
    require(type(payload.get("epoch")) is int and 1 <= payload["epoch"] <= MAX_INT, "EPOCH_TYPE")
    return raw


def _validate_signature(signature):
    require(type(signature) is bytes and 0 < len(signature) <= MAX_SIGNATURE,
            "SIGNATURE_BOUND")
    require(signature.startswith(BEGIN) and signature.endswith(END), "SIGNATURE_ARMOR")
    body=signature[len(BEGIN):-len(END)]
    parts=body.split(b"\n")[:-1]
    require(bool(parts) and all(parts) and body.endswith(b"\n"), "SIGNATURE_ARMOR")
    try:
        data=base64.b64decode(b"".join(parts),validate=True)
    except (ValueError,binascii.Error) as exc:
        raise ReceiptError("SIGNATURE_ARMOR") from exc
    require(data.startswith(b"SSHSIG") and base64.b64encode(data)==b"".join(parts),
            "SIGNATURE_ARMOR")


def _ssh_keygen(args, *, stdin=None):
    try:
        return subprocess.run(["ssh-keygen", *args], input=stdin, capture_output=True,
                              timeout=15, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ReceiptError("OPENSSH_UNAVAILABLE") from exc


def verify_receipt(payload, signature, public_key, actor, namespace):
    """Return None only for an exact authenticated packet with supplied key pin.
    Caller still must validate key role, current epoch/lineage, revocation,
    context, occurrence, method and authorization with independent policy.
    """
    raw=_bound_payload(payload, actor, namespace)
    key=validate_public_key(public_key)
    _validate_signature(signature)
    with tempfile.TemporaryDirectory(prefix="r4-fixture-verify-") as tmp:
        p=pathlib.Path(tmp)
        allowed=p/"allowed_signers"
        allowed.write_bytes((actor+" "+key+"\n").encode("ascii"))
        sig=p/"receipt.sig"
        sig.write_bytes(signature)
        cp=_ssh_keygen(["-Y","verify","-f",str(allowed),"-I",actor,
                         "-n",namespace,"-s",str(sig)],stdin=raw)
        require(cp.returncode==0,"SIGNATURE_REJECT")
    return None


def sign_fixture(payload, private_key, namespace):
    """Synthetic fixture key only. Caller owns generation and deletion.
    Never call with production key material or a key agent identity.
    """
    actor=payload.get("actor") if type(payload) is dict else None
    raw=_bound_payload(payload,actor,namespace)
    p=pathlib.Path(private_key)
    require(p.is_file() and not p.is_symlink(),"FIXTURE_KEY_PATH")
    with tempfile.TemporaryDirectory(prefix="r4-fixture-sign-") as tmp:
        msg=pathlib.Path(tmp)/"receipt"
        msg.write_bytes(raw)
        cp=_ssh_keygen(["-Y","sign","-f",str(p),"-n",namespace,str(msg)])
        require(cp.returncode==0,"SIGN_FIXTURE_REJECT")
        signature=msg.with_suffix(".sig").read_bytes()
        _validate_signature(signature)
        return signature
