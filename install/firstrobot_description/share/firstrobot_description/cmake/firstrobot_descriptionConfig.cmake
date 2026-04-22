# generated from ament/cmake/core/templates/nameConfig.cmake.in

# prevent multiple inclusion
if(_firstrobot_description_CONFIG_INCLUDED)
  # ensure to keep the found flag the same
  if(NOT DEFINED firstrobot_description_FOUND)
    # explicitly set it to FALSE, otherwise CMake will set it to TRUE
    set(firstrobot_description_FOUND FALSE)
  elseif(NOT firstrobot_description_FOUND)
    # use separate condition to avoid uninitialized variable warning
    set(firstrobot_description_FOUND FALSE)
  endif()
  return()
endif()
set(_firstrobot_description_CONFIG_INCLUDED TRUE)

# output package information
if(NOT firstrobot_description_FIND_QUIETLY)
  message(STATUS "Found firstrobot_description: 0.0.0 (${firstrobot_description_DIR})")
endif()

# warn when using a deprecated package
if(NOT "" STREQUAL "")
  set(_msg "Package 'firstrobot_description' is deprecated")
  # append custom deprecation text if available
  if(NOT "" STREQUAL "TRUE")
    set(_msg "${_msg} ()")
  endif()
  # optionally quiet the deprecation message
  if(NOT ${firstrobot_description_DEPRECATED_QUIET})
    message(DEPRECATION "${_msg}")
  endif()
endif()

# flag package as ament-based to distinguish it after being find_package()-ed
set(firstrobot_description_FOUND_AMENT_PACKAGE TRUE)

# include all config extra files
set(_extras "")
foreach(_extra ${_extras})
  include("${firstrobot_description_DIR}/${_extra}")
endforeach()
