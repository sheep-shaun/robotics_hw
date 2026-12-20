# Wild Thumper с Puma 560

За основу взят [basic_robot](https://github.com/asmaslov/ros2_ws/tree/1272d3ba9aa9325b5fa7db937400a5adbce5dc6e/src/basic_robot). Модель Wild Thumper подготовил Rhys Mainwaring. Puma уменьшена до 30%, массы пересчитаны по объему. Рука закреплена через `fixed` на пластине 140 x 140 x 4 мм. Для ровного пола крепления моторов жесткие.

## Сборка

Ubuntu 22.04, ROS 2 Humble Desktop, [Gazebo Harmonic](https://gazebosim.org/docs/harmonic/install_ubuntu/) и colcon. Команды из корня репозитория.

```bash
git clone https://github.com/ArduPilot/ardupilot.git 3rdparty/ardupilot
git -C 3rdparty/ardupilot checkout 1ebd4d996e8b6bbeb1462a9655c00aa861d5beef
git -C 3rdparty/ardupilot submodule update --init --recursive
git clone https://github.com/ArduPilot/ardupilot_gazebo.git 3rdparty/ardupilot_gazebo
git -C 3rdparty/ardupilot_gazebo checkout f116b03552d05c8d0b0bed5ed67033a1183121d1
sudo apt install ros-humble-xacro ros-humble-ros-gzharmonic-bridge ros-humble-ros-gzharmonic-sim \
  libgz-sim8-dev rapidjson-dev libopencv-dev libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev
3rdparty/ardupilot/Tools/environment_install/install-prereqs-ubuntu.sh -y
```

Пакеты `ros-gzharmonic` для amd64 берутся из репозитория Gazebo. На ARM64 нужен [ros_gz](https://github.com/gazebosim/ros_gz/tree/humble) из исходников с `GZ_VERSION=harmonic`. Для сборки откройте новый терминал с окружением ROS 2 и MAVProxy.

```bash
export GZ_VERSION=harmonic
cmake -S 3rdparty/ardupilot_gazebo -B 3rdparty/ardupilot_gazebo/build
cmake --build 3rdparty/ardupilot_gazebo/build --target ArduPilotPlugin -j2
colcon build
```

## Демонстрация

[Видеозапись](WildThumper_Puma560.mp4)

Открыть три терминала с окружением ROS 2 в корне репозитория.

1. В первом запустить `./gazebo-mobile-robot-start.sh`. Дождаться появления робота в Gazebo и RViz2.
2. Во втором запустить `./sitl-start.sh`. При первом запуске соберется ArduRover. Дождаться `AHRS: EKF3 active`, затем в MAVProxy выполнить по очереди и дождаться `ARMED`.

```text
mode MANUAL
rc 3 1500
arm throttle
```

3. В третьем терминале поднять плечо. Топики `/arm/j1` ... `/arm/j6` принимают угол в радианах. Ключ `-1` отправляет одну команду.

```bash
source install/local_setup.bash
ros2 topic pub -1 /arm/j2 std_msgs/msg/Float64 '{data: 0.6}'
```

4. В MAVProxy подать газ командой `rc 3 1600`. Пока робот едет, в третьем терминале выполнить по очереди.

```bash
ros2 topic pub -1 /arm/j3 std_msgs/msg/Float64 '{data: 0.9}'
ros2 topic pub -1 /arm/j1 std_msgs/msg/Float64 '{data: 1.0}'
```

5. Для поворота в MAVProxy ввести `rc 1 1650`, через секунду вернуть `rc 1 1500`. В третьем терминале повернуть запястье и вернуть первый сустав в ноль.

```bash
ros2 topic pub -1 /arm/j4 std_msgs/msg/Float64 '{data: 0.5}'
ros2 topic pub -1 /arm/j5 std_msgs/msg/Float64 '{data: 0.7}'
ros2 topic pub -1 /arm/j6 std_msgs/msg/Float64 '{data: 0.8}'
ros2 topic pub -1 /arm/j1 std_msgs/msg/Float64 '{data: 0.0}'
```

6. В MAVProxy остановить платформу командой `rc 3 1500`, затем ввести `disarm`.

В RViz2 видны движение базы и положение звеньев. В третьем терминале можно проверить углы суставов (последние шесть значений в `position`) и положение последнего звена.

```bash
ros2 topic echo --once /joint_states --field position
ros2 run tf2_ros tf2_echo odom link7
```

Если `echo` сообщает о пропуске сообщений, добавить к команде `ros2 topic echo` параметр `--qos-depth 1000`.
