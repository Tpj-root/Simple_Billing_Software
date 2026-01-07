cmake_minimum_required(VERSION 3.10)
project(SupermarketBilling VERSION 1.0.0 LANGUAGES CXX)

# C++ Standard
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Compiler Flags
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -O2")

# -------------------------------
#   MariaDB / MySQL Client
# -------------------------------
find_package(PkgConfig REQUIRED)
pkg_check_modules(MARIADB REQUIRED mariadb)

# Find Header
find_path(MARIADB_INCLUDE_DIR
    NAMES mysql.h
    PATHS /usr/include/mariadb
          /usr/include/mysql
          /usr/local/include
)

# Find Library
find_library(MARIADB_LIBRARY
    NAMES mariadb mariadbclient mysqlclient
    PATHS /usr/lib
          /usr/lib/arm-linux-gnueabihf
          /usr/local/lib
)

if(NOT MARIADB_INCLUDE_DIR)
    message(FATAL_ERROR "MariaDB/MySQL include directory not found!")
endif()

if(NOT MARIADB_LIBRARY)
    message(FATAL_ERROR "MariaDB/MySQL client library not found!")
endif()

message(STATUS "MariaDB include dir: ${MARIADB_INCLUDE_DIR}")
message(STATUS "MariaDB library: ${MARIADB_LIBRARY}")

include_directories(
    ${MARIADB_INCLUDE_DIR}
    ${PROJECT_SOURCE_DIR}/src
)

# -------------------------------
#   Build Executable
# -------------------------------
add_executable(billing src/main.cpp)
target_link_libraries(billing ${MARIADB_LIBRARY})

# -------------------------------
#   Install binaries & files
# -------------------------------
install(TARGETS billing
    RUNTIME DESTINATION bin
    PERMISSIONS OWNER_READ OWNER_WRITE OWNER_EXECUTE GROUP_READ GROUP_EXECUTE WORLD_READ WORLD_EXECUTE
)

install(FILES database_setup.sql
    DESTINATION share/supermarket-billing
    PERMISSIONS OWNER_READ OWNER_WRITE GROUP_READ WORLD_READ
)

install(FILES index.php
    DESTINATION share/supermarket-billing/web
    PERMISSIONS OWNER_READ OWNER_WRITE GROUP_READ WORLD_READ
)

install(FILES README.md
    DESTINATION share/supermarket-billing
)

# -------------------------------
#   Init Database
# -------------------------------
add_custom_target(init-database
    COMMAND mariadb -u root -p < ${PROJECT_SOURCE_DIR}/database_setup.sql
    COMMENT "Initializing supermarket database"
    DEPENDS database_setup.sql
)

# -------------------------------
#   Packaging
# -------------------------------
set(CPACK_PACKAGE_NAME "SupermarketBilling")
set(CPACK_PACKAGE_VERSION "1.0.0")
set(CPACK_PACKAGE_DESCRIPTION "Fast supermarket billing system for Raspberry Pi (MariaDB version)")
set(CPACK_PACKAGE_CONTACT "Your Name <your.email@example.com>")

set(CPACK_DEBIAN_PACKAGE_DEPENDS "libmariadb-dev, mariadb-server, apache2, php, php-mysql")

include(CPack)

