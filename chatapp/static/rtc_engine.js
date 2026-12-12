// STEP 1: Client aur WebRTC call ki central state
const state = {
    ws: null,
    currentUser: "",
    onlineUsers: [],
    callStatus: "idle", // "idle" | "calling" | "ringing" | "connected"
    peerId: null,
    mode: "audio", // "audio" | "video"
    pc: null,
    localStream: null,
    pendingOffer: null,
    pendingIce: [],
    muted: false,
    camOff: false,
};

const RTC_CONFIG = {
    iceServers: [
        { urls: "stun:stun.l.google.com:19302" },
        { urls: "stun:stun1.l.google.com:19302" },
    ],
};

// STEP 2: DOM references ek jagah collect karte hain
const dom = {
    joinScreen: document.getElementById("join-screen"),
    chatScreen: document.getElementById("chat-screen"),
    onlineBar: document.getElementById("online-bar"),
    callBanner: document.getElementById("call-banner"),
    videoStage: document.getElementById("video-stage"),
    callHud: document.getElementById("call-hud"),
    localVideo: document.getElementById("localVideo"),
    remoteVideo: document.getElementById("remoteVideo"),
    remoteAudio: document.getElementById("remoteAudio"),
    usernameInput: document.getElementById("usernameInput"),
    joinBtn: document.getElementById("joinBtn"),
    messageForm: document.getElementById("messageForm"),
    messageInput: document.getElementById("messageText"),
    sendBtn: document.getElementById("sendBtn"),
    statusBadge: document.getElementById("status-badge"),
    messagesList: document.getElementById("messages"),
};

