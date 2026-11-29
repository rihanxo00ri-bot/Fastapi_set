from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from fastapi.responses import HTMLResponse
from manger import ConnectionManager
from webrtc_signaling import handle_webrtc_signal

app = FastAPI()
manager = ConnectionManager()

#mount static dict
app.mount('/static',StaticFiles(directory='static'),name='static')

#config the html dict

templates=Jinja2Templates(directory='temp')



@app.get("/health")
def health():
    return {
        "Health": "Good",
        "status": "200",
        "server": "Live",
    }


html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>RIhanChats</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }

        body {
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 16px;
            overflow: hidden;
            position: relative;
            color: #f8fafc;
            background: linear-gradient(
                -45deg,
                #064e3b,
                #713f12,
                #831843,
                #7f1d1d,
                #1e3a8a,
                #0f172a
            );
            background-size: 400% 400%;
            animation: gradientFlow 14s ease infinite;
        }

        @keyframes gradientFlow {
            0%   { background-position: 0% 50%; }
            50%  { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        .bg-shapes {
            position: fixed;
            inset: 0;
            overflow: hidden;
            pointer-events: none;
            z-index: 0;
        }

        .orb {
            position: absolute;
            border-radius: 50%;
            filter: blur(55px);
            opacity: 0.55;
            mix-blend-mode: screen;
        }

        .orb-1 {
            width: 300px;
            height: 300px;
            top: -60px;
            left: -60px;
            animation: floatOne 12s ease-in-out infinite alternate, hueCycle 10s linear infinite;
        }

        .orb-2 {
            width: 280px;
            height: 280px;
            bottom: -70px;
            right: -50px;
            animation: floatTwo 15s ease-in-out infinite alternate, hueCycle 13s linear infinite reverse;
        }

        .orb-3 {
            width: 220px;
            height: 220px;
            top: 42%;
            left: 55%;
            animation: floatThree 11s ease-in-out infinite alternate, hueCycle 9s linear infinite;
        }

        @keyframes floatOne {
            0%   { transform: translate(0, 0) scale(1); }
            100% { transform: translate(140px, 110px) scale(1.25); }
        }

        @keyframes floatTwo {
            0%   { transform: translate(0, 0) scale(1.1); }
            100% { transform: translate(-150px, -120px) scale(0.9); }
        }

        @keyframes floatThree {
            0%   { transform: translate(-60px, 40px) rotate(0deg); }
            100% { transform: translate(90px, -90px) rotate(180deg); }
        }

        @keyframes hueCycle {
            0%   { background: #86efac; }
            20%  { background: #fde047; }
            40%  { background: #f472b6; }
            60%  { background: #f87171; }
            80%  { background: #60a5fa; }
            100% { background: #86efac; }
        }

        .chat-card {
            position: relative;
            z-index: 1;
            width: 100%;
            max-width: 480px;
            height: 650px;
            max-height: 92vh;
            background: rgba(15, 23, 42, 0.78);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1.5px solid rgba(255, 255, 255, 0.14);
            border-radius: 22px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            box-shadow: 0 24px 50px rgba(0, 0, 0, 0.5);
            animation: cardEntrance 0.55s cubic-bezier(0.22, 1, 0.36, 1);
        }

        @keyframes cardEntrance {
            from { opacity: 0; transform: translateY(18px) scale(0.97); }
            to   { opacity: 1; transform: translateY(0) scale(1); }
        }

        .header {
            padding: 14px 18px;
            background: rgba(15, 23, 42, 0.85);
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
        }

        .header h1 {
            font-size: 1.12rem;
            font-weight: 800;
            background: linear-gradient(90deg, #60a5fa, #f472b6, #f87171);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            white-space: nowrap;
        }

        .status {
            font-size: 0.75rem;
            font-weight: 600;
            padding: 5px 11px;
            border-radius: 999px;
            background: rgba(51, 65, 85, 0.8);
            color: #cbd5e1;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            max-width: 150px;
        }

        .status.online {
            background: rgba(6, 78, 59, 0.85);
            color: #6ee7b7;
            border: 1px solid #10b981;
        }

        .online-bar {
            display: none;
            padding: 8px 16px;
            background: rgba(30, 41, 59, 0.65);
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            gap: 8px;
            flex-wrap: wrap;
            align-items: center;
            font-size: 0.76rem;
            color: #cbd5e1;
            font-weight: 600;
        }

        .user-pill {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.15);
            color: #f1f5f9;
            padding: 4px 10px;
            border-radius: 999px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            animation: popIn 0.25s ease;
        }

        .user-pill.me {
            border-color: #3b82f6;
            background: rgba(37, 99, 235, 0.25);
            color: #93c5fd;
        }

        .call-mini-btn {
            background: linear-gradient(135deg, #22c55e, #10b981);
            color: #ffffff;
            border: none;
            border-radius: 999px;
            padding: 3px 9px;
            font-size: 0.72rem;
            font-weight: 700;
            cursor: pointer;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .call-mini-btn.video {
            background: linear-gradient(135deg, #3b82f6, #ec4899);
        }
        .call-mini-btn:hover { transform: scale(1.06); }
        .call-mini-btn:disabled { background: #475569; color: #94a3b8; transform: none; cursor: not-allowed; }

        /* Call Banner */
        #call-banner {
            display: none;
            padding: 10px 16px;
            background: linear-gradient(90deg, rgba(30, 58, 138, 0.9), rgba(131, 24, 67, 0.9));
            border-bottom: 1px solid rgba(147, 197, 253, 0.4);
            color: #f8fafc;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            font-size: 0.84rem;
        }

        .call-actions { display: flex; gap: 6px; flex-shrink: 0; }
        .btn-accept { background: #16a34a; color: #ffffff; padding: 6px 12px; font-size: 0.78rem; }
        .btn-accept:hover { background: #15803d; }
        .btn-danger { background: #ef4444; color: #ffffff; padding: 6px 12px; font-size: 0.78rem; }
        .btn-danger:hover { background: #dc2626; }
        .btn-ctrl {
            background: rgba(30, 41, 59, 0.9);
            color: #f8fafc;
            border: 1px solid rgba(255, 255, 255, 0.2);
            padding: 6px 10px;
            font-size: 0.78rem;
        }

        /* Video Call Stage */
        #video-stage {
            display: none;
            position: relative;
            width: 100%;
            height: 235px;
            background: #020617;
            border-bottom: 1px solid rgba(255, 255, 255, 0.14);
            flex-shrink: 0;
        }

        #remoteVideo {
            width: 100%;
            height: 100%;
            object-fit: cover;
            background: #020617;
        }

        #localVideo {
            position: absolute;
            bottom: 10px;
            right: 10px;
            width: 105px;
            height: 78px;
            object-fit: cover;
            border-radius: 12px;
            border: 2px solid rgba(255, 255, 255, 0.65);
            background: #1e293b;
            transform: scaleX(-1); /* Mirror self-view */
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.5);
        }

        #join-screen {
            padding: 28px 24px;
            display: flex;
            flex-direction: column;
            gap: 14px;
            margin: auto 0;
        }
        #join-screen h2 { font-size: 1.35rem; color: #f8fafc; }
        #join-screen p { color: #cbd5e1; font-size: 0.9rem; }

        #chat-screen {
            display: none;
            flex-direction: column;
            flex: 1;
            min-height: 0;
        }

        #messages {
            flex: 1;
            overflow-y: auto;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            list-style: none;
        }

        @keyframes popIn {
            from { opacity: 0; transform: translateY(8px) scale(0.96); }
            to   { opacity: 1; transform: translateY(0) scale(1); }
        }

        .msg {
            max-width: 80%;
            padding: 10px 14px;
            border-radius: 16px;
            font-size: 0.92rem;
            line-height: 1.4;
            word-wrap: break-word;
            white-space: pre-wrap;
            animation: popIn 0.24s cubic-bezier(0.22, 1, 0.36, 1);
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.18);
        }

        .msg-meta {
            display: flex;
            justify-content: space-between;
            gap: 12px;
            font-size: 0.72rem;
            margin-bottom: 3px;
            opacity: 0.85;
        }
        .sender { font-weight: 700; }

        .msg.mine {
            align-self: flex-end;
            background: linear-gradient(135deg, #2563eb, #ec4899);
            color: #ffffff;
            border-bottom-right-radius: 4px;
        }

        .msg.other {
            align-self: flex-start;
            background: rgba(30, 41, 59, 0.92);
            color: #f8fafc;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-bottom-left-radius: 4px;
        }

        .msg.system {
            align-self: center;
            background: rgba(30, 41, 59, 0.75);
            color: #cbd5e1;
            font-size: 0.78rem;
            font-weight: 500;
            padding: 4px 12px;
            border-radius: 999px;
            box-shadow: none;
        }

        .input-bar {
            padding: 12px 14px;
            background: rgba(15, 23, 42, 0.85);
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            display: flex;
            gap: 8px;
        }

        input {
            flex: 1;
            min-width: 0;
            padding: 10px 14px;
            border-radius: 12px;
            border: 1.5px solid rgba(255, 255, 255, 0.18);
            background: rgba(30, 41, 59, 0.9);
            color: #f8fafc;
            font-size: 0.92rem;
            outline: none;
            transition: border-color 0.2s, box-shadow 0.2s;
        }
        input:focus {
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.25);
        }

        button {
            padding: 10px 16px;
            border-radius: 12px;
            border: none;
            background: linear-gradient(135deg, #2563eb, #3b82f6);
            color: white;
            font-weight: 700;
            font-size: 0.9rem;
            cursor: pointer;
            flex-shrink: 0;
            transition: transform 0.12s ease, opacity 0.15s ease;
        }
        button:hover { transform: translateY(-1px); opacity: 0.95; }
        button:active { transform: translateY(0); }
        button:disabled { background: #475569; color: #94a3b8; transform: none; cursor: not-allowed; }
    </style>
</head>
<body>
    <div class="bg-shapes">
        <div class="orb orb-1"></div>
        <div class="orb orb-2"></div>
        <div class="orb orb-3"></div>
    </div>

    <div class="chat-card">
        <div class="header">
            <h1>RIhanChats</h1>
            <span id="status-badge" class="status">Disconnected</span>
        </div>

        <div id="online-bar" class="online-bar"></div>
        <div id="call-banner"></div>

        <!-- Video Call Stage (visible only during video calls) -->
        <div id="video-stage">
            <video id="remoteVideo" autoplay playsinline></video>
            <video id="localVideo" autoplay playsinline muted></video>
        </div>

        <div id="join-screen">
            <h2>Pick a username</h2>
            <p>Your name will appear on the messages you send in chat.</p>
            <input type="text" id="usernameInput" placeholder="e.g. Rihan" autocomplete="off" />
            <button id="joinBtn" onclick="joinChat()">Join Chat</button>
        </div>

        <div id="chat-screen">
            <ul id="messages"></ul>
            <div class="input-bar">
                <input type="text" id="messageText" placeholder="Type a message..." autocomplete="off" disabled />
                <button id="sendBtn" onclick="sendMessage()" disabled>Send</button>
            </div>
        </div>
    </div>

    <!-- Used for audio-only calls -->
    <audio id="remoteAudio" autoplay></audio>

    <script>
        let ws = null;
        let currentUser = "";
        let onlineUsers = [];

        // WebRTC state
        let peerConnection = null;
        let localStream = null;
        let activeCallPeer = null;
        let activeCallMode = "audio"; // "audio" or "video"
        let pendingOffer = null;
        let pendingIceCandidates = [];
        let isMuted = false;
        let isCamOff = false;

        const rtcConfig = {
            iceServers: [
                { urls: "stun:stun.l.google.com:19302" },
                { urls: "stun:stun1.l.google.com:19302" }
            ]
        };

        const joinScreen = document.getElementById("join-screen");
        const chatScreen = document.getElementById("chat-screen");
        const onlineBar = document.getElementById("online-bar");
        const callBanner = document.getElementById("call-banner");
        const videoStage = document.getElementById("video-stage");
        const localVideo = document.getElementById("localVideo");
        const remoteVideo = document.getElementById("remoteVideo");
        const remoteAudio = document.getElementById("remoteAudio");
        const usernameInput = document.getElementById("usernameInput");
        const messageInput = document.getElementById("messageText");
        const sendBtn = document.getElementById("sendBtn");
        const statusBadge = document.getElementById("status-badge");
        const messagesList = document.getElementById("messages");

        usernameInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") joinChat();
        });
        messageInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") sendMessage();
        });

        function joinChat() {
            const name = usernameInput.value.trim();
            if (!name) return;

            currentUser = name;
            const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
            const url = `${protocol}//${window.location.host}/ws/${encodeURIComponent(currentUser)}`;

            ws = new WebSocket(url);

            ws.onopen = () => {
                statusBadge.textContent = `Online as ${currentUser}`;
                statusBadge.classList.add("online");
                joinScreen.style.display = "none";
                onlineBar.style.display = "flex";
                chatScreen.style.display = "flex";
                messageInput.disabled = false;
                sendBtn.disabled = false;
                messageInput.focus();
            };

            ws.onmessage = async (event) => {
                const payload = JSON.parse(event.data);

                if (payload.type === "chat") {
                    appendChatMessage(payload);
                } else if (payload.type === "system") {
                    appendSystemMessage(payload.text);
                } else if (payload.type === "users") {
                    onlineUsers = payload.users;
                    renderOnlineUsers();
                } else if (payload.type === "call-offer") {
                    handleIncomingOffer(payload);
                } else if (payload.type === "call-answer") {
                    await handleIncomingAnswer(payload);
                } else if (payload.type === "ice-candidate") {
                    await handleIncomingIce(payload);
                } else if (payload.type === "call-end") {
                    appendSystemMessage(`Call with ${payload.from} ended.`);
                    cleanupCall();
                } else if (payload.type === "call-error") {
                    appendSystemMessage(payload.message);
                    cleanupCall();
                }
            };

            ws.onclose = () => {
                statusBadge.textContent = "Disconnected";
                statusBadge.classList.remove("online");
                messageInput.disabled = true;
                sendBtn.disabled = true;
                cleanupCall();
                appendSystemMessage("Connection closed.");
            };
        }

        function sendMessage() {
            const text = messageInput.value.trim();
            if (!text || !ws || ws.readyState !== WebSocket.OPEN) return;
            ws.send(JSON.stringify({ type: "chat", text }));
            messageInput.value = "";
            messageInput.focus();
        }

        // ---------------- WebRTC Audio & Video Call Functions ----------------

        function createPeerConnection(targetUser) {
            const pc = new RTCPeerConnection(rtcConfig);

            localStream.getTracks().forEach((track) => {
                pc.addTrack(track, localStream);
            });

            pc.ontrack = (event) => {
                const stream = event.streams[0];
                if (activeCallMode === "video") {
                    remoteVideo.srcObject = stream;
                } else {
                    remoteAudio.srcObject = stream;
                }
            };

            pc.onicecandidate = (event) => {
                if (event.candidate && ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({
                        type: "ice-candidate",
                        target: targetUser,
                        candidate: event.candidate
                    }));
                }
            };

            pc.onconnectionstatechange = () => {
                if (pc.connectionState === "connected") {
                    showActiveCallBanner(`In ${activeCallMode} call with ${targetUser}`);
                } else if (["disconnected", "failed", "closed"].includes(pc.connectionState)) {
                    cleanupCall();
                }
            };

            return pc;
        }

        async function startCall(targetUser, mode = "audio") {
            if (activeCallPeer) return;
            const isVideo = mode === "video";
            try {
                localStream = await navigator.mediaDevices.getUserMedia({
                    audio: true,
                    video: isVideo
                });

                activeCallPeer = targetUser;
                activeCallMode = mode;

                if (isVideo) {
                    videoStage.style.display = "block";
                    localVideo.srcObject = localStream;
                }

                renderOnlineUsers();
                showActiveCallBanner(`Calling ${targetUser} (${mode})...`);

                peerConnection = createPeerConnection(targetUser);
                const offer = await peerConnection.createOffer();
                await peerConnection.setLocalDescription(offer);

                ws.send(JSON.stringify({
                    type: "call-offer",
                    target: targetUser,
                    mode: mode,
                    offer: offer
                }));
            } catch (err) {
                appendSystemMessage(
                    isVideo
                        ? "Camera or microphone permission denied/unavailable."
                        : "Microphone permission denied or unavailable."
                );
                cleanupCall();
            }
        }

        function handleIncomingOffer(payload) {
            if (activeCallPeer) {
                ws.send(JSON.stringify({ type: "call-end", target: payload.from }));
                return;
            }
            activeCallPeer = payload.from;
            activeCallMode = payload.mode || "audio";
            pendingOffer = payload.offer;
            pendingIceCandidates = [];
            renderOnlineUsers();

            callBanner.style.display = "flex";
            callBanner.innerHTML = `
                <span>Incoming <strong>${escapeHtml(activeCallMode)}</strong> call from <strong>${escapeHtml(payload.from)}</strong></span>
                <div class="call-actions">
                    <button class="btn-accept" onclick="acceptCall()">Accept</button>
                    <button class="btn-danger" onclick="endCall()">Decline</button>
                </div>
            `;
        }

        async function acceptCall() {
            if (!pendingOffer || !activeCallPeer) return;
            const isVideo = activeCallMode === "video";
            try {
                localStream = await navigator.mediaDevices.getUserMedia({
                    audio: true,
                    video: isVideo
                });

                if (isVideo) {
                    videoStage.style.display = "block";
                    localVideo.srcObject = localStream;
                }

                peerConnection = createPeerConnection(activeCallPeer);

                await peerConnection.setRemoteDescription(new RTCSessionDescription(pendingOffer));
                pendingOffer = null;

                for (const candidate of pendingIceCandidates) {
                    await peerConnection.addIceCandidate(new RTCIceCandidate(candidate));
                }
                pendingIceCandidates = [];

                const answer = await peerConnection.createAnswer();
                await peerConnection.setLocalDescription(answer);

                ws.send(JSON.stringify({
                    type: "call-answer",
                    target: activeCallPeer,
                    answer: answer
                }));

                showActiveCallBanner(`Connecting ${activeCallMode} with ${activeCallPeer}...`);
            } catch (err) {
                appendSystemMessage("Could not access camera/microphone to accept call.");
                endCall();
            }
        }

        async function handleIncomingAnswer(payload) {
            if (!peerConnection) return;
            await peerConnection.setRemoteDescription(new RTCSessionDescription(payload.answer));
            for (const candidate of pendingIceCandidates) {
                await peerConnection.addIceCandidate(new RTCIceCandidate(candidate));
            }
            pendingIceCandidates = [];
        }

        async function handleIncomingIce(payload) {
            if (!payload.candidate) return;
            if (peerConnection && peerConnection.remoteDescription) {
                await peerConnection.addIceCandidate(new RTCIceCandidate(payload.candidate));
            } else {
                pendingIceCandidates.push(payload.candidate);
            }
        }

        function toggleMute() {
            if (!localStream) return;
            isMuted = !isMuted;
            localStream.getAudioTracks().forEach((track) => {
                track.enabled = !isMuted;
            });
            const muteBtn = document.getElementById("muteBtn");
            if (muteBtn) muteBtn.textContent = isMuted ? "Unmute" : "Mute";
        }

        function toggleCamera() {
            if (!localStream || activeCallMode !== "video") return;
            isCamOff = !isCamOff;
            localStream.getVideoTracks().forEach((track) => {
                track.enabled = !isCamOff;
            });
            const camBtn = document.getElementById("camBtn");
            if (camBtn) camBtn.textContent = isCamOff ? "Cam On" : "Cam Off";
        }

        function endCall() {
            if (activeCallPeer && ws && ws.readyState === WebSocket.OPEN) {
                ws.send(JSON.stringify({
                    type: "call-end",
                    target: activeCallPeer
                }));
            }
            cleanupCall();
        }

        function cleanupCall() {
            if (peerConnection) {
                peerConnection.close();
                peerConnection = null;
            }
            if (localStream) {
                localStream.getTracks().forEach((track) => track.stop());
                localStream = null;
            }
            localVideo.srcObject = null;
            remoteVideo.srcObject = null;
            remoteAudio.srcObject = null;
            videoStage.style.display = "none";

            activeCallPeer = null;
            activeCallMode = "audio";
            pendingOffer = null;
            pendingIceCandidates = [];
            isMuted = false;
            isCamOff = false;

            callBanner.style.display = "none";
            callBanner.innerHTML = "";
            renderOnlineUsers();
        }

        function showActiveCallBanner(label) {
            const camControl = activeCallMode === "video"
                ? `<button id="camBtn" class="btn-ctrl" onclick="toggleCamera()">Cam Off</button>`
                : "";

            callBanner.style.display = "flex";
            callBanner.innerHTML = `
                <span>${escapeHtml(label)}</span>
                <div class="call-actions">
                    <button id="muteBtn" class="btn-ctrl" onclick="toggleMute()">Mute</button>
                    ${camControl}
                    <button class="btn-danger" onclick="endCall()">Hang Up</button>
                </div>
            `;
        }

        // ---------------- UI Rendering Helpers ----------------

        function renderOnlineUsers() {
            onlineBar.innerHTML = `<span>Online (${onlineUsers.length}):</span>`;
            onlineUsers.forEach((user) => {
                const pill = document.createElement("span");
                pill.className = `user-pill ${user === currentUser ? "me" : ""}`;

                const nameSpan = document.createElement("span");
                nameSpan.textContent = user === currentUser ? `${user} (You)` : user;
                pill.appendChild(nameSpan);

                if (user !== currentUser) {
                    const audioBtn = document.createElement("button");
                    audioBtn.className = "call-mini-btn";
                    audioBtn.textContent = "Audio";
                    audioBtn.disabled = Boolean(activeCallPeer);
                    audioBtn.onclick = () => startCall(user, "audio");
                    pill.appendChild(audioBtn);

                    const videoBtn = document.createElement("button");
                    videoBtn.className = "call-mini-btn video";
                    videoBtn.textContent = "Video";
                    videoBtn.disabled = Boolean(activeCallPeer);
                    videoBtn.onclick = () => startCall(user, "video");
                    pill.appendChild(videoBtn);
                }

                onlineBar.appendChild(pill);
            });
        }

        function appendChatMessage({ sender, text, time }) {
            const isMine = sender === currentUser;
            const li = document.createElement("li");
            li.className = `msg ${isMine ? "mine" : "other"}`;

            const meta = document.createElement("div");
            meta.className = "msg-meta";

            const senderSpan = document.createElement("span");
            senderSpan.className = "sender";
            senderSpan.textContent = isMine ? "You" : sender;

            const timeSpan = document.createElement("span");
            timeSpan.textContent = time;

            meta.appendChild(senderSpan);
            meta.appendChild(timeSpan);

            const bodySpan = document.createElement("div");
            bodySpan.textContent = text;

            li.appendChild(meta);
            li.appendChild(bodySpan);
            messagesList.appendChild(li);
            messagesList.scrollTop = messagesList.scrollHeight;
        }

        function appendSystemMessage(text) {
            const li = document.createElement("li");
            li.className = "msg system";
            li.textContent = text;
            messagesList.appendChild(li);
            messagesList.scrollTop = messagesList.scrollHeight;
        }

        function escapeHtml(str) {
            const div = document.createElement("div");
            div.textContent = str;
            return div.innerHTML;
        }
    </script>
</body>
</html>
"""


@app.get("/")
async def get():
    return HTMLResponse(html)


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            payload = await websocket.receive_json()

            if await handle_webrtc_signal(user_id, payload, manager):
                continue

            if payload.get("type") == "chat":
                await manager.broadcast_chat(user_id, payload.get("text", ""))
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await manager.broadcast_system(f"{user_id} left the chat")
        await manager.broadcast_users()