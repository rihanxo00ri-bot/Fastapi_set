/* Decorative canvas layer only — intentionally independent from WebRTC. */
(() => {
    "use strict";

    const canvas = document.getElementById("ambient-canvas");
    if (!canvas) return;

    const ctx = canvas.getContext("2d", { alpha: true });
    if (!ctx) return;

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const coarsePointer = window.matchMedia("(pointer: coarse)").matches;
    const PARTICLE_LIMIT = coarsePointer ? 30 : 58;

    let width = 0;
    let height = 0;
    let dpr = 1;
    let particles = [];
    let animationFrame = 0;
    let running = !document.hidden && !reduceMotion;

    const pointer = { x: -1000, y: -1000, active: false };

    function resize() {
        dpr = Math.min(window.devicePixelRatio || 1, 1.7);
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = Math.floor(width * dpr);
        canvas.height = Math.floor(height * dpr);
        canvas.style.width = `${width}px`;
        canvas.style.height = `${height}px`;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const count = Math.min(PARTICLE_LIMIT, Math.floor((width * height) / 26000));
        particles = Array.from({ length: Math.max(16, count) }, () => ({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: Math.random() * 1.5 + 0.35,
            vx: (Math.random() - 0.5) * 0.22,
            vy: (Math.random() - 0.5) * 0.22,
            alpha: Math.random() * 0.42 + 0.12,
            phase: Math.random() * Math.PI * 2
        }));
    }

    function draw() {
        ctx.clearRect(0, 0, width, height);

        for (let i = 0; i < particles.length; i++) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.phase += 0.008;

            if (p.x < -10) p.x = width + 10;
            if (p.x > width + 10) p.x = -10;
            if (p.y < -10) p.y = height + 10;
            if (p.y > height + 10) p.y = -10;

            if (pointer.active) {
                const dx = p.x - pointer.x;
                const dy = p.y - pointer.y;
                const distance = Math.hypot(dx, dy);
                if (distance < 115 && distance > 0) {
                    const force = (115 - distance) / 115 * 0.012;
                    p.x += dx * force;
                    p.y += dy * force;
                }
            }

            const glow = p.alpha * (0.72 + Math.sin(p.phase) * 0.28);
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(157, 174, 255, ${glow})`;
            ctx.fill();

            for (let j = i + 1; j < particles.length; j++) {
                const q = particles[j];
                const dx = p.x - q.x;
                const dy = p.y - q.y;
                const distance = Math.hypot(dx, dy);
                if (distance < 105) {
                    ctx.beginPath();
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(q.x, q.y);
                    ctx.strokeStyle = `rgba(126, 145, 230, ${(1 - distance / 105) * 0.075})`;
                    ctx.lineWidth = 0.7;
                    ctx.stroke();
                }
            }
        }

        animationFrame = window.requestAnimationFrame(draw);
    }

    function start() {
        if (running || reduceMotion) return;
        running = true;
        animationFrame = window.requestAnimationFrame(draw);
    }

    function stop() {
        running = false;
        window.cancelAnimationFrame(animationFrame);
    }

    resize();
    if (running) animationFrame = window.requestAnimationFrame(draw);

    window.addEventListener("resize", resize, { passive: true });
    window.addEventListener("pointermove", (event) => {
        if (coarsePointer) return;
        pointer.x = event.clientX;
        pointer.y = event.clientY;
        pointer.active = true;
    }, { passive: true });
    window.addEventListener("pointerleave", () => { pointer.active = false; }, { passive: true });
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) stop();
        else if (!reduceMotion) start();
    });
})();
