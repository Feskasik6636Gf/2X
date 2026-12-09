// Hand-held props for the potato film, drawn at the right hand (x, y) of the rig. rot: extra rotation, k: prop state.
import { G, INK } from "../engine/toon2d";

const ol = (g: G, w = 6) => { g.strokeStyle = INK; g.lineWidth = w; g.lineJoin = "round"; g.lineCap = "round"; };

export const potatoShape = (g: G, x: number, y: number, rx: number, ry: number, seed = 1, bite = 0) => {
  g.save(); g.translate(x, y);
  g.beginPath();
  for (let i = 0; i <= 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    const wob = 1 + 0.07 * Math.sin(a * 3 + seed) + 0.04 * Math.sin(a * 5 + seed * 2);
    let px = Math.cos(a) * rx * wob, py = Math.sin(a) * ry * wob;
    if (bite > 0 && Math.cos(a) > 0.55 && Math.sin(a) < 0.2) { px -= rx * 0.32 * bite; }
    i ? g.lineTo(px, py) : g.moveTo(px, py);
  }
  g.closePath(); g.fillStyle = "#c98f4f"; g.fill();
  g.save(); g.clip(); g.fillStyle = "rgba(120,70,30,0.28)"; g.beginPath(); g.ellipse(rx * 0.2, ry * 0.35, rx, ry * 0.7, 0, 0, 7); g.fill();
  if (bite > 0) { g.fillStyle = "#f3e2a4"; g.beginPath(); g.ellipse(rx * (1 - 0.32 * bite), -ry * 0.1, rx * 0.22 * bite, ry * 0.5, 0, 0, 7); g.fill(); }
  g.restore();
  ol(g, Math.max(4, rx * 0.12)); g.stroke();
  g.fillStyle = "#6e4524"; for (const [ex, ey] of [[-0.4, -0.2], [0.15, 0.25], [0.35, -0.35], [-0.1, 0.45]]) { g.beginPath(); g.ellipse(ex * rx, ey * ry, rx * 0.07, ry * 0.05, 0.4, 0, 7); g.fill(); }
  g.restore();
};

