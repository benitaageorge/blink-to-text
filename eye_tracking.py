
import cv2
import mediapipe as mp
import time
import threading


# ==========================================
# 1. SHARED STATE FOR FLASK
# ==========================================

detection_state = {
    "active": False,
    "morse": "",
    "decoded": "",
    "error": None
}

state_lock = threading.Lock()


# ==========================================
# 2. MAIN DETECTION FUNCTION
# ==========================================

def run_detection(stop_event, show_window=False):

    global detection_state

    camera = None
    detector = None

    try:

        # Reset output when starting a new session
        with state_lock:
            detection_state["morse"] = ""
            detection_state["decoded"] = ""
            detection_state["error"] = None
            detection_state["active"] = True

        # ==========================================
        # 3. INITIALIZE MEDIAPIPE
        # ==========================================

        BaseOptions = mp.tasks.BaseOptions
        FaceLandmarker = mp.tasks.vision.FaceLandmarker
        FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = FaceLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path="models/face_landmarker.task"
            ),
            running_mode=RunningMode.VIDEO,
            num_faces=1,
            output_face_blendshapes=True
        )

        detector = FaceLandmarker.create_from_options(options)

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            raise RuntimeError("Cannot access webcam")

        frame_number = 0
        # ==========================================
        # 4. BLINK DETECTION VARIABLES
        # ==========================================

        blink_threshold = 0.6

        eyes_closed = False
        blink_start_time = 0
        last_blink_duration = 0

        # ==========================================
        # 5. MORSE TIMING VARIABLES
        # ==========================================

        dot_dash_threshold = 0.35

        letter_pause = 1.5
        word_pause = 4.0

        last_blink_end = None

        current_letter = ""
        morse_code = ""
        decoded_text = ""

        letter_finalized = False
        word_space_added = False

        # ==========================================
        # 6. MORSE CODE DICTIONARY
        # ==========================================

        morse_dictionary = {
            ".-": "A",
            "-...": "B",
            "-.-.": "C",
            "-..": "D",
            ".": "E",
            "..-.": "F",
            "--.": "G",
            "....": "H",
            "..": "I",
            ".---": "J",
            "-.-": "K",
            ".-..": "L",
            "--": "M",
            "-.": "N",
            "---": "O",
            ".--.": "P",
            "--.-": "Q",
            ".-.": "R",
            "...": "S",
            "-": "T",
            "..-": "U",
            "...-": "V",
            ".--": "W",
            "-..-": "X",
            "-.--": "Y",
            "--..": "Z",

            "-----": "0",
            ".----": "1",
            "..---": "2",
            "...--": "3",
            "....-": "4",
            ".....": "5",
            "-....": "6",
            "--...": "7",
            "---..": "8",
            "----.": "9"
        }

        # ==========================================
        # 7. MAIN WEBCAM LOOP
        # ==========================================

        while camera.isOpened() and not stop_event.is_set():

            success, frame = camera.read()

            if not success:
                raise RuntimeError("Cannot read webcam frame")

            current_time = time.perf_counter()

            # ==========================================
            # 8. CHECK PAUSES
            # ==========================================

            if last_blink_end is not None:

                pause_duration = current_time - last_blink_end

                # End of a letter
                if pause_duration >= letter_pause and not letter_finalized:

                    if current_letter:

                        decoded_letter = morse_dictionary.get(
                            current_letter, "?"
                        )

                        decoded_text += decoded_letter

                        print(f"Decoded letter: {decoded_letter}")

                        current_letter = ""
                        morse_code += " "

                        with state_lock:
                            detection_state["decoded"] = decoded_text
                            detection_state["morse"] = morse_code

                    letter_finalized = True

                # End of a word
                if pause_duration >= word_pause and not word_space_added:

                    if decoded_text and not decoded_text.endswith(" "):

                        decoded_text += " "

                        morse_code = morse_code.rstrip() + " / "

                        print("Word completed!")

                        with state_lock:
                            detection_state["decoded"] = decoded_text
                            detection_state["morse"] = morse_code

                    word_space_added = True

            # ==========================================
            # 9. PREPARE FRAME FOR MEDIAPIPE
            # ==========================================

            rgb_frame = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp_ms = frame_number * 33
            frame_number += 1

            result = detector.detect_for_video(
                mp_image, timestamp_ms
            )

            # ==========================================
            # 10. DETECT FACIAL LANDMARKS
            # ==========================================

            if result.face_landmarks:

                landmarks = result.face_landmarks[0]

                height, width, _ = frame.shape

                for point in landmarks:

                    x = int(point.x * width)
                    y = int(point.y * height)

                    if show_window:
                        cv2.circle(
                            frame,
                            (x, y),
                            1,
                            (0, 255, 0),
                            -1
                        )

                # ==========================================
                # 11. READ EYE BLINK SCORES
                # ==========================================

                if result.face_blendshapes:

                    categories = result.face_blendshapes[0]

                    scores = {
                        category.category_name: category.score
                        for category in categories
                    }

                    left = scores.get("eyeBlinkLeft", 0)
                    right = scores.get("eyeBlinkRight", 0)

                    currently_closed = (
                        left >= blink_threshold
                        and right >= blink_threshold
                    )

                    # Detect blink start
                    if currently_closed and not eyes_closed:

                        eyes_closed = True
                        blink_start_time = current_time

                    # Detect blink end
                    elif not currently_closed and eyes_closed:

                        eyes_closed = False

                        duration = current_time - blink_start_time

                        if duration >= 0.08:

                            last_blink_duration = duration

                            # Classify as dot or dash
                            if duration < dot_dash_threshold:
                                symbol = "."
                            else:
                                symbol = "-"

                            current_letter += symbol
                            morse_code += symbol

                            # Reset pause flags
                            last_blink_end = current_time
                            letter_finalized = False
                            word_space_added = False

                            print(
                                f"Blink: {duration:.3f}s | "
                                f"Symbol: {symbol} | "
                                f"Morse: {morse_code}"
                            )

                            with state_lock:
                                detection_state["morse"] = morse_code
                                detection_state["decoded"] = decoded_text

                        else:

                            print("Ignored: blink too short")

                    # ==========================================
                    # 12. DISPLAY EYE INFORMATION
                    # ==========================================

                    if show_window:

                        status = (
                            "EYES CLOSED"
                            if eyes_closed
                            else "EYES OPEN"
                        )

                        cv2.putText(
                            frame,
                            f"Left eye: {left:.2f}",
                            (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 255, 0),
                            2
                        )

                        cv2.putText(
                            frame,
                            f"Right eye: {right:.2f}",
                            (20, 75),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 255, 0),
                            2
                        )

                        cv2.putText(
                            frame,
                            status,
                            (20, 115),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0, 0, 255) if eyes_closed else (0, 255, 0),
                            2
                        )

                        cv2.putText(
                            frame,
                            f"Last blink: {last_blink_duration:.3f}s",
                            (20, 155),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 255, 255),
                            2
                        )

            # ==========================================
            # 13. DISPLAY MORSE AND ENGLISH
            # ==========================================

            if show_window:

                cv2.putText(
                    frame,
                    f"Morse: {morse_code}",
                    (20, 200),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Text: {decoded_text}",
                    (20, 245),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                cv2.imshow(
                    "BLINKCODE - Morse Translator",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    stop_event.set()
                    break

    except Exception as error:

        print(f"Detection error: {error}")

        with state_lock:
            detection_state["error"] = str(error)

    finally:

        # ==========================================
        # 14. RELEASE RESOURCES
        # ==========================================

        if camera is not None:
            camera.release()

        if detector is not None:
            detector.close()

        if show_window:
            cv2.destroyAllWindows()

        with state_lock:
            detection_state["active"] = False


# ==========================================
# 15. RUN INDEPENDENTLY FOR TESTING
# ==========================================

if __name__ == "__main__":

    stop_event = threading.Event()

    try:
        run_detection(stop_event, show_window=True)

    except KeyboardInterrupt:
        stop_event.set()
