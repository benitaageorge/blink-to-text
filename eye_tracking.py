
import cv2
import mediapipe as mp
import time

# Initialize MediaPipe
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

frame_number = 0

# Blink detection variables
blink_threshold = 0.6
eyes_closed = False
blink_start_time = 0
last_blink_duration = 0

# Morse detection variables
dot_dash_threshold = 0.35
morse_code = ""

# Pause detection variables
last_blink_end = None
letter_pause = 1.0
word_pause = 2.0

while camera.isOpened():

    success, frame = camera.read()

    if not success:
        print("Cannot access webcam")
        break

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb_frame
    )

    timestamp_ms = frame_number * 33
    frame_number += 1

    result = detector.detect_for_video(
        mp_image, timestamp_ms
    )

    if result.face_landmarks:

        landmarks = result.face_landmarks[0]
        height, width, _ = frame.shape

        # Draw facial landmarks
        for point in landmarks:
            x = int(point.x * width)
            y = int(point.y * height)
            cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

        if result.face_blendshapes:

            categories = result.face_blendshapes[0]

            scores = {
                category.category_name: category.score
                for category in categories
            }

            left = scores.get("eyeBlinkLeft", 0)
            right = scores.get("eyeBlinkRight", 0)

            # Check whether both eyes are closed
            currently_closed = (
                left >= blink_threshold
                and right >= blink_threshold
            )

            current_time = time.perf_counter()

            # Detect start of blink
            if currently_closed and not eyes_closed:

                eyes_closed = True
                blink_start_time = current_time

            # Detect end of blink
            elif not currently_closed and eyes_closed:

                eyes_closed = False

                duration = current_time - blink_start_time

                if duration >= 0.08:

                    last_blink_duration = duration

                    # Classify blink as dot or dash
                    if duration < dot_dash_threshold:
                        symbol = "."
                    else:
                        symbol = "-"

                    # Detect pause since previous blink
                    if last_blink_end is not None:

                        pause_duration = (
                            blink_start_time - last_blink_end
                        )

                        if pause_duration >= word_pause:
                            morse_code += " / "

                        elif pause_duration >= letter_pause:
                            morse_code += " "

                    # Add new Morse symbol
                    morse_code += symbol

                    # Record when this blink ended
                    last_blink_end = current_time

                    print(
                        f"Blink: {duration:.3f}s | "
                        f"Symbol: {symbol} | "
                        f"Morse: {morse_code}"
                    )

                else:
                    print("Ignored: blink too short")

            # Display information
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

            status = "EYES CLOSED" if eyes_closed else "EYES OPEN"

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

            cv2.putText(
                frame,
                f"Morse: {morse_code}",
                (20, 200),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

    cv2.imshow("BLINKCODE - Morse Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
detector.close()
cv2.destroyAllWindows()
