import math


def _landmarks_to_px(landmark_list, w, h):
    return [(int(lm.x * w), int(lm.y * h)) for lm in landmark_list]


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _is_open_palm(lm):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    extended = sum(1 for t, p in zip(tips, pips) if lm[t][1] < lm[p][1])
    return extended >= 3


def _fingertips_avg(lm):
    tips = [8, 12, 16, 20]
    x = sum(lm[i][0] for i in tips) / len(tips)
    y = sum(lm[i][1] for i in tips) / len(tips)
    return (x, y)


def detect_gesture(result, w, h):
    hand_landmarks = getattr(result, "hand_landmarks", None) or []
    if not hand_landmarks:
        return None, None

    hands = [_landmarks_to_px(hl, w, h) for hl in hand_landmarks]

    if len(hands) == 2:
        h1, h2 = hands
        wrist_dist = _dist(h1[0], h2[0])
        mid = ((h1[0][0] + h2[0][0]) // 2, (h1[0][1] + h2[0][1]) // 2)

        # Direction: average of fingertips relative to wrists = firing direction
        tip1 = _fingertips_avg(h1)
        tip2 = _fingertips_avg(h2)
        avg_tip = ((tip1[0] + tip2[0]) / 2, (tip1[1] + tip2[1]) / 2)
        dx = avg_tip[0] - mid[0]
        dy = avg_tip[1] - mid[1]
        mag = math.hypot(dx, dy) or 1
        direction = (dx / mag, dy / mag)

        if wrist_dist < 180:
            return "kamehameha_charge", {
                "mid": mid,
                "direction": direction,
                "hands": hands,
            }
        elif wrist_dist < 420:
            return "kamehameha_fire", {
                "mid": mid,
                "direction": direction,
                "hands": hands,
                "spread": wrist_dist,
            }

    if len(hands) == 1:
        lm = hands[0]
        if _is_open_palm(lm):
            palm_center = lm[9]
            return "rasengan", {"center": palm_center, "landmarks": lm}

    return None, None
