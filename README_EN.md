# 🏠 Real-Estate Inspection Robot — ROS Noetic Mobile Robot

![ROS Noetic](https://img.shields.io/badge/ROS-Noetic-blue)
![Python](https://img.shields.io/badge/Python-3.x-yellow)
![PyQt5](https://img.shields.io/badge/UI-PyQt5-green)
![YOLO](https://img.shields.io/badge/Vision-YOLOv8%2FUltralytics-red)
![Status](https://img.shields.io/badge/Project-Final%20Academic%20Project-success)

A **ROS1 Noetic mobile robot control and supervision system** for indoor inspection (real-estate inventory / room inspection use case), featuring manual/automatic control, real-time LiDAR visualization, click-to-navigate local motion (without odometry), YOLO object detection, door detection, and illustrated PDF report generation.

## Project Overview
This is a final academic project focused on an indoor inspection mobile robot. It combines a PyQt5 user interface, ROS Noetic integration, LiDAR visualization, camera-based object detection, local click navigation, and automated reporting.

## Main Features
- Manual / automatic robot control
- ROS-based motor command publishing (`/motor1_speed`, `/motor2_speed`)
- Real-time LiDAR and camera monitoring
- LiDAR-based local obstacle safety
- Click-to-navigate on LiDAR map (time-based motion, no odometry)
- YOLO object detection + unique detections logging
- PDF report generation with captured images
- Door detection (classical CV and YOLO-based versions)

## Installation (summary)
```bash
sudo apt update
sudo apt install -y ros-noetic-rospy ros-noetic-std-msgs ros-noetic-sensor-msgs ros-noetic-geometry-msgs ros-noetic-actionlib ros-noetic-actionlib-msgs ros-noetic-cv-bridge
pip3 install -r requirements.txt
```

## Run (summary)
```bash
roscore
# start lidar / camera / motor nodes
rosrun robot_control main.py
```

## Author
**Koudjo AGBEDANOU**

## License
MIT License (see `LICENSE`)
