# Eurobot Simulation

Gazebo Fortress world of the Eurobot 2027 table with its 30 stones.

## Run

From the workspace root (the folder that contains `src/`):

    source /opt/ros/humble/setup.bash
    colcon build --packages-select eurobot_arena eurobot_simulation
    source install/setup.bash
    ros2 launch eurobot_simulation table.launch.py headless:=false

`headless:=false` opens the Gazebo window. Leave it out to run without a GUI.
