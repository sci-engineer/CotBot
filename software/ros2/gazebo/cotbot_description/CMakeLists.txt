cmake_minimum_required(VERSION 3.16)
project(cotbot_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY urdf config launch scripts
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
