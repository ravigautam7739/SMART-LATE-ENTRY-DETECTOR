import cv2
import numpy as np
import openpyxl
import time
import re

from pathlib import Path
from datetime import datetime, time as dt_time
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment


# ==========================================
# SMART LATE ENTRY DETECTOR
# Innovate Tech Learning
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "face_dataset"
EXCEL_FILE = BASE_DIR / "Late_Attendance.xlsx"

FACE_SIZE = (200, 200)
RECOGNITION_THRESHOLD = 75

# Set your office reporting time here
REPORTING_TIME = dt_time(8, 30)

# Seconds before the same person can be checked again
RECOGNITION_COOLDOWN = 3

DATASET_DIR.mkdir(exist_ok=True)


# ==========================================
# FACE DETECTOR
# ==========================================

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

if face_detector.empty():
    raise RuntimeError("Could not load face detector.")


def prepare_face(face):
    face = cv2.equalizeHist(face)
    return cv2.resize(face, FACE_SIZE)


# ==========================================
# EXCEL SETUP
# ==========================================

def initialize_excel():

    if EXCEL_FILE.exists():
        workbook = openpyxl.load_workbook(EXCEL_FILE)
        sheet = workbook.active

        if sheet.max_row == 1 and sheet.cell(1, 1).value is None:
            sheet.append([
                "Name", "Date", "Time",
                "Status", "Reporting Time"
            ])
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Late Attendance"

        sheet.append([
            "Name",
            "Date",
            "Time",
            "Status",
            "Reporting Time"
        ])

    # Style headers
    for cell in sheet[1]:
        cell.fill = PatternFill(
            "solid",
            fgColor="172554"
        )
        cell.font = Font(
            color="FFFFFF",
            bold=True
        )
        cell.alignment = Alignment(
            horizontal="center"
        )

    sheet.freeze_panes = "A2"
    sheet.column_dimensions["A"].width = 22
    sheet.column_dimensions["B"].width = 16
    sheet.column_dimensions["C"].width = 16
    sheet.column_dimensions["D"].width = 18
    sheet.column_dimensions["E"].width = 20

    workbook.save(EXCEL_FILE)

    return workbook, sheet


# ==========================================
# GET TODAY'S ATTENDANCE
# ==========================================

def get_today_attendance(sheet):

    today = datetime.now().date()
    records = {}

    for row in range(2, sheet.max_row + 1):

        name = sheet.cell(row, 1).value
        date_value = sheet.cell(row, 2).value

        if not name or not date_value:
            continue

        if isinstance(date_value, datetime):
            record_date = date_value.date()
        else:
            try:
                record_date = datetime.strptime(
                    str(date_value)[:10],
                    "%Y-%m-%d"
                ).date()
            except ValueError:
                continue

        if record_date == today:
            records[name] = row

    return records


# ==========================================
# MARK ATTENDANCE
# ==========================================

def mark_attendance(name, workbook, sheet):

    now = datetime.now()

    existing = get_today_attendance(sheet)

    if name in existing:
        return "ALREADY MARKED"

    is_late = now.time() > REPORTING_TIME

    status = "LATE" if is_late else "ON TIME"

    sheet.append([
        name,
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M:%S"),
        status,
        REPORTING_TIME.strftime("%H:%M:%S")
    ])

    row = sheet.max_row

    # Apply status-based formatting
    if is_late:
        fill = PatternFill(
            "solid",
            fgColor="FFC7CE"
        )
        font = Font(
            color="9C0006",
            bold=True
        )
    else:
        fill = PatternFill(
            "solid",
            fgColor="C6EFCE"
        )
        font = Font(
            color="006100",
            bold=True
        )

    for cell in sheet[row]:
        cell.fill = fill
        cell.alignment = Alignment(
            horizontal="center"
        )

    sheet.cell(row, 4).font = font

    workbook.save(EXCEL_FILE)

    return status


# ==========================================
# TRAIN FACE RECOGNITION
# ==========================================

def train_model():

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    training_faces = []
    training_labels = []
    label_names = {}

    current_label = 0

    for person_dir in sorted(DATASET_DIR.iterdir()):

        if not person_dir.is_dir():
            continue

        image_files = list(person_dir.glob("*.jpg"))

        if not image_files:
            continue

        label_names[current_label] = person_dir.name

        for image_path in image_files:

            image = cv2.imread(
                str(image_path),
                cv2.IMREAD_GRAYSCALE
            )

            if image is None:
                continue

            training_faces.append(
                prepare_face(image)
            )

            training_labels.append(current_label)

        current_label += 1

    if not training_faces:
        print("No registered faces found!")
        return None, None

    recognizer.train(
        training_faces,
        np.array(training_labels, dtype=np.int32)
    )

    print("Face recognition model trained!")

    return recognizer, label_names


