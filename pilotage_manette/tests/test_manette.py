#!/usr/bin/env python3
"""Test ROS2 de l'adaptateur Xbox avec messages Joy synthétiques, sans manette."""
import os
os.environ.setdefault('ROS_DOMAIN_ID', '47')
os.environ['ROS_LOCALHOST_ONLY']='1'
from pathlib import Path
import signal
import subprocess
import sys
import time
import rclpy
import yaml
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist


def main():
    root=Path(__file__).resolve().parents[1]
    config=yaml.safe_load((root/'config/manette_xbox.yaml').read_text())
    speed=config['max_linear_m_s'];turn=config['max_angular_rad_s']
    process=subprocess.Popen([sys.executable,str(root/'scripts/pilotage_manette.py'),
        '--config',str(root/'config/manette_xbox.yaml'),'--topic','/sealug/test_manette_cmd'])
    rclpy.init();node=rclpy.create_node('test_manette_synthetique');samples=[]
    subscription=node.create_subscription(Twist,'/sealug/test_manette_cmd',samples.append,10)
    publisher=node.create_publisher(Joy,'/sealug/joy',10)
    def run(seconds,axes=None,enable=False,stop=False,malformed=False):
        end=time.monotonic()+seconds;next_publish=0
        while time.monotonic()<end:
            if axes is not None and time.monotonic()>=next_publish:
                m=Joy();m.axes=list(axes);m.buttons=[0]*11 if not malformed else []
                if not malformed:m.buttons[9]=int(enable);m.buttons[0]=int(stop)
                publisher.publish(m);next_publish=time.monotonic()+.04
            rclpy.spin_once(node,timeout_sec=.01)
        assert process.poll() is None,'Adaptateur arrêté inopinément'
    def check(v,w,name):
        assert samples,'Aucune commande reçue'
        actual=samples[-1]
        assert abs(actual.linear.x-v)<1e-5 and abs(actual.angular.z-w)<1e-5, (name,actual)
        print('OK : '+name)
    try:
        run(2);check(0,0,'aucun mouvement au démarrage')
        run(.25,[0.,1.],True);check(0,0,'LB déjà enfoncé au démarrage : désarmé')
        run(.2,[0.,0.]);run(.25,[0.,1.],True);check(speed,0,'avance après relâchement puis maintien de LB')
        run(.25,[0.,-1.],True);check(0,0,'marche arrière bloquée')
        run(.25,[1.,-1.],True);check(0,turn,'marche arrière bloquée et virage conservé')
        run(.25,[.05,.05],True);check(0,0,'zone morte du stick')
        run(.25,[0.,2.],True);check(speed,0,'saturation des axes')
        run(.25,[0.,1.],True,True);check(0,0,'bouton A prioritaire')
        run(.25,[0.,1.],True);check(0,0,'A impose un relâchement de LB')
        run(.2,[0.,0.]);run(.25,[0.,1.],True);check(speed,0,'réautorisation explicite')
        run(.55);check(0,0,'perte de messages : consigne nulle')
        run(.25,[0.,1.],True);check(0,0,'reconnexion avec LB tenu : reste désarmé')
        run(.2,[0.,0.]);run(.25,[0.,1.],True);check(speed,0,'réautorisation après reconnexion')
        run(.25,[0.,float('nan')],True);check(0,0,'valeur non finie rejetée')
        run(.25,[0.,1.],True,malformed=True);check(0,0,'trame incomplète rejetée')
        print('TEST ADAPTATEUR XBOX : SUCCÈS (messages synthétiques, matériel non validé).')
    finally:
        node.destroy_node();rclpy.shutdown()
        process.send_signal(signal.SIGINT)
        try:process.wait(timeout=4)
        except subprocess.TimeoutExpired:process.kill();process.wait()

if __name__=='__main__':main()
