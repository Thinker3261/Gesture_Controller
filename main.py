
import cv2
import time
from collections import deque

from src.hand_detector import HandDetector
from src.gesture_recognizer import GestureRecognizer
from src.gesture_manager import GestureManager
from src.system_controller import SystemController


GESTURE_NAMES = {
    "VOLUME_CONTROL": "Volume Control",
    "BRIGHTNESS_CONTROL": "Brightness Control",
    "MUTE": "Mute / Unmute",
    "PLAY_PAUSE": "Play / Pause",
    "OPEN_PALM": "Open Palm",
    "SWIPE_LEFT": "Previous Track",
    "SWIPE_RIGHT": "Next Track",
    "ACTIVATE": "Activate Gesture",
    "PAUSE": "System Pause Gesture",
    "UNKNOWN": "Unknown Gesture"
}


# ----------------------------------------
# CALIBRATION SETTINGS
# ----------------------------------------

# VOLUME CALIBRATION
VOLUME_MIN_DISTANCE = 0.18
VOLUME_MAX_DISTANCE = 0.75

VOLUME_SMOOTHING = 0.30
VOLUME_DEADBAND = 2
VOLUME_UPDATE_INTERVAL = 0.06


# BRIGHTNESS CALIBRATION
BRIGHTNESS_MIN_DISTANCE = 0.18
BRIGHTNESS_MAX_DISTANCE = 0.75

BRIGHTNESS_SMOOTHING = 0.25
BRIGHTNESS_DEADBAND = 3
BRIGHTNESS_UPDATE_INTERVAL = 0.20



def distance_to_percentage(distance, minimum, maximum):

    distance = max(minimum, min(maximum, distance))

    percentage = (
        (distance - minimum) / (maximum - minimum)
    ) * 100

    return round(percentage)


def smooth_value(previous, current, alpha):

    if previous is None:
        return current

    return (
        alpha * current
        + (1 - alpha) * previous
    )


def get_palm_center(landmarks):

    palm_points = [0, 5, 9, 13, 17]

    x = sum(landmarks[i][1] for i in palm_points) / len(palm_points)
    y = sum(landmarks[i][2] for i in palm_points) / len(palm_points)

    return int(x), int(y)


