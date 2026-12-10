cmake_minimum_required(VERSION 3.8)
project(eurobot_simulation)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch worlds
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS scripts/wait_for_gazebo_service.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package() 