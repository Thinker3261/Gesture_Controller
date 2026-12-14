
import time


class GestureManager:

    def __init__(self):

        self.system_active = False

        self.stability_duration = 0.45
        self.cooldown_duration = 0.8
        self.neutral_duration = 0.30

        self.candidate_gesture = None
        self.candidate_start = 0

        self.last_action_time = 0

        self.armed = True
        self.neutral_start = None

        self.last_action = "Waiting for activation"

    def update(self, gesture):

        current_time = time.monotonic()
        action = None

        # --------------------------------
        # NEUTRAL RESET
        # --------------------------------

        if gesture == "UNKNOWN":

            if self.neutral_start is None:
                self.neutral_start = current_time

            elif (
                current_time - self.neutral_start
                >= self.neutral_duration
            ):
                self.armed = True
                self.candidate_gesture = None

            self.candidate_gesture = None

            return self.get_status()

        self.neutral_start = None

        # --------------------------------
        # CONTINUOUS CONTROLS
        # --------------------------------

        if gesture in (
            "VOLUME_CONTROL",
            "BRIGHTNESS_CONTROL"
        ):

            self.candidate_gesture = None

            if self.system_active:

                return self.get_status(
                    control_mode=gesture
                )

            return self.get_status()

        # --------------------------------
        # IGNORE ONE-SHOT ACTIONS
        # --------------------------------

        if not self.armed:
            return self.get_status()

        # --------------------------------
        # SWIPE ACTIONS
        # --------------------------------

        if gesture in ("SWIPE_LEFT", "SWIPE_RIGHT"):

            self.candidate_gesture = None

            if (
                self.system_active
                and current_time - self.last_action_time
                >= self.cooldown_duration
            ):

                action = gesture

                self.last_action_time = current_time
                self.armed = False
                self.last_action = action

            return self.get_status(action)

        # --------------------------------
        # STABILITY CHECK
        # --------------------------------

        if gesture != self.candidate_gesture:

            self.candidate_gesture = gesture
            self.candidate_start = current_time

            return self.get_status()

        if (
            current_time - self.candidate_start
            < self.stability_duration
        ):
            return self.get_status()

        if (
            current_time - self.last_action_time
            < self.cooldown_duration
        ):
            return self.get_status()

        # --------------------------------
        # ACTIVATE
        # --------------------------------

        if gesture == "ACTIVATE" and not self.system_active:

            self.system_active = True
            action = "SYSTEM_ACTIVATED"

        # --------------------------------
        # SYSTEM PAUSE
        # --------------------------------

        elif gesture == "PAUSE" and self.system_active:

            self.system_active = False
            action = "SYSTEM_PAUSED"

        # --------------------------------
        # MUTE / MEDIA
        # --------------------------------

        elif self.system_active:

            if gesture == "MUTE":
                action = "MUTE"

            elif gesture == "PLAY_PAUSE":
                action = "PLAY_PAUSE"

        # --------------------------------
        # SAVE ACTION
        # --------------------------------

        if action is not None:

            self.last_action = action
            self.last_action_time = current_time
            self.armed = False

        return self.get_status(action)

    def get_status(self, action=None, control_mode=None):

        return {
            "system_active": self.system_active,
            "action": action,
            "last_action": self.last_action,
            "control_mode": control_mode,
            "armed": self.armed
        }
