#!/usr/bin/env python3
"""Test d'intégration à exécuter avec la simulation SEALUG ouverte (domaine 42)."""
import math
import time
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


def main():
    rclpy.init()
    node = rclpy.create_node('sealug_verification')
    publisher = node.create_publisher(Twist, '/propulsion/cmd_vel_unstamped', 10)
    readings = []
    subscription = node.create_subscription(Odometry, '/propulsion/odom', readings.append, 10)

    def run(seconds, linear=0.0, angular=0.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            command = Twist()
            command.linear.x, command.angular.z = linear, angular
            publisher.publish(command)
            rclpy.spin_once(node, timeout_sec=0.05)

    def position(message):
        p = message.pose.pose.position
        return p.x, p.y

    def yaw(message):
        q = message.pose.pose.orientation
        return math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))

    try:
        run(2)
        assert readings, 'Aucune odométrie : vérifier le domaine ROS et la simulation.'
        start = position(readings[-1])
        run(3, linear=0.3)
        distance = math.dist(start, position(readings[-1]))
        assert distance > 0.3, f'Déplacement insuffisant : {distance:.3f} m'
        run(1)
        start_yaw = yaw(readings[-1])
        run(3, angular=0.5)
        delta = yaw(readings[-1]) - start_yaw
        angle = math.atan2(math.sin(delta), math.cos(delta))
        assert angle > 0.5, f'Rotation insuffisante ou sens incorrect : {angle:.3f} rad'
        run(1)
        speed = readings[-1].twist.twist
        assert abs(speed.linear.x) < 0.05 and abs(speed.angular.z) < 0.05, 'Arrêt non confirmé'
        print(f'OK : avance {distance:.3f} m, rotation {angle:.3f} rad, arrêt confirmé.')
    finally:
        run(1)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
