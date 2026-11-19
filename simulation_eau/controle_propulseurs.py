#!/usr/bin/env python3
"""Commande de vitesse ROS2 -> poussées en newtons. Aucun pilotage de matériel réel."""
import math
from pathlib import Path
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Float64
from generer_monde import load_config


class Propulsion(Node):
    def __init__(self, config):
        super().__init__('sealug_eau_propulsion')
        self.c=load_config(config);self.target=(0.0,0.0);self.velocity=(0.0,0.0)
        self.command_time=-math.inf;self.feedback_time=-math.inf
        self.last=time.monotonic();self.forces=[0.0,0.0]
        self.outputs=[self.create_publisher(Float64,f'/sealug_eau/{side}_thrust',10) for side in ('left','right')]
        self.create_subscription(Twist,'/sealug_eau/cmd_vel',self.command,10)
        self.create_subscription(Odometry,'/sealug_eau/odom',self.feedback,10)
        self.create_timer(0.02,self.tick)
        self.get_logger().info('Propulsion aquatique prête : /sealug_eau/cmd_vel -> poussées gauche/droite (N)')

    def command(self,msg):
        values=(msg.linear.x,msg.angular.z)
        if not all(math.isfinite(v) for v in values):
            self.target=(0.0,0.0);self.command_time=-math.inf;return
        c=self.c['control']
        self.target=(max(-c['max_speed_m_s'],min(c['max_speed_m_s'],values[0])),max(-c['max_yaw_rad_s'],min(c['max_yaw_rad_s'],values[1])))
        self.command_time=time.monotonic()

    def feedback(self,msg):
        # OdometryPublisher fournit la vitesse dans le repère du véhicule.
        self.velocity=(msg.twist.twist.linear.x,msg.twist.twist.angular.z)
        if all(math.isfinite(v) for v in self.velocity):self.feedback_time=time.monotonic()
        else:self.feedback_time=-math.inf

    def tick(self):
        now=time.monotonic();dt=min(.1,max(0,now-self.last));self.last=now
        c=self.c['control'];t=self.c['thrusters'];v,w=self.target
        stale=now-self.command_time>c['command_timeout_s'] or now-self.feedback_time>c['feedback_timeout_s']
        # Zéro = moteurs coupés : l'eau ralentit le bateau, sans freinage actif.
        if stale or (v==0 and w==0):
            self.forces=[0.0,0.0]
        else:
            drag=self.c['drag'];u,r=self.velocity
            force=drag['linear'][0]*v+drag['quadratic'][0]*abs(v)*v+c['linear_gain_n_per_m_s']*(v-u)
            torque=drag['linear'][5]*w+drag['quadratic'][5]*abs(w)*w+c['yaw_gain_nm_per_rad_s']*(w-r)
            desired=[force/2-torque/t['spacing_m'],force/2+torque/t['spacing_m']]
            # Saturation commune : conserve le rapport des deux poussées.
            ratio=max(1.0,*[abs(f)/(t['max_forward_n'] if f>=0 else t['max_reverse_n']) for f in desired])
            for i,f in enumerate(desired):
                delta=f/ratio-self.forces[i];step=t['slew_n_per_s']*dt
                self.forces[i]+=max(-step,min(step,delta))
        for pub,value in zip(self.outputs,self.forces):pub.publish(Float64(data=value))


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--config',default=str(Path(__file__).with_name('parametres.yaml')));args=p.parse_args()
    rclpy.init();node=Propulsion(args.config)
    try:rclpy.spin(node)
    except KeyboardInterrupt:pass
    finally:
        if rclpy.ok():
            for pub in node.outputs:pub.publish(Float64(data=0.0))
        node.destroy_node()
        if rclpy.ok():rclpy.shutdown()

if __name__=='__main__':main()
