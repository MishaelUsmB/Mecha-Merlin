"""Start the Eurobot 2027 table in Gazebo and spawn the Mecha Merlin robot on it.

  ros2 launch eurobot_simulation robot.launch.py
  ros2 launch eurobot_simulation robot.launch.py x:=-1.2 y:=0.0 yaw:=0.0 sensors:=true

Drive it from a second terminal by publishing to /cmd_vel, for example with
  ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""
import os
import sys
import tempfile
from xml.etree import ElementTree

from ament_index_python.packages import get_package_prefix, get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    OpaqueFunction,
    RegisterEventHandler,
)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

WORLD_NAME = "eurobot_table"
ROBOT_NAME = "simple_robot"


def prepare_robot_sdf(source, destination, keep_sensors):
    """Copy the robot model, leaving out the parts the table world cannot use.

    - ros2_control and its Gazebo plugin: they only drive the gripper and need a
      config path that only exists inside the dev container.
    - The model's own Sensors system: the table world already loads one.
    - Camera and lidar, unless keep_sensors is true: they need GPU rendering,
      which is slow or crashes under WSL software rendering.
    """
    tree = ElementTree.parse(source)
    model = tree.getroot().find("model")

    for element in list(model):
        if element.tag == "ros2_control":
            model.remove(element)
        elif element.tag == "plugin" and (
            "ros2_control" in element.get("filename", "")
            or "sensors-system" in element.get("filename", "")
        ):
            model.remove(element)

    if not keep_sensors:
        for link in model.findall("link"):
            for sensor in list(link.findall("sensor")):
                if sensor.get("type") in ("camera", "gpu_lidar", "depth_camera"):
                    link.remove(sensor)

    tree.write(destination, encoding="unicode")


def spawn_robot(context):
    keep_sensors = LaunchConfiguration("sensors").perform(context) == "true"
    model_source = os.path.join(
        get_package_share_directory("mam_eurobot_2027"),
        "models", ROBOT_NAME, "model.sdf",
    )
    model_copy = os.path.join(tempfile.mkdtemp(prefix="mecha_merlin_robot_"), "model.sdf")
    prepare_robot_sdf(model_source, model_copy, keep_sensors)

    wait_for_gazebo = ExecuteProcess(
        cmd=[
            sys.executable,
            os.path.join(
                get_package_prefix("eurobot_simulation"),
                "lib", "eurobot_simulation", "wait_for_gazebo_service.py",
            ),
            WORLD_NAME,
        ],
        output="screen",
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-world", WORLD_NAME,
            "-file", model_copy,
            "-name", ROBOT_NAME,
            "-x", LaunchConfiguration("x"),
            "-y", LaunchConfiguration("y"),
            "-z", "0.01",
            "-Y", LaunchConfiguration("yaw"),
        ],
    )

    bridge_topics = [
        "/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist",
        "/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry",
        "/tf@tf2_msgs/msg/TFMessage[ignition.msgs.Pose_V",
        "/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock",
        "/joint_states@sensor_msgs/msg/JointState[ignition.msgs.Model",
    ]
    if keep_sensors:
        bridge_topics += [
            "/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan",
            "/camera@sensor_msgs/msg/Image[ignition.msgs.Image",
            "/camera_info@sensor_msgs/msg/CameraInfo[ignition.msgs.CameraInfo",
        ]

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        output="screen",
        arguments=bridge_topics,
        parameters=[{"use_sim_time": True}],
    )

    return [
        wait_for_gazebo,
        RegisterEventHandler(
            OnProcessExit(
                target_action=wait_for_gazebo,
                on_exit=lambda event, _context: [spawn] if event.returncode == 0 else [],
            )
        ),
        bridge,
    ]


def generate_launch_description():
    table_launch = os.path.join(
        get_package_share_directory("eurobot_simulation"), "launch", "table.launch.py"
    )

    return LaunchDescription([
        DeclareLaunchArgument("headless", default_value="false",
                              description="true runs Gazebo without its window."),
        DeclareLaunchArgument("x", default_value="-1.2",
                              description="Start position along the table length, in metres."),
        DeclareLaunchArgument("y", default_value="0.0",
                              description="Start position across the table, in metres."),
        DeclareLaunchArgument("yaw", default_value="0.0",
                              description="Start heading in radians; 0 faces the table centre."),
        DeclareLaunchArgument("sensors", default_value="false", choices=["true", "false"],
                              description="true also simulates the camera and lidar."),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(table_launch),
            launch_arguments={"headless": LaunchConfiguration("headless")}.items(),
        ),
        OpaqueFunction(function=spawn_robot),
    ])