export const drawHeld = (g: G, kind: string, x: number, y: number, rot = 0, k = 0) => {
  g.save(); g.translate(x, y); g.rotate(rot);
  if (kind === "musket") {
    // musket held upright at the shoulder: wooden stock, long dark barrel, bayonet
    g.rotate(-0.08);
    ol(g, 6); g.fillStyle = "#7a4a2a";
    g.beginPath(); g.moveTo(-14, 20); g.lineTo(14, 20); g.lineTo(20, 150); g.lineTo(-6, 160); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#3a3540"; g.fillRect(-7, -420, 14, 445); g.strokeRect(-7, -420, 14, 445);
    g.fillStyle = "#7a4a2a"; g.fillRect(-11, -260, 22, 280); g.strokeRect(-11, -260, 22, 280);
    g.fillStyle = "#c9c9d6"; g.beginPath(); g.moveTo(-4, -420); g.lineTo(0, -560); g.lineTo(5, -420); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#d9a441"; g.fillRect(-12, -120, 24, 10); g.fillRect(-12, -230, 24, 10);
  } else if (kind === "cane") {
    ol(g, 6); g.fillStyle = "#5a3820";
    g.beginPath(); g.moveTo(-6, -20); g.lineTo(6, -20); g.lineTo(10, 330); g.lineTo(-2, 330); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#e9b93c"; g.beginPath(); g.ellipse(0, -30, 20, 16, 0, 0, 7); g.fill(); g.stroke();
  } else if (kind === "potato") {
    potatoShape(g, 0, -34, 52, 38, 3, k);
  } else if (kind === "spade") {
    g.rotate(0.25);
    ol(g, 6); g.fillStyle = "#8a5a32"; g.fillRect(-7, -200, 14, 420); g.strokeRect(-7, -200, 14, 420);
    g.fillStyle = "#8a5a32"; g.fillRect(-30, -224, 60, 22); g.strokeRect(-30, -224, 60, 22);
    g.fillStyle = "#9aa0ad"; g.beginPath(); g.moveTo(-40, 210); g.lineTo(40, 210); g.lineTo(34, 320); g.quadraticCurveTo(0, 350, -34, 320); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#6a4a2a"; g.beginPath(); g.ellipse(0, 300, 26, 12, 0, 0, 7); g.fill();
  } else if (kind === "sack") {
    // burlap sack over the shoulder / in the hand, with a potato peeking out
    ol(g, 7); g.fillStyle = "#c9a46a";
    g.beginPath(); g.moveTo(-20, -10); g.quadraticCurveTo(-110, 60, -90, 190); g.quadraticCurveTo(0, 240, 90, 190); g.quadraticCurveTo(110, 60, 20, -10); g.closePath(); g.fill(); g.stroke();
    g.strokeStyle = "rgba(90,60,30,0.5)"; g.lineWidth = 3; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-80 + i * 30, 40); g.lineTo(-90 + i * 34, 200); g.stroke(); }
    ol(g, 7); g.beginPath(); g.moveTo(-26, -6); g.lineTo(26, -6); g.stroke();
    g.fillStyle = "#1e1c24"; g.font = "bold 46px Georgia"; g.textAlign = "center"; if (k > 0.5) g.fillText("FR", 0, 140);
    potatoShape(g, 30, -22, 30, 22, 5);
  } else if (kind === "scroll") {
    ol(g, 6); g.fillStyle = "#f3e6c4";
    g.fillRect(-90, -250, 180, 250); g.strokeRect(-90, -250, 180, 250);
    g.fillStyle = "#e2cfa0"; for (const yy of [-262, 0]) { g.beginPath(); g.ellipse(0, yy, 100, 18, 0, 0, 7); g.fill(); g.stroke(); }
    g.fillStyle = INK; g.font = "bold 36px Georgia"; g.textAlign = "center"; g.fillText("УКАЗ", 0, -195);
    g.strokeStyle = "rgba(60,40,40,0.55)"; g.lineWidth = 5; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-66, -160 + i * 24); g.lineTo(66 - (i % 3) * 18, -160 + i * 24); g.stroke(); }
    g.fillStyle = "#b8322f"; g.beginPath(); g.arc(40, -22, 18, 0, 7); g.fill(); ol(g, 4); g.stroke();
  } else if (kind === "lantern") {
    ol(g, 6); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 40); g.stroke();
    g.fillStyle = "#2b2a33"; g.fillRect(-34, 40, 68, 14); g.strokeRect(-34, 40, 68, 14);
    const glow = 0.6 + 0.4 * k;
    const gr = g.createRadialGradient(0, 100, 5, 0, 100, 120); gr.addColorStop(0, `rgba(255,214,120,${0.55 * glow})`); gr.addColorStop(1, "rgba(255,200,100,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(0, 100, 120, 0, 7); g.fill();
    g.fillStyle = "#ffe08a"; g.fillRect(-28, 54, 56, 84); ol(g, 6); g.strokeRect(-28, 54, 56, 84);
    g.beginPath(); g.moveTo(0, 54); g.lineTo(0, 138); g.stroke();
    g.fillStyle = "#2b2a33"; g.fillRect(-36, 138, 72, 14); g.strokeRect(-36, 138, 72, 14);
  } else if (kind === "book") {
    g.rotate(-0.2); ol(g, 6); g.fillStyle = "#7a2b32"; g.fillRect(-70, -110, 140, 170); g.strokeRect(-70, -110, 140, 170);
    g.fillStyle = "#f3ead4"; g.fillRect(-60, 58, 124, 12); g.fillStyle = "#e9b93c"; g.fillRect(-50, -80, 100, 10); g.fillRect(-50, -60, 70, 8);
  } else if (kind === "telescope") {
    g.rotate(-1.1); ol(g, 6);
    g.fillStyle = "#b8862e"; g.fillRect(-20, -14, 160, 28); g.strokeRect(-20, -14, 160, 28);
    g.fillStyle = "#8a5a2a"; g.fillRect(-120, -10, 110, 20); g.strokeRect(-120, -10, 110, 20);
    g.fillStyle = "#e9b93c"; g.fillRect(130, -18, 18, 36); g.strokeRect(130, -18, 18, 36);
  } else if (kind === "platter") {
    // silver platter held flat at chest height with one potato on it
    ol(g, 6); g.fillStyle = "#cfd3dd"; g.beginPath(); g.ellipse(-60, -10, 130, 28, 0, 0, 7); g.fill(); g.stroke();
    g.fillStyle = "#eef0f6"; g.beginPath(); g.ellipse(-60, -14, 100, 18, 0, 0, 7); g.fill();
    potatoShape(g, -60, -44, 46, 32, 7);
  }
  g.restore();
};
