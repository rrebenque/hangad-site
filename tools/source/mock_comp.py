"""Composite real Hangad designs into ChatGPT mockup scenes with a pure-green placeholder."""
import cv2, numpy as np
from PIL import Image

def green_quad(img, minrect=False):
    a = np.asarray(img.convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((g - np.maximum(r, b)) > 70) & (g > 120)
    m = m.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); comp = (lab == i).astype(np.uint8) * 255
    cs, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); c = max(cs, key=cv2.contourArea)
    if minrect:
        ap = cv2.boxPoints(cv2.minAreaRect(c)).reshape(4, 1, 2)
    hull = cv2.convexHull(c); peri = cv2.arcLength(hull, True)
    for eps in (() if minrect else (0.01, 0.02, 0.03, 0.05)):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4: break
    if len(ap) != 4:
        x, y, w, h = cv2.boundingRect(c); ap = np.array([[[x, y]], [[x + w, y]], [[x + w, y + h]], [[x, y + h]]])
    pts = ap.reshape(4, 2).astype(np.float32)
    s = pts.sum(1); d = np.diff(pts, axis=1).ravel()
    quad = np.array([pts[np.argmin(s)], pts[np.argmin(d)], pts[np.argmax(s)], pts[np.argmax(d)]], np.float32)  # tl, tr, br, bl
    return quad, comp

def composite(scene_path, design, out, fit="cover", bg=(245, 243, 238), shade=True, minrect=False, grow=5):
    scene = Image.open(scene_path).convert("RGB"); quad, comp = green_quad(scene, minrect)
    w = int(max(np.linalg.norm(quad[1] - quad[0]), np.linalg.norm(quad[2] - quad[3])))
    h = int(max(np.linalg.norm(quad[3] - quad[0]), np.linalg.norm(quad[2] - quad[1])))
    W2, H2 = w * 2, h * 2
    des = design.convert("RGB")
    if fit == "cover":
        sc = max(W2 / des.width, H2 / des.height); des = des.resize((int(des.width * sc) + 1, int(des.height * sc) + 1), Image.LANCZOS)
        l, t = (des.width - W2) // 2, (des.height - H2) // 2; des = des.crop((l, t, l + W2, t + H2))
    else:
        canvas = Image.new("RGB", (W2, H2), bg); sc = min(W2 / des.width, H2 / des.height)
        d2 = des.resize((int(des.width * sc), int(des.height * sc)), Image.LANCZOS); canvas.paste(d2, ((W2 - d2.width) // 2, (H2 - d2.height) // 2)); des = canvas
    src = np.float32([[0, 0], [W2, 0], [W2, H2], [0, H2]])
    M = cv2.getPerspectiveTransform(src, quad)
    S = np.asarray(scene).astype(np.float32); D = np.asarray(des).astype(np.float32)
    warped = cv2.warpPerspective(D, M, (scene.width, scene.height), flags=cv2.INTER_AREA)
    mask = np.zeros((scene.height, scene.width), np.uint8); cv2.fillConvexPoly(mask, quad.astype(np.int32), 255)
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8)) & cv2.dilate(comp, np.ones((grow, grow), np.uint8)); mf = cv2.GaussianBlur(mask, (3, 3), 0).astype(np.float32)[..., None] / 255
    if shade:   # soft light: slight gradient + inner shadow at the top-left edges
        yy, xx = np.mgrid[0:scene.height, 0:scene.width].astype(np.float32)
        light = 0.95 + 0.07 * (1 - yy / scene.height)
        inner = cv2.GaussianBlur(255 - mask, (0, 0), 6).astype(np.float32) / 255
        warped = warped * light[..., None] * (1 - 0.18 * inner[..., None])
    outA = S * (1 - mf) + warped * mf
    # despill any green fringe left around the quad
    ring = cv2.dilate(mask, np.ones((9, 9), np.uint8)) & ~cv2.erode(mask, np.ones((3, 3), np.uint8))
    o = outA; r, g, b = o[..., 0], o[..., 1], o[..., 2]
    spill = (ring > 0) & (g > np.maximum(r, b) + 15)
    o[..., 1] = np.where(spill, np.maximum(r, b), g)
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(out, quality=88)
    return out, quad
