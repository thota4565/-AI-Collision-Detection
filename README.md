# 🚗 AI-Based Collision Detection System

A real-time collision detection web application built using **YOLOv8**, **OpenCV**, **IoU Tracking**, and **Streamlit**.

This system analyzes dashcam videos and detects potential collision threats using Time-to-Collision (TTC) estimation and movement analysis.

---

## 🚀 Features

- Upload dashcam video (MP4, AVI, MOV, MKV)
- Real-time vehicle detection using YOLOv8
- IoU-based multi-object tracking
- Time-to-Collision (TTC) calculation
- Threat classification:
  - 🟢 SAFE
  - 🟡 WARNING
  - 🟠 DANGER
  - 🔴 EMERGENCY
  - 🛑 EMERGENCY BRAKE
  - 🔵 BACKWARD RISK
- Movement direction arrows
- Prediction path visualization
- Slow-motion output video
- Download processed video

---

## 🛠 Tech Stack

- Python
- Streamlit
- OpenCV
- NumPy
- Ultralytics YOLOv8
- ImageIO (FFmpeg)

---

## 📂 Project Structure

```
AI-Collision-Detection/
│
├── app.py
├── README.md
├── requirements.txt
└── .gitignore
```

---

## ⚙️ Installation

### 1️⃣ Clone the repository

```
git clone https://github.com/your-username/AI-Collision-Detection.git
cd AI-Collision-Detection
```

### 2️⃣ Create virtual environment

```
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install dependencies

```
pip install -r requirements.txt
```

### 4️⃣ Run the app

```
streamlit run app.py
```

---

## ⚠️ Disclaimer

This project is a proof-of-concept built for demonstration purposes.  
TTC values are estimated using pixel-space calculations and are not suitable for real-world safety-critical applications.

---

## 👨‍💻 Author

AI & Computer Vision Project



### Dataset :
https://www.kaggle.com/datasets/ahmedmohamedd12/dad-dataset
