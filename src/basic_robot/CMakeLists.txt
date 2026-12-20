cmake_minimum_required(VERSION 3.10)
project(basic_robot)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch meshes models rviz worlds
  DESTINATION share/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
)

ament_package()
