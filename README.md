# SMART LATE ENTRY DETECTOR

### Face Recognition-Based Attendance Management System

A Python-based attendance monitoring system that uses computer vision and face recognition to identify registered individuals, record their attendance, and automatically detect late arrivals.

Developed under **Innovate Tech Learning**.

## Overview

The Smart Late Entry Detector is designed to simplify attendance monitoring using a webcam and automated face recognition.

The application allows users to register individuals by capturing face samples, recognize registered faces in real time, and maintain attendance records in an Excel workbook.

It compares the detected attendance time with a configurable reporting time and automatically marks the attendance as **ON TIME** or **LATE**.

## Features

- **Face Registration:** Register individuals using a webcam.
- **Face Recognition:** Recognize registered individuals using LBPH face recognition.
- **Live Camera Detection:** Detect faces through a real-time webcam feed.
- **Automatic Attendance:** Record attendance when a registered face is recognized.
- **Late Entry Detection:** Compare attendance time against the configured reporting time.
- **Duplicate Prevention:** Prevent multiple attendance entries for the same person on the same date.
- **Excel Integration:** Automatically save attendance records in an Excel workbook.
- **Color-Coded Status:** Highlight late and on-time attendance records using different colors.
- **Live Dashboard:** Display the system name, current time, detected person, and attendance status.

## Technologies Used

- Python
- OpenCV
- OpenCV Contrib
- NumPy
- OpenPyXL
- Haar Cascade Face Detection
- LBPH Face Recognition
- Excel Workbook Automation

## Project Structure

```text
smart-late-entry-detector/
│
├── late_att_detector.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── face_dataset/              # Created automatically
│   └── Person_Name/
│       └── face_samples.jpg
│
└── Late_Attendance.xlsx       # Generated automatically
```

The `face_dataset` directory and Excel workbook are generated locally when the application runs. They are not included in the repository.

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ravigautam7739/smart-late-entry-detector.git
```

### 2. Navigate to the Project Directory

```bash
cd smart-late-entry-detector
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** OpenCV Contrib is required because the project uses the LBPH face recognizer.

## How to Run

Start the application:

```bash
python late_att_detector.py
```

The main menu provides three options:

```text
=============================================
       SMART LATE ENTRY DETECTOR
=============================================

1. Register New Person
2. Start Late Entry Detection
3. Exit
```

### Step 1: Register a Person

1. Select option `1`.
2. Enter the person's name.
3. Allow the application to access your webcam.
4. Look toward the camera while face samples are captured.
5. The application attempts to capture 40 face samples.
6. Press `Q` to stop registration early.

### Step 2: Start Attendance Detection

1. Select option `2`.
2. The application trains its face recognition model using registered face samples.
3. The webcam starts detecting faces.
4. When a registered person is recognized, attendance is recorded automatically.
5. The application displays the person's name and attendance status.

### Step 3: Exit

Press `Q` in the camera window to stop the detection system and return to the main menu.

## Configure Reporting Time

You can customize the office reporting time directly in the Python script.

Find:

```python
REPORTING_TIME = dt_time(8, 30)
```

For example, to change the reporting time to 9:00 AM:

```python
REPORTING_TIME = dt_time(9, 0)
```

The application compares the recognized person's attendance time with this value.

- Before or at the reporting time: `ON TIME`
- After the reporting time: `LATE`

## Excel Attendance Records

The application automatically generates:

`Late_Attendance.xlsx`

The workbook contains the following columns:

| Column | Description |
|---|---|
| Name | Recognized person's name |
| Date | Attendance date |
| Time | Attendance time |
| Status | ON TIME or LATE |
| Reporting Time | Configured reporting time |

The workbook also applies color-coded formatting:

- Green: On-time attendance
- Red: Late attendance

## Important Notes

- A working webcam is required.
- Register individuals before starting attendance detection.
- Face samples are stored locally inside `face_dataset`.
- The application uses LBPH face recognition and Haar Cascade face detection.
- Recognition performance can vary with lighting, camera quality, facial angle, and training samples.
- This is a demonstration project and should be tested and validated before being used for official attendance or employment decisions.
- Keep biometric data and attendance records private.

## Future Improvements

- Graphical attendance dashboard.
- Employee ID and department management.
- Daily, weekly, and monthly attendance reports.
- CSV and PDF report exports.
- Admin login and authentication.
- Improved face recognition models.
- Attendance analytics and visualizations.

## Author

**Innovate Tech Learning**

GitHub: https://github.com/ravigautam7739

---

If you find this project useful, consider giving the repository a ⭐ on GitHub.

**Built with Python, OpenCV, and Excel Automation.**
