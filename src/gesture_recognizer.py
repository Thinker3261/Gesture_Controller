
import math


class GestureRecognizer:

    def __init__(self):
        self.extended_angle = 155
        self.curled_angle = 125

    @staticmethod
    def calculate_angle(a, b, c):

        ba = (a[0] - b[0], a[1] - b[1])
        bc = (c[0] - b[0], c[1] - b[1])

        dot = ba[0] * bc[0] + ba[1] * bc[1]

        mag_ba = math.hypot(*ba)
        mag_bc = math.hypot(*bc)

        if mag_ba == 0 or mag_bc == 0:
            return 0

        cosine = dot / (mag_ba * mag_bc)
        cosine = max(-1, min(1, cosine))

        return math.degrees(math.acos(cosine))

    def is_extended(self, points, mcp, pip, tip):

        angle = self.calculate_angle(
            points[mcp], points[pip], points[tip]
        )

        return angle >= self.extended_angle

    def is_curled(self, points, mcp, pip, tip):

        angle = self.calculate_angle(
            points[mcp], points[pip], points[tip]
        )

        return angle <= self.curled_angle

    def recognize(self, landmarks):

        result = {
            "gesture": "UNKNOWN",
            "volume_distance": 0,
            "brightness_distance": 0,
            "finger_states": {}
        }

        if landmarks is None or len(landmarks) != 21:
            return result

        points = {
            landmark_id: (x, y)
            for landmark_id, x, y in landmarks
        }

        # --------------------------------
        # PALM SIZE
        # --------------------------------

        palm_width = math.hypot(
            points[5][0] - points[17][0],
            points[5][1] - points[17][1]
        )

        palm_width = max(palm_width, 1)

        # --------------------------------
        # THUMB STATE
        # --------------------------------

        thumb_angle = self.calculate_angle(
            points[2], points[3], points[4]
        )

        thumb_extended = (
            thumb_angle >= self.extended_angle
        )

        palm_scale = math.hypot(
            points[0][0] - points[9][0],
            points[0][1] - points[9][1]
        )

        palm_scale = max(palm_scale, 1)

        thumb_up = (
            thumb_extended
            and points[4][1] < points[0][1] - palm_scale * 0.35
        )

        thumb_down = (
            thumb_extended
            and points[4][1] > points[0][1] + palm_scale * 0.35
        )

        thumb_fold_distance = math.hypot(
            points[4][0] - points[5][0],
            points[4][1] - points[5][1]
        )

        # Do not classify a thumbs-up/down as a folded thumb.
        thumb_curled = (
            not thumb_up
            and not thumb_down
            and (
                thumb_angle <= self.curled_angle
                or thumb_fold_distance < palm_width * 0.85
            )
        )

        # --------------------------------
        # FINGER STATES
        # --------------------------------

        index_extended = self.is_extended(
            points, 5, 6, 8
        )

        middle_extended = self.is_extended(
            points, 9, 10, 12
        )

        ring_extended = self.is_extended(
            points, 13, 14, 16
        )

        pinky_extended = self.is_extended(
            points, 17, 18, 20
        )

        index_curled = self.is_curled(
            points, 5, 6, 8
        )

        middle_curled = self.is_curled(
            points, 9, 10, 12
        )

        ring_curled = self.is_curled(
            points, 13, 14, 16
        )

        pinky_curled = self.is_curled(
            points, 17, 18, 20
        )

        # --------------------------------
        # NORMALIZED DISTANCES
        # --------------------------------

        volume_distance = math.hypot(
            points[4][0] - points[8][0],
            points[4][1] - points[8][1]
        ) / palm_width

        brightness_distance = math.hypot(
            points[4][0] - points[12][0],
            points[4][1] - points[12][1]
        ) / palm_width

        gesture = "UNKNOWN"

        # --------------------------------
        # G1: ACTIVATE
        # --------------------------------

        if (
            thumb_up
            and index_curled
            and middle_curled
            and ring_curled
            and pinky_curled
        ):
            gesture = "ACTIVATE"

        # --------------------------------
        # G2: SYSTEM PAUSE
        # --------------------------------

        elif (
            thumb_down
            and index_curled
            and middle_curled
            and ring_curled
            and pinky_curled
        ):
            gesture = "PAUSE"

        # --------------------------------
        # G3: BRIGHTNESS
        # Check before volume.
        # --------------------------------

        elif (
            thumb_extended
            and index_extended
            and middle_extended
            and ring_curled
            and pinky_curled
        ):
            gesture = "BRIGHTNESS_CONTROL"

        # --------------------------------
        # G4: VOLUME
        # Middle finger must be clearly folded.
        # --------------------------------

        elif (
            thumb_extended
            and index_extended
            and middle_curled
            and ring_curled
            and pinky_curled
            and not middle_extended
        ):
            gesture = "VOLUME_CONTROL"

        # --------------------------------
        # G5: PLAY / PAUSE
        # Index and pinky extended.
        # --------------------------------

        elif (
            index_extended
            and pinky_extended
            and thumb_curled
            and middle_curled
            and ring_curled
        ):
            gesture = "PLAY_PAUSE"

        # --------------------------------
        # G6: MUTE
        # --------------------------------

        elif (
            thumb_curled
            and index_curled
            and middle_curled
            and ring_curled
            and pinky_curled
            and not thumb_up
            and not thumb_down
        ):
            gesture = "MUTE"

        # --------------------------------
        # G7: OPEN PALM
        # --------------------------------

        elif (
            thumb_extended
            and index_extended
            and middle_extended
            and ring_extended
            and pinky_extended
        ):
            gesture = "OPEN_PALM"

        return {
            "gesture": gesture,
            "volume_distance": round(volume_distance, 3),
            "brightness_distance": round(brightness_distance, 3),
            "finger_states": {
                "thumb": thumb_extended,
                "index": index_extended,
                "middle": middle_extended,
                "ring": ring_extended,
                "pinky": pinky_extended
            }
        }