def main():

    controller = SystemController()

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("ERROR: Could not open webcam.")
        return

    detector = HandDetector(
        max_hands=1,
        detection_confidence=0.7,
        tracking_confidence=0.7
    )

    recognizer = GestureRecognizer()
    manager = GestureManager()

    # Swipe settings
    swipe_history = deque()

    swipe_threshold = 0.18
    swipe_window = 0.65
    swipe_cooldown = 0.9

    last_swipe_time = 0

    # Smoothing state
    smoothed_volume = None
    smoothed_brightness = None

    # Last applied values
    last_volume_applied = None
    last_brightness_applied = None

    # Independent update timers
    last_volume_update = 0
    last_brightness_update = 0

    target_volume = None
    target_brightness = None

    last_action_display = "Waiting for activation"

    print("=" * 45)
    print("SMART GESTURE SYSTEM CONTROLLER")
    print("=" * 45)
    print("Show thumbs up to activate.")
    print("Press Q to exit.")

    try:

        while True:

            success, image = camera.read()

            if not success:
                print("ERROR: Unable to read webcam frame.")
                break

            image = cv2.flip(image, 1)

            frame_width = image.shape[1]

            results = detector.find_hands(image)
            detector.draw_landmarks(image)

            gesture = "UNKNOWN"

            volume_distance = 0
            brightness_distance = 0

            target_volume = None
            target_brightness = None

            current_time = time.monotonic()

            status_color = (0, 0, 255)

            # --------------------------------
            # HAND RECOGNITION
            # --------------------------------

            if results.multi_hand_landmarks:

                landmarks = detector.get_landmarks(image)

                recognition = recognizer.recognize(landmarks)

                gesture = recognition["gesture"]

                volume_distance = recognition["volume_distance"]
                brightness_distance = recognition["brightness_distance"]

                status_color = (0, 255, 0)

                # --------------------------------
                # SWIPE RECOGNITION
                # --------------------------------

                if gesture == "OPEN_PALM":

                    palm_x, palm_y = get_palm_center(landmarks)

                    swipe_history.append(
                        (current_time, palm_x)
                    )

                    while (
                        swipe_history
                        and current_time - swipe_history[0][0]
                        > swipe_window
                    ):
                        swipe_history.popleft()

                    if len(swipe_history) >= 3:

                        start_x = swipe_history[0][1]
                        end_x = swipe_history[-1][1]

                        movement = (
                            end_x - start_x
                        ) / frame_width

                        if (
                            current_time - last_swipe_time
                            >= swipe_cooldown
                        ):

                            if movement >= swipe_threshold:

                                gesture = "SWIPE_RIGHT"
                                last_swipe_time = current_time
                                swipe_history.clear()

                            elif movement <= -swipe_threshold:

                                gesture = "SWIPE_LEFT"
                                last_swipe_time = current_time
                                swipe_history.clear()

                else:
                    swipe_history.clear()

            else:
                swipe_history.clear()

            # --------------------------------
            # GESTURE MANAGER
            # --------------------------------

            manager_status = manager.update(gesture)

            active = manager_status["system_active"]
            control_mode = manager_status["control_mode"]

            # --------------------------------
            # VOLUME CONTROL
            # --------------------------------

            if active and control_mode == "VOLUME_CONTROL":

                smoothed_volume = smooth_value(
                smoothed_volume,
                volume_distance,
                VOLUME_SMOOTHING
            )

                target_volume = distance_to_percentage(
                    smoothed_volume,
                    VOLUME_MIN_DISTANCE,
                    VOLUME_MAX_DISTANCE
                )

                # Check the volume update interval independently.
                if (
                    current_time - last_volume_update
                    >= VOLUME_UPDATE_INTERVAL
                ):

                    # Apply volume only when the change reaches its deadband.
                    if (
                        last_volume_applied is None
                        or abs(target_volume - last_volume_applied)
                        >= VOLUME_DEADBAND
                    ):

                        try:

                            actual_volume = controller.set_volume(
                                target_volume
                            )

                            last_volume_applied = target_volume

                            last_action_display = (
                                f"Volume: {actual_volume}%"
                            )

                        except Exception as error:

                            print("VOLUME ERROR:", error)

                    # Update the timer even if the deadband was not reached.
                    last_volume_update = current_time

            # --------------------------------
            # BRIGHTNESS CONTROL
            # --------------------------------

            elif active and control_mode == "BRIGHTNESS_CONTROL":

                smoothed_brightness = smooth_value(
                    smoothed_brightness,
                    brightness_distance,
                    BRIGHTNESS_SMOOTHING
                )

                target_brightness = distance_to_percentage(
                    smoothed_brightness,
                    BRIGHTNESS_MIN_DISTANCE,
                    BRIGHTNESS_MAX_DISTANCE
                )

                # Check the brightness update interval independently.
                if (
                    current_time - last_brightness_update
                    >= BRIGHTNESS_UPDATE_INTERVAL
                ):

                    # Apply brightness only when the change reaches its deadband.
                    if (
                        last_brightness_applied is None
                        or abs(
                            target_brightness - last_brightness_applied
                        ) >= BRIGHTNESS_DEADBAND
                    ):

                        try:

                            controller.set_brightness(
                                target_brightness
                            )

                            last_brightness_applied = target_brightness

                            last_action_display = (
                                f"Brightness: {target_brightness}%"
                            )

                        except Exception as error:

                            print("BRIGHTNESS ERROR:", error)

                    # Update the timer even if the deadband was not reached.
                    last_brightness_update = current_time

            # --------------------------------
            # ONE-SHOT ACTIONS
            # --------------------------------

            action = manager_status["action"]

            if action is not None:

                try:

                    if action == "MUTE":

                        muted = controller.toggle_mute()

                        last_action_display = (
                            "System Muted"
                            if muted else "System Unmuted"
                        )

                    elif action == "PLAY_PAUSE":

                        controller.toggle_play_pause()

                        last_action_display = "Play / Pause"

                    elif action == "SWIPE_LEFT":

                        controller.previous_track()

                        last_action_display = "Previous Track"

                    elif action == "SWIPE_RIGHT":

                        controller.next_track()

                        last_action_display = "Next Track"

                    elif action == "SYSTEM_ACTIVATED":

                        last_action_display = "System Activated"

                    elif action == "SYSTEM_PAUSED":

                        last_action_display = "System Paused"

                    print("ACTION:", last_action_display)

                except Exception as error:

                    print("ACTION ERROR:", error)

                    last_action_display = f"Action Error: {action}"

            # --------------------------------
            # DISPLAY
            # --------------------------------

            gesture_name = GESTURE_NAMES.get(
                gesture,
                "Unknown Gesture"
            )

            cv2.putText(
                image,
                "SMART GESTURE CONTROLLER",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Gesture: {gesture_name}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                status_color,
                2
            )

            system_status = (
                "SYSTEM ACTIVE" if active else "SYSTEM INACTIVE"
            )

            system_color = (
                (0, 255, 0) if active else (0, 0, 255)
            )

            cv2.putText(
                image,
                system_status,
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                system_color,
                2
            )

            cv2.putText(
                image,
                f"Control Mode: {control_mode or 'NONE'}",
                (20, 160),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 0),
                2
            )

            cv2.putText(
                image,
                f"Last Action: {last_action_display}",
                (20, 200),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.putText(
                image,
                f"Volume Distance: {volume_distance}",
                (20, 240),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 0),
                1
            )

            cv2.putText(
                image,
                f"Brightness Distance: {brightness_distance}",
                (20, 270),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 0),
                1
            )

            if target_volume is not None:

                cv2.putText(
                    image,
                    f"Target Volume: {target_volume}%",
                    (20, 310),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 255),
                    2
                )

            if target_brightness is not None:

                cv2.putText(
                    image,
                    f"Target Brightness: {target_brightness}%",
                    (20, 310),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 255),
                    2
                )

            cv2.putText(
                image,
                "Press Q to exit",
                (20, image.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                1
            )

            cv2.imshow(
                "Smart Gesture System Controller",
                image
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        detector.close()
        cv2.destroyAllWindows()

        print("Application closed successfully.")


if __name__ == "__main__":
    main()
