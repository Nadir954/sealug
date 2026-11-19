from pathlib import Path
import xacro
import yaml
import tempfile
from launch.actions import OpaqueFunction
from launch.event_handlers import OnShutdown
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('sealug'))
    dimensions = yaml.safe_load((share / 'config/dimensions.yaml').read_text())
    if any(not isinstance(v, (int, float)) or v <= 0 for v in dimensions.values()):
        raise ValueError('Les dimensions doivent être des nombres strictement positifs en mètres.')
    config = yaml.safe_load((share / 'config/controllers.yaml').read_text())
    config['propulsion']['ros__parameters']['wheel_separation'] = dimensions['hull_spacing']
    config['propulsion']['ros__parameters']['wheel_radius'] = dimensions['wheel_radius']
    with tempfile.NamedTemporaryFile(mode='w', prefix='sealug-', suffix='.yaml', delete=False) as stream:
        yaml.safe_dump(config, stream)
        controller_file = stream.name
    description = xacro.process_file(str(share / 'urdf/catamaran.urdf.xacro'),
                                     mappings={'controllers': controller_file}).toxml()
    def cleanup(context):
        Path(controller_file).unlink(missing_ok=True)
        return []
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(Path(get_package_share_directory('ros_gz_sim')) / 'launch/gz_sim.launch.py')),
        launch_arguments={'gz_args': ['-r -v 2 ', LaunchConfiguration('world')]}.items())
    state = Node(package='robot_state_publisher', executable='robot_state_publisher',
                 parameters=[{'robot_description': description, 'use_sim_time': True}])
    spawn = Node(package='ros_gz_sim', executable='create',
                 arguments=['-name', 'sealug', '-topic', 'robot_description', '-z', '0.03'], output='screen')
    joints = Node(package='controller_manager', executable='spawner', arguments=['joint_state_broadcaster'], output='screen')
    drive = Node(package='controller_manager', executable='spawner', arguments=['propulsion'], output='screen')
    bridge = Node(package='ros_gz_bridge', executable='parameter_bridge',
                  arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'])
    return LaunchDescription([
        RegisterEventHandler(OnShutdown(on_shutdown=[OpaqueFunction(function=cleanup)])),
        DeclareLaunchArgument('world', default_value='empty.sdf', description='Monde Gazebo ou chemin SDF'),
        RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=[joints])),
        RegisterEventHandler(OnProcessExit(target_action=joints, on_exit=[drive])),
        gazebo, state, bridge, spawn])
