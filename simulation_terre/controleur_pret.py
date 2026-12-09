#!/usr/bin/env python3
"""Vérifie le contrôleur directement, sans dépendre du daemon de la CLI ROS."""
import sys

import rclpy
from controller_manager_msgs.srv import ListControllers


def main():
    rclpy.init()
    node = rclpy.create_node('sealug_attente_controleur')
    try:
        client = node.create_client(ListControllers, '/controller_manager/list_controllers')
        if not client.wait_for_service(timeout_sec=1.0):
            return 1
        future = client.call_async(ListControllers.Request())
        rclpy.spin_until_future_complete(node, future, timeout_sec=2.0)
        if not future.done():
            return 1
        response = future.result()
        return 0 if any(c.name == 'propulsion' and c.state == 'active'
                        for c in response.controller) else 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    sys.exit(main())
