#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import numpy as np

class DoorDetector:
    def __init__(self):
        rospy.init_node('door_detector', anonymous=True)
        self.bridge = CvBridge()
        self.image_sub = rospy.Subscriber("/video_feed", Image, self.callback)
        self.min_line_length = 50
        self.max_line_gap = 20
        self.max_angle_deviation = 10
        self.min_door_width = 50
        self.max_door_width = 200
        self.iou_threshold = 0.75
        self.min_door_height = 80
        self.center_proximity_threshold = 50
        self.door_detected = False

    def calculate_iou(self, boxA, boxB):
        x_overlap = max(0, min(boxA[1][0], boxB[1][0]) - max(boxA[0][0], boxB[0][0]))
        y_overlap = max(0, min(boxA[1][1], boxB[1][1]) - max(boxA[0][1], boxB[0][1]))
        intersection_area = x_overlap * y_overlap
        areaA = (boxA[1][0] - boxA[0][0]) * (boxA[1][1] - boxA[0][1])
        areaB = (boxB[1][0] - boxB[0][0]) * (boxB[1][1] - boxB[0][1])
        union_area = areaA + areaB - intersection_area
        iou = intersection_area / float(union_area)
        return iou

    def get_center(self, box):
        return ((box[0][0] + box[1][0]) // 2, (box[0][1] + box[1][1]) // 2)

    def callback(self, data):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        except CvBridgeError as e:
            print(e)
            return

        self.detect_doors(cv_image)

        if self.door_detected:
            self.door_detected = False  

        cv2.waitKey(1)

    def detect_doors(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)

        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 30, minLineLength=self.min_line_length, maxLineGap=self.max_line_gap)
        vertical_lines = []

        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle_rad = np.arctan2(abs(y2 - y1), abs(x2 - x1))
                angle_deg = np.degrees(angle_rad)
                if abs(angle_deg - 90) < self.max_angle_deviation:
                    vertical_lines.append(line[0])

        potential_doors_raw = []
        if vertical_lines:
            for i in range(len(vertical_lines)):
                for j in range(i + 1, len(vertical_lines)):
                    x1_i, y1_i, x2_i, y2_i = vertical_lines[i]
                    x1_j, y1_j, x2_j, y2_j = vertical_lines[j]
                    dist = abs(((x1_i + x2_i) / 2) - ((x1_j + x2_j) / 2))
                    if self.min_door_width < dist < self.max_door_width:
                        min_y = min(y1_i, y2_i, y1_j, y2_j)
                        max_y = max(y1_i, y2_i, y1_j, y2_j)
                        bbox = ((int(min(x1_i, x2_i, x1_j, x2_j)), min_y), (int(max(x1_i, x2_i, x1_j, x2_j)), max_y))
                        potential_doors_raw.append(bbox)

        final_doors = []
        merged = [False] * len(potential_doors_raw)
        found_door_in_frame = False

        for i in range(len(potential_doors_raw)):
            if not merged[i]:
                current_group = [potential_doors_raw[i]]
                merged[i] = True
                center_i = self.get_center(potential_doors_raw[i])
                for j in range(i + 1, len(potential_doors_raw)):
                    if not merged[j]:
                        iou = self.calculate_iou(potential_doors_raw[i], potential_doors_raw[j])
                        center_j = self.get_center(potential_doors_raw[j])
                        distance = np.sqrt((center_i[0] - center_j[0])**2 + (center_i[1] - center_j[1])**2)

                        if iou > self.iou_threshold or distance < self.center_proximity_threshold:
                            current_group.append(potential_doors_raw[j])
                            merged[j] = True

                if current_group:
                    min_x = min(box[0][0] for box in current_group)
                    min_y = min(box[0][1] for box in current_group)
                    max_x = max(box[1][0] for box in current_group)
                    max_y = max(box[1][1] for box in current_group)
                    final_bbox = ((min_x, min_y), (max_x, max_y))
                    height = final_bbox[1][1] - final_bbox[0][1]
                    if height > self.min_door_height:
                        final_doors.append(final_bbox)
                        found_door_in_frame = True
                        
        if found_door_in_frame:
            self.door_detected = True


if __name__ == '__main__':
    detector = DoorDetector()
    try:
        rospy.spin()
    except KeyboardInterrupt:
        pass
    cv2.destroyAllWindows()