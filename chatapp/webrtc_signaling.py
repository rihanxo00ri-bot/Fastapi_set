from manger import ConnectionManager

# All WebRTC signaling event types we support
SIGNAL_TYPES = {
    "call-offer",      # Caller initiates call with SDP offer
    "call-answer",     # Callee accepts call with SDP answer
    "ice-candidate",   # Both peers exchange network routes
    "call-end",        # Either side hangs up or declines
}


async def handle_webrtc_signal(
    sender_id: str,
    payload: dict,
    manager: ConnectionManager,
) -> bool:
    """
    Routes WebRTC signaling packets from `sender_id` to `payload['target']`.
    Returns True if the message was a WebRTC signal, False otherwise.
    """
    msg_type = payload.get("type")
    if msg_type not in SIGNAL_TYPES:
        return False

    target_user = payload.get("target")
    if not target_user:
        return True

    # Stamp who sent the signal so the receiver knows who is calling
    forwarded_payload = {
        **payload,
        "from": sender_id,
    }

    delivered = await manager.send_personal_json(target_user, forwarded_payload)

    # If the target user went offline, let the caller know immediately
    if not delivered and msg_type == "call-offer":
        await manager.send_personal_json(sender_id, {
            "type": "call-error",
            "message": f"{target_user} is not available.",
        })

    return True