import cv2
import RPi.GPIO as GPIO


MOTOR_CHANNELS = ((18, 22, 27), (23, 25, 24))  # PWM, reverse, forward (BCM)
COMMANDS = {
    "forward": {ord("w"), 82, 65362, 2490368, 16777235},
    "stop": {ord("s"), 84, 65364, 2621440, 16777237},
    "left": {ord("a"), 81, 65361, 2424832, 16777234},
    "right": {ord("d"), 83, 65363, 2555904, 16777236},
    "quit": {ord("q")},
}


class Motors:
    def __init__(self, frequency):
        self.frequency = frequency
        self.pins = []
        self.pwms = []
        self.speeds = [0, 0]

    def __enter__(self):
        GPIO.setmode(GPIO.BCM)
        try:
            for channels in MOTOR_CHANNELS:
                for pin in channels:
                    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)
                    self.pins.append(pin)
                pwm = GPIO.PWM(channels[0], self.frequency)
                self.pwms.append(pwm)
                pwm.start(0)
        except BaseException:
            self.close()
            raise
        return self

    def drive(self, left, right):
        for index, speed in enumerate((left, right)):
            if speed == self.speeds[index]:
                continue
            _, reverse, forward = MOTOR_CHANNELS[index]
            pwm = self.pwms[index]
            pwm.ChangeDutyCycle(0)
            GPIO.output(reverse, speed < 0)
            GPIO.output(forward, speed > 0)
            pwm.ChangeDutyCycle(abs(speed))
            self.speeds[index] = speed

    def close(self):
        try:
            for pwm in self.pwms:
                pwm.stop()
        finally:
            if self.pins:
                GPIO.cleanup(self.pins)

    def __exit__(self, *_):
        self.close()


def open_camera():
    camera = cv2.VideoCapture(-1)
    if not camera.isOpened():
        camera.release()
        raise RuntimeError("Could not open the camera.")
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera


def read_frame(camera):
    ok, frame = camera.read()
    if not ok or frame is None:
        raise RuntimeError("Could not read a camera frame.")
    return cv2.flip(frame, -1)


def preprocess(frame):
    road = frame[frame.shape[0] // 2 :]
    yuv = cv2.cvtColor(road, cv2.COLOR_BGR2YUV)
    blurred = cv2.GaussianBlur(yuv, (3, 3), 0)
    return cv2.resize(blurred, (200, 66))


def read_command():
    key = cv2.waitKeyEx(1)
    return next((command for command, keys in COMMANDS.items() if key in keys), None)
