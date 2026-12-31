// The town law sign: a dark green street board on two posts with cream lettering and a gold border.
// Shared by the town square set and the "signCrash" effect, so both show the same board.
import * as THREE from "three";
import { makeCanvas, toTexture, redrawWhenCanvasFont, canvasFont } from "../tex/textures";

export const LAW_TEXT = { top: "THE LAW", mid: "3 DATES", bottom: "BY 18" };

export const drawLawBoard = (ctx: CanvasRenderingContext2D) => {
  const W = 512, H = 640;
  ctx.fillStyle = "#f2c94c"; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#1f6f54"; ctx.fillRect(14, 14, 484, 612);
  ctx.strokeStyle = "#ffe9a8"; ctx.lineWidth = 6; ctx.strokeRect(32, 32, 448, 576);
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillStyle = "#fff3c4"; ctx.font = canvasFont(92); ctx.fillText(LAW_TEXT.top, 256, 128);
  ctx.fillStyle = "#ffe066"; ctx.fillRect(96, 190, 320, 8);
  ctx.fillStyle = "#ffffff"; ctx.font = canvasFont(112); ctx.fillText(LAW_TEXT.mid, 256, 322);
  ctx.fillStyle = "#ffffff"; ctx.font = canvasFont(112); ctx.fillText(LAW_TEXT.bottom, 256, 478);
  ctx.fillStyle = "#ffe066"; ctx.font = canvasFont(44); ctx.fillText("TOWN HALL", 256, 578);
};

export const lawBoardCanvas = () => {
  const { canvas, ctx } = makeCanvas(512, 640);
  drawLawBoard(ctx);
  return canvas;
};

/** the board itself, origin at its bottom centre (the posts reach down to y = 0). Width 5.2, height 7.0 studs. */
export const buildLawSign = () => {
  const g = new THREE.Group();
  const postM = new THREE.MeshStandardMaterial({ color: "#5a3a22", roughness: 0.85 });
  const boardCanvas = lawBoardCanvas();
  const boardTex = toTexture(boardCanvas);
  redrawWhenCanvasFont(() => { const g = boardCanvas.getContext("2d"); if (g) { g.clearRect(0, 0, boardCanvas.width, boardCanvas.height); drawLawBoard(g); boardTex.needsUpdate = true; } });
  const faceM = new THREE.MeshStandardMaterial({ map: boardTex, roughness: 0.55, metalness: 0.05 });
  const edgeM = new THREE.MeshStandardMaterial({ color: "#d9a520", roughness: 0.5, metalness: 0.3 });
  for (const sx of [-1.7, 1.7]) {
    const post = new THREE.Mesh(new THREE.BoxGeometry(0.42, 3.4, 0.42), postM);
    post.position.set(sx, -1.7, -0.1);
    post.castShadow = true;
    g.add(post);
  }
  const board = new THREE.Mesh(new THREE.BoxGeometry(5.2, 6.2, 0.36), [edgeM, edgeM, edgeM, edgeM, faceM, faceM]);
  board.position.set(0, 3.3, 0.1);
  board.castShadow = true; board.receiveShadow = true;
  g.add(board);
  const cap = new THREE.Mesh(new THREE.BoxGeometry(5.8, 0.4, 0.7), edgeM);
  cap.position.set(0, 6.6, 0.1);
  cap.castShadow = true;
  g.add(cap);
  return g;
};
