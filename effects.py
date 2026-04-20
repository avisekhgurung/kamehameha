import cv2
import math
import random
import numpy as np


def _glow_circle(frame, center, radius, color, layers=6):
    overlay = frame.copy()
    for i in range(layers):
        r = max(1, radius - i * 4)
        cv2.circle(overlay, center, r, color, -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)


def draw_charge(frame, data, level):
    mid = data["mid"]
    radius = int(18 + level * 0.6)
    _glow_circle(frame, mid, radius, (255, 210, 120))
    cv2.circle(frame, mid, max(4, radius - 20), (255, 255, 255), -1)

    # Sparks swirling inward
    for _ in range(max(2, level // 4)):
        angle = random.random() * 2 * math.pi
        d = random.randint(radius, radius + 40)
        px = int(mid[0] + math.cos(angle) * d)
        py = int(mid[1] + math.sin(angle) * d)
        cv2.circle(frame, (px, py), random.randint(1, 3), (255, 255, 255), -1)

    # Aura ring
    cv2.circle(frame, mid, radius + 18, (255, 180, 80), 2)


def draw_kamehameha(frame, data, level):
    mid = data["mid"]
    dx, dy = data["direction"]

    beam_length = int(220 + level * 5)
    end = (int(mid[0] + dx * beam_length), int(mid[1] + dy * beam_length))

    overlay = frame.copy()
    # Outer beam → inner core (bluish white)
    for thickness, color in [
        (70, (200, 80, 0)),
        (50, (255, 140, 40)),
        (34, (255, 190, 110)),
        (20, (255, 230, 180)),
        (10, (255, 255, 255)),
    ]:
        cv2.line(overlay, mid, end, color, thickness, lineType=cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

    # Terminal burst
    _glow_circle(frame, end, 46, (255, 200, 120))
    cv2.circle(frame, end, 16, (255, 255, 255), -1)

    # Recoil orb at hands
    _glow_circle(frame, mid, 30, (255, 200, 120))

    # Flying sparks along the beam
    for _ in range(12):
        t = random.random()
        bx = int(mid[0] + dx * beam_length * t)
        by = int(mid[1] + dy * beam_length * t)
        nx, ny = -dy, dx  # perpendicular
        off = random.randint(-18, 18)
        cv2.circle(
            frame,
            (int(bx + nx * off), int(by + ny * off)),
            random.randint(1, 3),
            (255, 255, 255),
            -1,
        )


def draw_rasengan(frame, data):
    center = data["center"]
    t = cv2.getTickCount() / cv2.getTickFrequency()

    # Core glowing orb
    overlay = frame.copy()
    cv2.circle(overlay, center, 58, (255, 160, 60), -1)
    cv2.circle(overlay, center, 46, (255, 200, 110), -1)
    cv2.circle(overlay, center, 34, (255, 230, 170), -1)
    cv2.circle(overlay, center, 22, (255, 250, 220), -1)
    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)
    cv2.circle(frame, center, 10, (255, 255, 255), -1)

    # Rotating chakra streams
    for stream in range(3):
        base = t * 6 + stream * (2 * math.pi / 3)
        pts = []
        for j in range(26):
            a = base + j * 0.28
            r = 18 + j * 2.2
            x = int(center[0] + math.cos(a) * r)
            y = int(center[1] + math.sin(a) * r)
            pts.append((x, y))
        for i in range(len(pts) - 1):
            cv2.line(frame, pts[i], pts[i + 1], (255, 240, 200), 2, cv2.LINE_AA)

    # Outer ring
    cv2.circle(frame, center, 66, (255, 180, 80), 2, cv2.LINE_AA)

    # Sparks
    for _ in range(8):
        angle = random.random() * 2 * math.pi
        r = random.randint(60, 80)
        x = int(center[0] + math.cos(angle) * r)
        y = int(center[1] + math.sin(angle) * r)
        cv2.circle(frame, (x, y), random.randint(1, 2), (255, 255, 255), -1)


def draw_hud(frame, gesture, charge_level, recording=False):
    h, w = frame.shape[:2]
    # Top banner
    cv2.rectangle(frame, (0, 0), (w, 54), (0, 0, 0), -1)
    label = {
        "kamehameha_charge": "KAMEHAMEHA  [CHARGING]",
        "kamehameha_fire": "KAMEHAMEHAAA!!",
        "rasengan": "RASENGAN!",
    }.get(gesture, "ready...")
    cv2.putText(
        frame,
        label,
        (20, 36),
        cv2.FONT_HERSHEY_DUPLEX,
        1.0,
        (80, 220, 255),
        2,
        cv2.LINE_AA,
    )

    # Charge bar
    bar_x, bar_y, bar_w, bar_h = 20, h - 40, 300, 20
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (60, 60, 60), -1)
    fill = int(bar_w * charge_level / 100)
    cv2.rectangle(
        frame,
        (bar_x, bar_y),
        (bar_x + fill, bar_y + bar_h),
        (80, 220, 255),
        -1,
    )
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (255, 255, 255), 1)
    cv2.putText(
        frame,
        f"KI {charge_level:3d}%",
        (bar_x + bar_w + 14, bar_y + 16),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )

    if recording:
        cv2.circle(frame, (w - 40, 28), 10, (0, 0, 230), -1)
        cv2.putText(
            frame,
            "REC",
            (w - 100, 34),
            cv2.FONT_HERSHEY_DUPLEX,
            0.7,
            (0, 0, 230),
            2,
            cv2.LINE_AA,
        )

    # Hint
    cv2.putText(
        frame,
        "Cup both hands = charge Kamehameha | Push apart = fire | One open palm = Rasengan | R = record | Q = quit",
        (20, h - 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (200, 200, 200),
        1,
        cv2.LINE_AA,
    )