# ==========================================
# REGISTER PERSON
# ==========================================

def register_person():

    name = input("Enter person's name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    folder_name = re.sub(
        r'[<>:"/\\|?*]',
        "",
        name
    ).strip(" .")

    if not folder_name:
        print("Invalid name.")
        return

    person_dir = DATASET_DIR / folder_name
    person_dir.mkdir(exist_ok=True)

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera not available!")
        return

    count = 0
    frame_number = 0

    print("Look at the camera.")
    print("Capturing 40 samples. Press Q to stop.")

    try:
        while count < 40:

            ret, frame = cap.read()

            if not ret:
                print("Camera frame unavailable.")
                break

            frame = cv2.flip(frame, 1)

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            faces = face_detector.detectMultiScale(
                gray,
                scaleFactor=1.2,
                minNeighbors=5,
                minSize=(80, 80)
            )

            for (x, y, w, h) in faces:

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                frame_number += 1

                if frame_number % 3 == 0:

                    face = prepare_face(
                        gray[y:y+h, x:x+w]
                    )

                    image_path = (
                        person_dir /
                        f"{int(time.time() * 1000)}_{count}.jpg"
                    )

                    cv2.imwrite(
                        str(image_path),
                        face
                    )

                    count += 1

                    if count >= 40:
                        break

            cv2.putText(
                frame,
                f"Samples: {count}/40",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Register Face",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

    print(f"Registration saved: {count} samples.")


# ==========================================
# LIVE LATE ENTRY DETECTOR
# ==========================================

def start_system():

    recognizer, label_names = train_model()

    if recognizer is None:
        return

    workbook, sheet = initialize_excel()

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        workbook.close()
        print("Camera not available!")
        return

    last_seen = {}
    last_name = "Waiting for face..."
    last_status = "SYSTEM READY"
    last_color = (0, 255, 255)

    print("Late Entry Detector started!")
    print("Press Q to exit.")

    try:
        while True:

            ret, frame = cap.read()

            if not ret:
                print("Camera frame unavailable.")
                break

            frame = cv2.flip(frame, 1)

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            faces = face_detector.detectMultiScale(
                gray,
                scaleFactor=1.2,
                minNeighbors=5,
                minSize=(80, 80)
            )

            for (x, y, w, h) in faces:

                face = prepare_face(
                    gray[y:y+h, x:x+w]
                )

                label, confidence = recognizer.predict(face)

                if (
                    label in label_names
                    and confidence < RECOGNITION_THRESHOLD
                ):

                    name = label_names[label]
                    color = (0, 255, 0)

                    current_time = time.time()

                    if (
                        current_time - last_seen.get(name, 0)
                        >= RECOGNITION_COOLDOWN
                    ):

                        last_seen[name] = current_time

                        result = mark_attendance(
                            name,
                            workbook,
                            sheet
                        )

                        last_name = name

                        if result == "LATE":
                            last_status = "LATE ENTRY ALERT!"
                            last_color = (0, 0, 255)

                        elif result == "ON TIME":
                            last_status = "ATTENDANCE MARKED - ON TIME"
                            last_color = (0, 255, 0)

                        else:
                            last_status = "ALREADY MARKED TODAY"
                            last_color = (0, 255, 255)

                else:

                    name = "UNKNOWN"
                    color = (0, 0, 255)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x+w, y+h),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    name,
                    (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2
                )

            # Dashboard overlay
            cv2.rectangle(
                frame,
                (0, 0),
                (frame.shape[1], 125),
                (15, 15, 30),
                -1
            )

            cv2.putText(
                frame,
                "SMART LATE ENTRY DETECTOR",
                (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                datetime.now().strftime("%I:%M:%S %p"),
                (15, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                last_status,
                (15, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                last_color,
                2
            )

            cv2.imshow(
                "Innovate Tech Learning",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        workbook.save(EXCEL_FILE)
        workbook.close()

    print("Attendance system stopped.")


# ==========================================
# MAIN MENU
# ==========================================

def main():

    while True:

        print("\n" + "=" * 45)
        print("       SMART LATE ENTRY DETECTOR")
        print("=" * 45)

        print("1. Register New Person")
        print("2. Start Late Entry Detection")
        print("3. Exit")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            register_person()

        elif choice == "2":
            start_system()

        elif choice == "3":
            break

        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()
