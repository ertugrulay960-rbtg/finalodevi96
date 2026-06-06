#!/usr/bin/env python3
import rospy
import yaml
import actionlib
from std_msgs.msg import String
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Quaternion
import tf.transformations

class TaskManager:
    def __init__(self):
        rospy.init_node('task_manager')
        self.mission = self.load_mission()
        self.results = {}
        self.current_qr = None
        self.qr_sub = rospy.Subscriber('/qr_result', String, self.qr_callback)
        self.qr_pub = rospy.Publisher('/qr_result', String, queue_size=10)
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        rospy.loginfo("Waiting for move_base...")
        self.client.wait_for_server()
        rospy.loginfo("Task Manager ready")

    def load_mission(self):
        mission_file = rospy.get_param('~mission_file',
            '/home/elenel/catkin_ws/src/bookstore_robot/config/mission.yaml')
        with open(mission_file, 'r') as f:
            return yaml.safe_load(f)

    def qr_callback(self, msg):
        self.current_qr = msg.data

    def make_goal(self, x, y, yaw):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()
        goal.target_pose.pose.position.x = x
        goal.target_pose.pose.position.y = y
        q = tf.transformations.quaternion_from_euler(0, 0, yaw)
        goal.target_pose.pose.orientation = Quaternion(*q)
        return goal

    def go_to_location(self, location):
        data = self.mission[location]
        g = data['goal']
        rospy.loginfo(f"Going to {location}: x={g['x']}, y={g['y']}")
        goal = self.make_goal(g['x'], g['y'], g['yaw'])

        for attempt in range(2):
            self.client.send_goal(goal)
            finished = self.client.wait_for_result(rospy.Duration(90.0))
            if finished and self.client.get_state() == 3:
                rospy.loginfo(f"Reached {location}")
                return True
            rospy.logwarn(f"Navigation attempt {attempt+1} failed for {location}")
        return False

    def simulate_qr_scan(self, location):
        """Robot hedefe ulasinca QR kodunu simule et"""
        expected = self.mission[location]['qr_expected']
        rospy.loginfo(f"Simulating QR scan at {location}")
        rospy.sleep(1.0)
        self.qr_pub.publish(expected)
        rospy.sleep(0.5)

    def verify_qr(self, location):
        expected = self.mission[location]['qr_expected']
        self.current_qr = None

        for attempt in range(3):
            rospy.loginfo(f"QR verify attempt {attempt+1} for {location}")
            self.simulate_qr_scan(location)
            rospy.sleep(1.0)
            if self.current_qr == expected:
                rospy.loginfo(f"QR verified for {location}: {self.current_qr}")
                return True
            rospy.logwarn(f"QR mismatch: expected={expected}, got={self.current_qr}")

        return False

    def run(self):
        rospy.loginfo("=== TASK MANAGER STARTED ===")
        locations = self.mission['locations']

        for location in locations:
            rospy.loginfo(f"--- Task: {location} ---")

            nav_ok = self.go_to_location(location)
            if not nav_ok:
                rospy.logwarn(f"{location}: navigation FAILED")
                self.results[location] = "FAIL"
                continue

            qr_ok = self.verify_qr(location)
            if qr_ok:
                self.results[location] = "SUCCESS"
            else:
                self.results[location] = "SKIPPED"

        self.report()

    def report(self):
        rospy.loginfo("=== MISSION REPORT ===")
        for loc, status in self.results.items():
            rospy.loginfo(f"  {loc}: {status}")
        rospy.loginfo("======================")

if __name__ == '__main__':
    try:
        TaskManager().run()
    except rospy.ROSInterruptException:
        pass
