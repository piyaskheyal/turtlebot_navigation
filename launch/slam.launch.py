import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node
import xacro

def generate_launch_description():
    robotXacroName='turtlebot3_waffle'
    namePackage='turtlebot_navigation'
    modelFileRelativePath='models/urdf/turtlebot3_waffle.xacro'
    pathModelFile=os.path.join(get_package_share_directory(namePackage),modelFileRelativePath)
    package_dir = get_package_share_directory(namePackage)
    
    robotDescription=xacro.process_file(pathModelFile).toxml()
    
    gazebo_rosPackageLaunch=PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'))

    gazeboLaunch=IncludeLaunchDescription(gazebo_rosPackageLaunch, launch_arguments={'gz_args': ['-r -v4 src/turtlebot_navigation/worlds/world.sdf'], 'on_exit_shutdown': 'true'}.items())
    
    # Path to the official SLAM Toolbox launch file
    slam_toolbox_dir = get_package_share_directory('slam_toolbox')
    slam_launch_file = os.path.join(slam_toolbox_dir, 'launch', 'online_async_launch.py')

    # Path to your custom params file
    mapper_online_async_params_file = os.path.join(package_dir, 'config', 'mapper_params_online_async.yaml')
    
    spawnModelNodeGazebo=Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', robotXacroName,
            '-topic', 'robot_description',
            '-z', '0.1',
        ],
        output='screen'
    )
    
    nodeRobotStatePublisher=Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[
            {'robot_description': robotDescription, 'use_sim_time': True},
        ],
    )
    
    bridge_params=os.path.join(
        get_package_share_directory(namePackage),
        'parameters',
        'bridge_params.yaml'
    )

    start_gazebo_ros_bridge_cmd=Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '--ros-args',
            '-p',
            f'config_file:={bridge_params}',
        ],
        output='screen'
    )
    
    slam_launch_action = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_launch_file),
        launch_arguments={'params_file': mapper_online_async_params_file}.items()
    )


    launchDescriptionObject=LaunchDescription()
    launchDescriptionObject.add_action(gazeboLaunch)
    launchDescriptionObject.add_action(spawnModelNodeGazebo)
    launchDescriptionObject.add_action(nodeRobotStatePublisher)
    launchDescriptionObject.add_action(start_gazebo_ros_bridge_cmd)
    launchDescriptionObject.add_action(slam_launch_action)
    
    return launchDescriptionObject