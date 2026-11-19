#!/usr/bin/env python3
"""Test physique : flottement, avance, recul, pivot, coupure et dérive amortie."""
import math
import time
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Float64


def main():
    rclpy.init();node=rclpy.create_node('sealug_eau_verification')
    messages=[];forces=[None,None]
    pub=node.create_publisher(Twist,'/sealug_eau/cmd_vel',10)
    def force_callback(i):
        def callback(msg):forces[i]=msg.data
        return callback
    subscriptions=[node.create_subscription(Odometry,'/sealug_eau/odom',messages.append,10)]
    subscriptions += [node.create_subscription(Float64,f'/sealug_eau/{s}_thrust',force_callback(i),10) for i,s in enumerate(('left','right'))]
    def run(seconds,v=0.0,w=0.0,publish=True):
        end=time.monotonic()+seconds;next_pub=0
        while time.monotonic()<end:
            now=time.monotonic()
            if publish and now>=next_pub:
                msg=Twist();msg.linear.x=v;msg.angular.z=w;pub.publish(msg);next_pub=now+.05
            rclpy.spin_once(node,timeout_sec=.01)
    def yaw(msg):
        q=msg.pose.pose.orientation
        return math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    try:
        run(4);assert messages,'Pas de retour odométrique'
        start=messages[-1];z=start.pose.pose.position.z;q=start.pose.pose.orientation
        assert -.05<z<.02, f'Flottement incorrect : z={z}'
        assert abs(q.x)<.1 and abs(q.y)<.1, f'Assiette instable : {q}'
        run(2)
        assert abs(messages[-1].pose.pose.position.z-z)<.005,'Hauteur instable au repos'
        origin=messages[-1].pose.pose.position
        run(4,v=.1)
        final=messages[-1].pose.pose.position
        distance=math.hypot(final.x-origin.x,final.y-origin.y)
        assert distance>.15,f'Avance insuffisante : {distance}'
        assert messages[-1].twist.twist.linear.x>.04,'Avance dans le mauvais sens'
        run(3);run(4,v=-.1)
        assert messages[-1].twist.twist.linear.x<-.04,'Recul incorrect'
        run(3);a=yaw(messages[-1]);run(4,w=.5)
        delta=yaw(messages[-1])-a;angle=math.atan2(math.sin(delta),math.cos(delta))
        assert angle>.5,f'Pivot incorrect : {angle}'
        assert forces[0]<0<forces[1],f'Mixage gauche/droite incorrect : {forces}'
        speed=abs(messages[-1].twist.twist.angular.z)
        run(1,publish=False)
        assert all(f is not None and abs(f)<1e-8 for f in forces),f'Pas de coupure après perte de commandes : {forces}'
        run(3,publish=False)
        assert abs(messages[-1].twist.twist.angular.z)<speed*.4,'Rotation non amortie par l’eau'
        assert -.05<messages[-1].pose.pose.position.z<.02,'Le bateau ne flotte plus'
        print(f'OK : flottement z={z:.4f} m ; avance {distance:.3f} m ; recul ; pivot {angle:.3f} rad ; coupure et amortissement.')
    finally:
        run(.3)
        node.destroy_node();rclpy.shutdown()


if __name__=='__main__':main()
