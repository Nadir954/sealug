from pathlib import Path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, RegisterEventHandler, EmitEvent
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import yaml


def setup(context):
    root=Path(__file__).resolve().parent.parent
    config=LaunchConfiguration('config').perform(context)
    c=yaml.safe_load(Path(config).read_text())
    driver=Node(package='joy',executable='game_controller_node',parameters=[{
        'device_id':c['device_id'],'deadzone':0.0,'autorepeat_rate':20.0,'sticky_buttons':False}],
        remappings=[('/joy','/sealug/joy')],output='screen')
    adapter=ExecuteProcess(cmd=['python3',str(root/'scripts/pilotage_manette.py'),
        '--config',config,'--topic',LaunchConfiguration('cmd_topic').perform(context)],output='screen')
    return [RegisterEventHandler(OnProcessExit(target_action=driver,on_exit=[EmitEvent(event=Shutdown(reason='Pilote manette arrêté'))])),
        RegisterEventHandler(OnProcessExit(target_action=adapter,on_exit=[EmitEvent(event=Shutdown(reason='Pilotage terminé'))])),driver,adapter]


def generate_launch_description():
    root=Path(__file__).resolve().parent.parent
    return LaunchDescription([DeclareLaunchArgument('cmd_topic'),
        DeclareLaunchArgument('config',default_value=str(root/'config/manette_xbox.yaml')),
        OpaqueFunction(function=setup)])
