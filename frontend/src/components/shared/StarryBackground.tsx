import React, { useEffect, useRef } from "react";

interface Star {
  x: number;
  y: number;
  size: number;
  twinkleSpeed: number;
  alpha: number;
  alphaDirection: number;
  color: string;
}

interface ShootingStar {
  x: number;
  y: number;
  dx: number;
  dy: number;
  length: number;
  speed: number;
  alpha: number;
  active: boolean;
}

export const StarryBackground: React.FC = () => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animationFrameId: number;
    let stars: Star[] = [];
    let shootingStar: ShootingStar = {
      x: 0,
      y: 0,
      dx: 0,
      dy: 0,
      length: 0,
      speed: 0,
      alpha: 0,
      active: false,
    };

    const colors = [
      "rgba(255, 255, 255, ",
      "rgba(157, 192, 249, ", // light blue
      "rgba(255, 228, 196, ", // warm peach
      "rgba(200, 255, 255, ", // light cyan
    ];

    const resizeCanvas = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
      initStars();
    };

    const initStars = () => {
      stars = [];
      const density = 0.08; // stars per 1000px
      const count = Math.floor((canvas.width * canvas.height) / 8000) * density;
      
      for (let i = 0; i < count; i++) {
        const size = Math.random() * 1.5 + 0.5;
        stars.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          size,
          twinkleSpeed: Math.random() * 0.015 + 0.005,
          alpha: Math.random(),
          alphaDirection: Math.random() > 0.5 ? 1 : -1,
          color: colors[Math.floor(Math.random() * colors.length)],
        });
      }
    };

    const triggerShootingStar = () => {
      if (shootingStar.active) return;

      const side = Math.random() > 0.5; // true = start top, false = start right
      shootingStar = {
        x: side ? Math.random() * (canvas.width * 0.6) : canvas.width,
        y: side ? 0 : Math.random() * (canvas.height * 0.6),
        dx: -(Math.random() * 8 + 6), // move left
        dy: Math.random() * 6 + 4,   // move down
        length: Math.random() * 80 + 50,
        speed: Math.random() * 1.5 + 1.2,
        alpha: 1.0,
        active: true,
      };
    };

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      // Draw background space glow
      const gradient = ctx.createRadialGradient(
        canvas.width / 2,
        canvas.height / 2,
        10,
        canvas.width / 2,
        canvas.height / 2,
        canvas.width * 0.8
      );
      gradient.addColorStop(0, "#08081f");
      gradient.addColorStop(1, "#020207");
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Draw Stars
      for (let i = 0; i < stars.length; i++) {
        const s = stars[i];
        
        // Twinkle logic
        s.alpha += s.twinkleSpeed * s.alphaDirection;
        if (s.alpha >= 1) {
          s.alpha = 1;
          s.alphaDirection = -1;
        } else if (s.alpha <= 0.1) {
          s.alpha = 0.1;
          s.alphaDirection = 1;
        }

        ctx.beginPath();
        ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2);
        ctx.fillStyle = `${s.color}${s.alpha.toFixed(2)})`;
        ctx.fill();

        // Slow parallax scroll (simulated downward drifting stars)
        s.y += s.size * 0.05;
        if (s.y > canvas.height) {
          s.y = 0;
          s.x = Math.random() * canvas.width;
        }
      }

      // Draw Shooting Star
      if (shootingStar.active) {
        ctx.beginPath();
        const grad = ctx.createLinearGradient(
          shootingStar.x,
          shootingStar.y,
          shootingStar.x - shootingStar.dx * shootingStar.length * 0.1,
          shootingStar.y - shootingStar.dy * shootingStar.length * 0.1
        );
        grad.addColorStop(0, `rgba(0, 240, 255, ${shootingStar.alpha})`);
        grad.addColorStop(1, "rgba(0, 240, 255, 0)");
        
        ctx.strokeStyle = grad;
        ctx.lineWidth = 2.5;
        ctx.moveTo(shootingStar.x, shootingStar.y);
        ctx.lineTo(
          shootingStar.x + shootingStar.dx * shootingStar.length * 0.1,
          shootingStar.y + shootingStar.dy * shootingStar.length * 0.1
        );
        ctx.stroke();

        // Move shooting star
        shootingStar.x += shootingStar.dx * shootingStar.speed;
        shootingStar.y += shootingStar.dy * shootingStar.speed;
        shootingStar.alpha -= 0.015;

        if (
          shootingStar.alpha <= 0 ||
          shootingStar.x < 0 ||
          shootingStar.y > canvas.height
        ) {
          shootingStar.active = false;
        }
      }

      // Randomly launch shooting stars
      if (Math.random() < 0.001) {
        triggerShootingStar();
      }

      animationFrameId = requestAnimationFrame(draw);
    };

    window.addEventListener("resize", resizeCanvas);
    resizeCanvas();
    draw();

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener("resize", resizeCanvas);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 w-full h-full -z-10 block pointer-events-none"
    />
  );
};
