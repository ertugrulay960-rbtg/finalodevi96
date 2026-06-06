#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
from pyzbar import pyzbar

class QRReader:
    def __init__(self):
        rospy.init_node('qr_reader')
        self.bridge = CvBridge()
        self.qr_pub = rospy.Publisher('/qr_result', String, queue_size=10)
        self.image_sub = rospy.Subscriber('/camera/rgb/image_raw', Image, self.image_callback)
        self.last_result = None
        rospy.loginfo("QR Reader ready")

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            decoded = pyzbar.decode(cv_image)
            for obj in decoded:
                data = obj.data.decode('utf-8')
                if data != self.last_result:
                    self.last_result = data
                    rospy.loginfo(f"QR detected: {data}")
                    self.qr_pub.publish(data)
        except Exception as e:
            rospy.logerr(f"QR read error: {e}")

    def run(self):
        rospy.spin()

if __name__ == '__main__':
    QRReader().run()
