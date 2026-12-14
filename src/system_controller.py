
import os
import ctypes
import time

from pycaw.pycaw import AudioUtilities
import screen_brightness_control as sbc


class SystemController:

    def __init__(self):

        if os.name != "nt":
            raise OSError("This controller requires Windows.")

        devices = AudioUtilities.GetSpeakers()
        self.volume = devices.EndpointVolume

        print("System Controller initialized.")

    # --------------------------------
    # VOLUME CONTROL
    # --------------------------------

    def set_volume(self, percentage):

        percentage = max(0, min(100, float(percentage)))

        self.volume.SetMasterVolumeLevelScalar(
            percentage / 100.0,
            None
        )

        return self.get_volume()

    def get_volume(self):

        raw_volume = self.volume.GetMasterVolumeLevelScalar()

        return round(float(raw_volume) * 100, 1)

    # --------------------------------
    # MUTE CONTROL
    # --------------------------------

    def toggle_mute(self):

        current_mute = self.volume.GetMute()
        new_mute = not bool(current_mute)

        self.volume.SetMute(new_mute, None)

        return new_mute

    # --------------------------------
    # BRIGHTNESS CONTROL
    # --------------------------------

    def set_brightness(self, percentage):

        percentage = max(0, min(100, int(percentage)))

        sbc.set_brightness(percentage)

        return self.get_brightness()

    def get_brightness(self):

        brightness_data = []

        try:
            monitors = sbc.list_monitors()

            for monitor in monitors:

                try:
                    value = sbc.get_brightness(display=monitor)

                    if isinstance(value, list):
                        value = value[0] if value else None

                    brightness_data.append({
                        "monitor": monitor,
                        "brightness": value
                    })

                except Exception as error:

                    brightness_data.append({
                        "monitor": monitor,
                        "brightness": None,
                        "error": str(error)
                    })

        except Exception:

            # Fallback if monitor enumeration fails
            values = sbc.get_brightness()

            if not isinstance(values, list):
                values = [values]

            for index, value in enumerate(values):

                brightness_data.append({
                    "monitor": f"Monitor {index + 1}",
                    "brightness": value
                })

        return brightness_data

    # --------------------------------
    # MEDIA CONTROL
    # --------------------------------

    @staticmethod
    def press_media_key(key_code):

        KEYEVENTF_KEYUP = 0x0002

        ctypes.windll.user32.keybd_event(
            key_code, 0, 0, 0
        )

        time.sleep(0.05)

        ctypes.windll.user32.keybd_event(
            key_code, 0, KEYEVENTF_KEYUP, 0
        )

    def toggle_play_pause(self):

        VK_MEDIA_PLAY_PAUSE = 0xB3

        self.press_media_key(VK_MEDIA_PLAY_PAUSE)

        return "PLAY_PAUSE"

    def next_track(self):

        VK_MEDIA_NEXT_TRACK = 0xB0

        self.press_media_key(VK_MEDIA_NEXT_TRACK)

        return "NEXT_TRACK"

    def previous_track(self):

        VK_MEDIA_PREV_TRACK = 0xB1

        self.press_media_key(VK_MEDIA_PREV_TRACK)

        return "PREVIOUS_TRACK"
