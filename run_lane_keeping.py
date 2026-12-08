from pathlib import Path

import cv2
import numpy as np
from tensorflow.keras.models import load_model

from hardware import Motors, open_camera, preprocess, read_command, read_frame


MODEL_PATH = Path(__file__).resolve().parent / "model" / "lane_navigation_final.h5"
SPEED = 60


def drive_for_angle(motors, steering_angle):
    if steering_angle < 85:
        motors.drive(0, SPEED)
    elif steering_angle > 95:
        motors.drive(SPEED, 0)
    else:
        motors.drive(SPEED, SPEED)


def main():
    model = load_model(str(MODEL_PATH), compile=False)
    camera = open_camera()
    driving = False
    try:
        with Motors(frequency=500) as motors:
            while True:
                frame = read_frame(camera)
                processed = preprocess(frame)
                cv2.imshow("Camera", frame)
                cv2.imshow("Model input", processed)

                command = read_command()
                if command == "quit":
                    break
                if command == "forward":
                    driving = True
                elif command == "stop":
                    driving = False

                if driving:
                    inputs = processed[np.newaxis].astype(np.float32) / 255.0
                    prediction = model.predict(inputs, verbose=0)
                    steering_angle = int(np.asarray(prediction).item())
                    print(f"Steering angle: {steering_angle}")
                    drive_for_angle(motors, steering_angle)
                else:
                    motors.drive(0, 0)
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
