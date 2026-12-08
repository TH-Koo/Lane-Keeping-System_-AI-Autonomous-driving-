from pathlib import Path
from tempfile import mkdtemp

import cv2

from hardware import Motors, open_camera, preprocess, read_command, read_frame


CAPTURE_ROOT = Path(__file__).resolve().parent / "data" / "captures"
SPEED = 80
DRIVING_STATES = {
    "left": (-SPEED, SPEED, 45),
    "forward": (SPEED, SPEED, 90),
    "right": (SPEED, -SPEED, 135),
    "stop": (0, 0, None),
}


def main():
    CAPTURE_ROOT.mkdir(parents=True, exist_ok=True)
    output = Path(mkdtemp(prefix="session-", dir=str(CAPTURE_ROOT)))
    print(f"Saving captures to {output}")
    camera = open_camera()
    state = "stop"
    index = 0
    try:
        with Motors(frequency=100) as motors:
            while True:
                frame = read_frame(camera)
                processed = preprocess(frame)
                cv2.imshow("Camera", frame)
                cv2.imshow("Training capture", processed)

                command = read_command()
                if command == "quit":
                    break
                if command in DRIVING_STATES:
                    state = command

                left, right, label = DRIVING_STATES[state]
                motors.drive(left, right)
                if label is not None:
                    path = output / f"train_{index:05d}_{label:03d}.png"
                    if not cv2.imwrite(str(path), processed):
                        raise OSError(f"Could not save {path}")
                    index += 1
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
