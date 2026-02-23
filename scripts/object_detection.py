import time
import cv2
from cv_bridge import CvBridge, CvBridgeError
from PyQt5 import QtCore, QtGui
from PyQt5.QtCore import Qt
import traceback
import os
import numpy as np
from sensor_msgs.msg import Image
import rospy

DEFAULT_IMAGE_FOLDER_NAME = "images"


def process_and_display_image(self: 'Ui_MainWindow'):
    if self.latest_image_msg is None:
        return

    msg = self.latest_image_msg
    self.latest_image_msg = None
    self.last_camera_time = time.time()
    current_time = time.time()

    try:
        bridge = CvBridge()
        cv_image_bgr = bridge.imgmsg_to_cv2(msg, "bgr8")
        cv_image_rgb = cv2.cvtColor(cv_image_bgr, cv2.COLOR_BGR2RGB)

        processed_image_rgb = cv_image_rgb.copy()

        if hasattr(self, 'object_model') and self.object_model:
            results = self.object_model(processed_image_rgb, verbose=False)
            detections = results[0]

            report_dir_ok = hasattr(self, 'report_output_dir') and self.report_output_dir is not None
            if report_dir_ok:
                 image_folder_name = getattr(self, 'object_images_folder_name', DEFAULT_IMAGE_FOLDER_NAME)
                 image_full_dir = os.path.join(self.report_output_dir, image_folder_name)


            for box in detections.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = self.class_names.get(cls_id, "Inconnu")
                capitalized_cls_name = cls_name.capitalize()

                if conf >= 0.55:
                    if hasattr(self, 'displayed_object_names') and hasattr(self, 'object_labels') and hasattr(self, 'object_emojis') and hasattr(self, 'icon_labels'):
                        if capitalized_cls_name not in self.displayed_object_names and len(self.displayed_object_names) < len(self.object_labels):
                            index = len(self.displayed_object_names)
                            self.object_labels[index].setText(capitalized_cls_name)
                            self.displayed_object_names.add(capitalized_cls_name)

                            emoji_char = self.object_emojis.get(cls_name, "")
                            self.icon_labels[index].setText(emoji_char)

                    if hasattr(self, 'is_reporting_active') and self.is_reporting_active and report_dir_ok and hasattr(self, 'unique_detections'):
                         if cls_name not in self.unique_detections or conf > self.unique_detections[cls_name]['confidence']:

                            image_base_filename = f"{cls_name.replace(' ', '_')}.png"
                            full_image_path = os.path.join(image_full_dir, image_base_filename)
                            relative_image_path_for_csv = os.path.join(self.object_images_folder_name, image_base_filename)

                            saved_image_path = ""
                            try:
                                if not os.path.exists(image_full_dir):
                                    try:
                                        os.makedirs(image_full_dir, exist_ok=True) 
                                    except OSError as e:
                                        rospy.logerr(f"Error creating image directory {image_full_dir} during detection: {e}")
                                        saved_image_path = "" 


                                object_img_bgr = cv_image_bgr[y1:y2, x1:x2]

                                if object_img_bgr.shape[0] > 0 and object_img_bgr.shape[1] > 0:
                                     cv2.imwrite(full_image_path, object_img_bgr)
                                     saved_image_path = relative_image_path_for_csv
                                else:
                                     rospy.logwarn_throttle(5, f"Échec de la sauvegarde pour '{cls_name}': dimensions de l'image découpée invalides ({object_img_bgr.shape[0]}x{object_img_bgr.shape[1]})")
                                     saved_image_path = ""

                            except Exception as save_e:
                                rospy.logerr(f"Error saving image for '{cls_name}': {save_e}")
                                traceback.print_exc()
                                saved_image_path = ""

                            self.unique_detections[cls_name] = {
                                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(current_time)),
                                'confidence': conf,
                                'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                                'image_path': saved_image_path
                            }


                    color = (0, 255, 0)
                    cv2.rectangle(processed_image_rgb, (x1, y1), (x2, y2), color, 2)

                    label = f"{cls_name}: {conf:.2f}"

                    (label_width, label_height), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

                    color_bgr = (0, 100, 0)
                    cv2.rectangle(processed_image_rgb, (x1, y1 - label_height - baseline), (x1 + label_width, y1), color_bgr, cv2.FILLED)

                    cv2.putText(processed_image_rgb, label, (x1, y1 - baseline), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)


        self.new_frame_time = time.time()
        dt = self.new_frame_time - self.prev_frame_time
        self.prev_frame_time = self.new_frame_time
        if dt > 0:
            self.fps = 1.0 / dt
        else:
            self.fps = 0
        fps_text = f"FPS: {self.fps:.0f}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        position = (5, 15)
        font_scale = 0.5
        font_color = (0, 255, 255)
        thickness = 1
        line_type = cv2.LINE_AA

        (fps_label_width, fps_label_height), fps_baseline = cv2.getTextSize(fps_text, font, font_scale, thickness)
        color_bgr_black = (0, 0, 0)
        cv2.rectangle(processed_image_rgb, (position[0], position[1] - fps_label_height - fps_baseline), (position[0] + fps_label_width, position[1]), color_bgr_black, cv2.FILLED)
        cv2.putText(processed_image_rgb, fps_text, position, font, font_scale, font_color, thickness, line_type)

        if hasattr(self, 'video_label'):
            height, width, channel = processed_image_rgb.shape
            bytesPerLine = 3 * width
            if not processed_image_rgb.flags['C_CONTIGUOUS']:
                 processed_image_rgb = np.ascontiguousarray(processed_image_rgb)
            qImg = QtGui.QImage(processed_image_rgb.data, width, height, bytesPerLine, QtGui.QImage.Format_RGB888)
            pixmap = QtGui.QPixmap.fromImage(qImg)
            label_width = self.video_label.width()
            label_height = self.video_label.height()
            scaled_pixmap = pixmap.scaled(label_width, label_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.video_label.setPixmap(scaled_pixmap)
            self.video_label.setAlignment(QtCore.Qt.AlignCenter)
        else:
            rospy.logwarn_throttle(5, "self.video_label not available for displaying image.")

    except CvBridgeError as e:
        rospy.logerr(f"CvBridge Error in process_and_display_image: {e}")
        pass

    except Exception as e:
        rospy.logerr(f"Unexpected Error in process_and_display_image: {e}")
        traceback.print_exc()


def image_callback(self: 'Ui_MainWindow', msg: Image):
    self.latest_image_msg = msg

    if hasattr(self, 'display_timer') and hasattr(self, 'process_and_display_image'):
        if not self.display_timer.isActive():
            QtCore.QMetaObject.invokeMethod(self.display_timer, "start", QtCore.Qt.ConnectionType.QueuedConnection)