from pathlib import Path
import sys
import tempfile
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, RegisterEventHandler
from launch.event_handlers import OnShutdown, OnProcessExit
from launch.actions import EmitEvent
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def setup(context):
    folder=Path(__file__).resolve().parent
    sys.path.insert(0,str(folder))
    from generer_monde import generate
    config=LaunchConfiguration('config').perform(context)
    handle=tempfile.NamedTemporaryFile(prefix='sealug-eau-',suffix='.sdf',delete=False);handle.close()
    generate(config,handle.name)
    headless=LaunchConfiguration('headless').perform(context).lower()=='true'
    gazebo=ExecuteProcess(cmd=['ign','gazebo','-r','-v','2',*(['-s'] if headless else []),handle.name],output='screen')
    bridge=Node(package='ros_gz_bridge',executable='parameter_bridge',arguments=[
        '/model/sealug_eau/joint/left_propeller_joint/cmd_thrust@std_msgs/msg/Float64]ignition.msgs.Double',
        '/model/sealug_eau/joint/right_propeller_joint/cmd_thrust@std_msgs/msg/Float64]ignition.msgs.Double',
        '/sealug_eau/odometry@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
        '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock'],remappings=[
        ('/model/sealug_eau/joint/left_propeller_joint/cmd_thrust','/sealug_eau/left_thrust'),
        ('/model/sealug_eau/joint/right_propeller_joint/cmd_thrust','/sealug_eau/right_thrust'),
        ('/sealug_eau/odometry','/sealug_eau/odom')],output='screen')
    controller=ExecuteProcess(cmd=['python3',str(folder/'controle_propulseurs.py'),'--config',config],output='screen')
    def cleanup(context):Path(handle.name).unlink(missing_ok=True);return []
    return [RegisterEventHandler(OnShutdown(on_shutdown=[OpaqueFunction(function=cleanup)])),
            RegisterEventHandler(OnProcessExit(target_action=gazebo,on_exit=[EmitEvent(event=Shutdown(reason='Gazebo fermé'))])),
            RegisterEventHandler(OnProcessExit(target_action=controller,on_exit=[EmitEvent(event=Shutdown(reason='Contrôleur terminé'))])),gazebo,bridge,controller]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('config',default_value=str(Path(__file__).with_name('parametres.yaml'))),
        DeclareLaunchArgument('headless',default_value='false'),OpaqueFunction(function=setup)])
