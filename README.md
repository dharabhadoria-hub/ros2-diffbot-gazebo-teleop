# Differential-Drive Robot — URDF, RViz, Gazebo & Keyboard Teleop (ROS 2 Humble)

Two ament_python packages:

- **`my_robot_description`** — xacro URDF of a two-wheel differential-drive robot with a rear caster
  (0.30 × 0.20 × 0.10 m chassis, 5 cm wheels, 0.24 m track), computed inertias, and the
  `libgazebo_ros_diff_drive` plugin (`/cmd_vel` in, `/odom` + `odom→base_link` TF out).
  Launch files: `display.launch.py` (RViz + joint_state_publisher_gui), `gazebo.launch.py` (Gazebo Classic + spawn).
- **`my_robot_control`** — `keyboard_teleop`: W/A/S/D drive, SPACE stop, Q quit; speeds are ROS parameters
  (`linear_speed` 0.2 m/s, `angular_speed` 1.0 rad/s).

A later version of this robot with SLAM mapping lives in
[ros2-diff-drive-robot](https://github.com/dharabhadoria-hub/ros2-diff-drive-robot).

## Build & run
```bash
cd ~/ros2_ws/src && git clone https://github.com/dharabhadoria-hub/ros2-diffbot-gazebo-teleop.git
cd ~/ros2_ws && colcon build && source install/setup.bash
ros2 launch my_robot_description gazebo.launch.py
ros2 run my_robot_control keyboard_teleop          # in a second terminal
```

## Changes in this cleanup
- **The diff-drive plugin was inside the chassis `<visual>` tag**, so Gazebo never loaded it and the robot could
  not be driven. It is now a top-level `<gazebo>` element.
- **The caster sat 2.5 cm lower than the wheels** (centre at −chassis_height/2), tilting the robot and lifting the
  drive wheels. Its centre is now at `caster_radius − wheel_radius`, so all three contacts touch the ground.
- Caster inertia now uses the solid-sphere formula; placeholder maintainer/description fields filled in.
- Verified: `xacro` expands and the URDF parses (4 links, 3 joints, plugin at robot level).