// STEP 3: WebSocket connection aur incoming event router
function connectSocket(username) {
    state.currentUser = username;
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws/${encodeURIComponent(username)}`;

    const ws = new WebSocket(wsUrl);
    state.ws = ws;

    ws.onopen = () => {
        dom.statusBadge.textContent = `Online as ${username}`;
        dom.statusBadge.classList.add("online");
        dom.joinScreen.style.display = "none";
        dom.onlineBar.style.display = "flex";
        dom.chatScreen.style.display = "flex";
        dom.messageInput.disabled = false;
        dom.sendBtn.disabled = false;
        dom.messageInput.focus();
    };

    ws.onmessage = async (event) => {
        const payload = JSON.parse(event.data);
        await routeIncomingPayload(payload);
    };

    ws.onclose = () => {
        dom.statusBadge.textContent = "Disconnected";
        dom.statusBadge.classList.remove("online");
        dom.messageInput.disabled = true;
        dom.sendBtn.disabled = true;
        cleanupCallState();
        appendSystem("Connection closed.");
    };
}

async function routeIncomingPayload(payload) {
    switch (payload.type) {
        case "chat":
            appendChat(payload);
            break;
        case "system":
            appendSystem(payload.text);
            break;
        case "error":
            appendSystem(payload.message || "The message could not be sent.");
            break;
        case "users":
            state.onlineUsers = payload.users || [];
            renderOnlineUsers();
            break;
        case "call-offer":
            await onCallOffer(payload);
            break;
        case "call-answer":
            await onCallAnswer(payload);
            break;
        case "ice-candidate":
            await onIceCandidate(payload);
            break;
        case "call-end":
            appendSystem(`Call with ${payload.from} ended.`);
            cleanupCallState();
            break;
        case "call-error":
            appendSystem(payload.message || "Call failed.");
            cleanupCallState();
            break;
        default:
            break;
    }
}

function sendSignal(data) {
    if (state.ws && state.ws.readyState === WebSocket.OPEN) {
        state.ws.send(JSON.stringify(data));
    }
}

// STEP 4: Media stream aur RTCPeerConnection setup
async function acquireMedia(mode) {
    const isVideo = mode === "video";
    const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
        video: isVideo,
    });
    state.localStream = stream;

    if (isVideo) {
        dom.videoStage.style.display = "block";
        dom.localVideo.srcObject = stream;
    }
    return stream;
}

function buildPeerConnection(peerId) {
    const pc = new RTCPeerConnection(RTC_CONFIG);

    state.localStream.getTracks().forEach((track) => {
        pc.addTrack(track, state.localStream);
    });

    pc.ontrack = (event) => {
        const [remoteStream] = event.streams;
        if (!remoteStream) return;
        if (state.mode === "video") {
            dom.remoteVideo.srcObject = remoteStream;
        } else {
            dom.remoteAudio.srcObject = remoteStream;
        }
    };

    pc.onicecandidate = (event) => {
        if (event.candidate) {
            sendSignal({
                type: "ice-candidate",
                target: peerId,
                candidate: event.candidate,
            });
        }
    };

    pc.onconnectionstatechange = () => {
        if (pc.connectionState === "connected") {
            state.callStatus = "connected";
            dom.callHud.textContent = `Connected • ${state.mode.toUpperCase()}`;
            renderCallControls(`In ${state.mode} call with ${peerId}`);
        } else if (["disconnected", "failed", "closed"].includes(pc.connectionState)) {
            cleanupCallState();
        }
    };

    return pc;
}

async function flushPendingIce() {
    if (!state.pc || !state.pc.remoteDescription) return;
    while (state.pendingIce.length > 0) {
        const candidate = state.pendingIce.shift();
        await state.pc.addIceCandidate(new RTCIceCandidate(candidate));
    }
}

// STEP 5: Outgoing aur incoming call handshake methods
async function startCall(targetUser, mode = "audio") {
    if (state.callStatus !== "idle" || !targetUser) return;

    try {
        state.peerId = targetUser;
        state.mode = mode;
        state.callStatus = "calling";
        dom.callHud.textContent = `Calling ${targetUser}...`;
        renderOnlineUsers();
        renderCallControls(`Calling ${targetUser} (${mode})...`);

        await acquireMedia(mode);
        state.pc = buildPeerConnection(targetUser);

        const offer = await state.pc.createOffer();
        await state.pc.setLocalDescription(offer);

        sendSignal({
            type: "call-offer",
            target: targetUser,
            mode,
            offer,
        });
    } catch {
        appendSystem(
            mode === "video"
                ? "Camera or microphone permission unavailable."
                : "Microphone permission unavailable."
        );
        cleanupCallState();
    }
}

async function onCallOffer(payload) {
    if (state.callStatus !== "idle") {
        sendSignal({ type: "call-end", target: payload.from });
        return;
    }

    state.peerId = payload.from;
    state.mode = payload.mode || "audio";
    state.callStatus = "ringing";
    state.pendingOffer = payload.offer;
    state.pendingIce = [];
    renderOnlineUsers();

    dom.callBanner.style.display = "flex";
    dom.callBanner.innerHTML = "";

    const label = document.createElement("span");
    label.textContent = `Incoming ${state.mode} call from ${payload.from}`;

    const actions = document.createElement("div");
    actions.className = "call-actions";

    const acceptBtn = document.createElement("button");
    acceptBtn.type = "button";
    acceptBtn.className = "btn-accept";
    acceptBtn.textContent = "Accept";
    acceptBtn.onclick = acceptCall;

    const declineBtn = document.createElement("button");
    declineBtn.type = "button";
    declineBtn.className = "btn-danger";
    declineBtn.textContent = "Decline";
    declineBtn.onclick = endCall;

    actions.append(acceptBtn, declineBtn);
    dom.callBanner.append(label, actions);
}

async function acceptCall() {
    if (!state.pendingOffer || !state.peerId) return;

    try {
        await acquireMedia(state.mode);
        state.pc = buildPeerConnection(state.peerId);

        await state.pc.setRemoteDescription(new RTCSessionDescription(state.pendingOffer));
        state.pendingOffer = null;
        await flushPendingIce();

        const answer = await state.pc.createAnswer();
        await state.pc.setLocalDescription(answer);

        sendSignal({
            type: "call-answer",
            target: state.peerId,
            answer,
        });

        state.callStatus = "calling";
        dom.callHud.textContent = `Connecting ${state.mode}...`;
        renderCallControls(`Connecting ${state.mode} with ${state.peerId}...`);
    } catch {
        appendSystem("Could not access microphone/camera to accept call.");
        endCall();
    }
}

async function onCallAnswer(payload) {
    if (!state.pc || !payload.answer) return;
    await state.pc.setRemoteDescription(new RTCSessionDescription(payload.answer));
    await flushPendingIce();
}

async function onIceCandidate(payload) {
    if (!payload.candidate) return;
    if (state.pc && state.pc.remoteDescription) {
        await state.pc.addIceCandidate(new RTCIceCandidate(payload.candidate));
    } else {
        state.pendingIce.push(payload.candidate);
    }
}

// STEP 6: Call controls aur cleanup
function toggleMute() {
    if (!state.localStream) return;
    state.muted = !state.muted;
    state.localStream.getAudioTracks().forEach((track) => {
        track.enabled = !state.muted;
    });
    const muteBtn = document.getElementById("muteBtn");
    if (muteBtn) muteBtn.textContent = state.muted ? "Unmute" : "Mute";
}

function toggleCamera() {
    if (!state.localStream || state.mode !== "video") return;
    state.camOff = !state.camOff;
    state.localStream.getVideoTracks().forEach((track) => {
        track.enabled = !state.camOff;
    });
    const camBtn = document.getElementById("camBtn");
    if (camBtn) camBtn.textContent = state.camOff ? "Cam On" : "Cam Off";
}

function endCall() {
    if (state.peerId) {
        sendSignal({ type: "call-end", target: state.peerId });
    }
    cleanupCallState();
}

function cleanupCallState() {
    if (state.pc) {
        state.pc.onicecandidate = null;
        state.pc.ontrack = null;
        state.pc.onconnectionstatechange = null;
        state.pc.close();
        state.pc = null;
    }
    if (state.localStream) {
        state.localStream.getTracks().forEach((track) => track.stop());
        state.localStream = null;
    }

    dom.localVideo.srcObject = null;
    dom.remoteVideo.srcObject = null;
    dom.remoteAudio.srcObject = null;
    dom.videoStage.style.display = "none";

    state.callStatus = "idle";
    state.peerId = null;
    state.mode = "audio";
    state.pendingOffer = null;
    state.pendingIce = [];
    state.muted = false;
    state.camOff = false;

    dom.callBanner.style.display = "none";
    dom.callBanner.innerHTML = "";
    renderOnlineUsers();
}

// STEP 7: UI rendering helpers
function renderCallControls(statusText) {
    dom.callBanner.style.display = "flex";
    dom.callBanner.innerHTML = "";

    const label = document.createElement("span");
    label.textContent = statusText;

    const actions = document.createElement("div");
    actions.className = "call-actions";

    const muteBtn = document.createElement("button");
    muteBtn.id = "muteBtn";
    muteBtn.type = "button";
    muteBtn.className = "btn-ctrl";
    muteBtn.textContent = state.muted ? "Unmute" : "Mute";
    muteBtn.onclick = toggleMute;
    actions.appendChild(muteBtn);

    if (state.mode === "video") {
        const camBtn = document.createElement("button");
        camBtn.id = "camBtn";
        camBtn.type = "button";
        camBtn.className = "btn-ctrl";
        camBtn.textContent = state.camOff ? "Cam On" : "Cam Off";
        camBtn.onclick = toggleCamera;
        actions.appendChild(camBtn);
    }

    const hangupBtn = document.createElement("button");
    hangupBtn.type = "button";
    hangupBtn.className = "btn-danger";
    hangupBtn.textContent = "Hang Up";
    hangupBtn.onclick = endCall;
    actions.appendChild(hangupBtn);

    dom.callBanner.append(label, actions);
}

function renderOnlineUsers() {
    dom.onlineBar.innerHTML = "";
    const countSpan = document.createElement("span");
    countSpan.textContent = `Online (${state.onlineUsers.length}):`;
    dom.onlineBar.appendChild(countSpan);

    const callBusy = state.callStatus !== "idle";

    state.onlineUsers.forEach((user) => {
        const pill = document.createElement("span");
        pill.className = `user-pill ${user === state.currentUser ? "me" : ""}`;

        const nameSpan = document.createElement("span");
        nameSpan.textContent = user === state.currentUser ? `${user} (You)` : user;
        pill.appendChild(nameSpan);

        if (user !== state.currentUser) {
            const audioBtn = document.createElement("button");
            audioBtn.type = "button";
            audioBtn.className = "call-mini-btn";
            audioBtn.textContent = "Audio";
            audioBtn.disabled = callBusy;
            audioBtn.onclick = () => startCall(user, "audio");

            const videoBtn = document.createElement("button");
            videoBtn.type = "button";
            videoBtn.className = "call-mini-btn video";
            videoBtn.textContent = "Video";
            videoBtn.disabled = callBusy;
            videoBtn.onclick = () => startCall(user, "video");

            pill.append(audioBtn, videoBtn);
        }

        dom.onlineBar.appendChild(pill);
    });
}

function appendChat({ sender, text, time }) {
    const isMine = sender === state.currentUser;
    const li = document.createElement("li");
    li.className = `msg ${isMine ? "mine" : "other"}`;

    const meta = document.createElement("div");
    meta.className = "msg-meta";

    const senderEl = document.createElement("span");
    senderEl.className = "sender";
    senderEl.textContent = isMine ? "You" : sender;

    const timeEl = document.createElement("span");
    timeEl.textContent = time || "";

    meta.append(senderEl, timeEl);

    const bodyEl = document.createElement("div");
    bodyEl.textContent = text;

    li.append(meta, bodyEl);
    dom.messagesList.appendChild(li);
    dom.messagesList.scrollTop = dom.messagesList.scrollHeight;
}

function appendSystem(text) {
    const li = document.createElement("li");
    li.className = "msg system";
    li.textContent = text;
    dom.messagesList.appendChild(li);
    dom.messagesList.scrollTop = dom.messagesList.scrollHeight;
}

// STEP 8: Form aur input event listeners
dom.joinBtn.addEventListener("click", () => {
    const name = dom.usernameInput.value.trim();
    if (name) connectSocket(name);
});

dom.usernameInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
        e.preventDefault();
        dom.joinBtn.click();
    }
});

dom.messageForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const text = dom.messageInput.value.trim();
    if (!text) return;
    sendSignal({ type: "chat", text });
    dom.messageInput.value = "";
    dom.messageInput.focus();
});