
import cv2

# Access the laptop webcam
camera = cv2.VideoCapture(0)

while True:
    # Capture a frame
    success, frame = camera.read()

    if not success:
        print("Unable to access webcam")
        break

    # Display the webcam feed
    cv2.imshow("BLINKCODE - Live Camera", frame)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release camera resources
camera.release()
cv2.destroyAllWindows()
