#!/usr/bin/env python3
"""Adaptation Xbox /joy -> Twist, commune aux deux simulations."""
import argparse
import math
from pathlib import Path
import time
import yaml
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist


class PilotageManette(Node):
    def __init__(self, config, topic):
        super().__init__('sealug_pilotage_manette')
        self.c=yaml.safe_load(Path(config).read_text())
        for key in ('axis_forward','axis_turn','enable_button','stop_button','device_id'):
            if type(self.c[key]) is not int or self.c[key]<0:raise ValueError(f'Indice invalide : {key}')
        for key in ('max_linear_m_s','max_angular_rad_s','input_timeout_s','publish_rate_hz'):
            if not math.isfinite(self.c[key]) or self.c[key]<=0:raise ValueError(f'Valeur invalide : {key}')
        if not 0<=self.c['deadzone']<1:raise ValueError('Zone morte hors de [0,1[')
        for key in ('sign_forward','sign_turn'):
            if self.c[key] not in (-1,1):raise ValueError(f'{key} doit valoir -1 ou 1')
        self.output=self.create_publisher(Twist,topic,10)
        self.subscription=self.create_subscription(Joy,'/sealug/joy',self.receive,10)
        self.last_received=-math.inf;self.armed=False;self.target=Twist()
        self.timer=self.create_timer(1/self.c['publish_rate_hz'],self.tick)
        self.get_logger().info('Xbox : relâcher LB puis le maintenir ; stick gauche = mouvement ; A = arrêt. Aucun matériel réel commandé.')

    def axis(self,value):
        value=max(-1.,min(1.,value));dz=self.c['deadzone']
        return 0. if abs(value)<=dz else math.copysign((abs(value)-dz)/(1-dz),value)

    def receive(self,msg):
        now=time.monotonic();c=self.c
        if now-self.last_received>c['input_timeout_s']:self.armed=False
        if len(msg.axes)<=max(c['axis_forward'],c['axis_turn']) or len(msg.buttons)<=max(c['enable_button'],c['stop_button']):
            self.armed=False;self.target=Twist();return
        a,b=msg.axes[c['axis_forward']],msg.axes[c['axis_turn']]
        if not math.isfinite(a) or not math.isfinite(b):
            self.armed=False;self.target=Twist();return
        self.last_received=now
        enable=msg.buttons[c['enable_button']]==1
        if msg.buttons[c['stop_button']]:
            self.armed=False;self.target=Twist();return
        if not enable:
            self.armed=True;self.target=Twist();return
        if not self.armed:self.target=Twist();return
        self.target=Twist()
        # Le stick arrière coupe l'avance ; aucune consigne de recul.
        self.target.linear.x=max(0.0,self.axis(a)*c['sign_forward'])*c['max_linear_m_s']
        self.target.angular.z=self.axis(b)*c['sign_turn']*c['max_angular_rad_s']

    def tick(self):
        if time.monotonic()-self.last_received>self.c['input_timeout_s']:
            self.target=Twist();self.armed=False
        self.output.publish(self.target)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--config',required=True);parser.add_argument('--topic',required=True);args=parser.parse_args()
    rclpy.init(args=[]);node=PilotageManette(args.config,args.topic)
    try:rclpy.spin(node)
    except KeyboardInterrupt:pass
    finally:
        if rclpy.ok():node.output.publish(Twist())
        node.destroy_node()
        if rclpy.ok():rclpy.shutdown()

if __name__=='__main__':main()
