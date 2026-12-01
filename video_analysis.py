import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# Dot numbers
R_OUTER, R_INNER, R_IRIS = 33, 133, 468
L_INNER, L_OUTER, L_IRIS = 362, 263, 473
FACE_LEFT, FACE_RIGHT, NOSE = 234, 454, 1


def eye_position(lm, outer, inner, iris):
    left_x = min(lm[outer].x, lm[inner].x)
    right_x = max(lm[outer].x, lm[inner].x)
    return (lm[iris].x - left_x) / (right_x - left_x)


def head_position(lm):
    return (lm[NOSE].x - lm[FACE_LEFT].x) / (lm[FACE_RIGHT].x - lm[FACE_LEFT].x)


def analyze_video(video_file):
    # A new face finder for every video (video mode needs fresh timestamps)
    options = vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path="face_landmarker.task"),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
    )
    landmarker = vision.FaceLandmarker.create_from_options(options)

    video = cv2.VideoCapture(video_file)
    fps = video.get(cv2.CAP_PROP_FPS)

    frame_no = 0
    checked = 0
    looking = 0
    timeline = []
    second_votes = []

    while True:
        ok, frame = video.read()
        if not ok:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = landmarker.detect_for_video(mp_image, int(frame_no * 1000 / fps))

        if result.face_landmarks:
            lm = result.face_landmarks[0]
            eye = (eye_position(lm, R_OUTER, R_INNER, R_IRIS) +
                   eye_position(lm, L_OUTER, L_INNER, L_IRIS)) / 2
            head = head_position(lm)
            is_looking = (0.40 < eye < 0.60) and (0.35 < head < 0.65)

            checked += 1
            looking += int(is_looking)
            second_votes.append(int(is_looking))

        if (frame_no + 1) % round(fps) == 0 and second_votes:
            timeline.append(round(sum(second_votes) / len(second_votes)))
            second_votes = []

        frame_no += 1

    video.release()

    if checked == 0:
        return {"error": "No face detected in the video"}

    return {
        "eye_contact_percent": round(100 * looking / checked),
        "timeline": timeline,
        "frames_checked": checked,
    }