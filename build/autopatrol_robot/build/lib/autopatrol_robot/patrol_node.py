#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patrol robot node for cycling through Nav2 target poses."""

import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator
from rclpy.time import Time
from rclpy.duration import Duration
from tf2_ros import Buffer, TransformListener


def quaternion_from_euler(roll, pitch, yaw):
    """Convert Euler angles to a quaternion in x, y, z, w order."""
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    cp = math.cos(pitch * 0.5)
    sp = math.sin(pitch * 0.5)
    cr = math.cos(roll * 0.5)
    sr = math.sin(roll * 0.5)

    w = cr * cp * cy + sr * sp * sy
    x = sr * cp * cy - cr * sp * sy
    y = cr * sp * cy + sr * cp * sy
    z = cr * cp * sy - sr * sp * cy

    return [x, y, z, w]


def euler_from_quaternion(quaternion):
    """Convert a quaternion in x, y, z, w order to roll, pitch, yaw."""
    x, y, z, w = quaternion

    t0 = 2.0 * (w * x + y * z)
    t1 = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(t0, t1)

    t2 = 2.0 * (w * y - z * x)
    t2 = max(min(t2, 1.0), -1.0)
    pitch = math.asin(t2)

    t3 = 2.0 * (w * z + x * y)
    t4 = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(t3, t4)

    return roll, pitch, yaw


class PatrolNode(BasicNavigator):
    """Nav2 navigator that repeatedly patrols configured target poses."""

    def __init__(self, node_name='patrol_robot'):
        """Initialize the patrol node parameters and TF listener."""
        super().__init__(node_name)

        # 声明相关参数
        self.declare_parameter('initial_point', [0.0, 0.0, 0.0])
        self.declare_parameter('target_points', [0.0, 0.0, 0.0, 1.0, 1.0, 1.57])

        self.initial_point_ = self.get_parameter('initial_point').value
        self.target_points_ = self.get_parameter('target_points').value

        # TF 监听器
        self.buffer_ = Buffer()
        self.listener_ = TransformListener(self.buffer_, self)

    def get_pose_by_xyyaw(self, x, y, yaw):
        """Return a PoseStamped from x, y, yaw values."""
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()

        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = 0.0

        # 这里顺序是 xyzw
        quat = quaternion_from_euler(0.0, 0.0, yaw)
        pose.pose.orientation.x = quat[0]
        pose.pose.orientation.y = quat[1]
        pose.pose.orientation.z = quat[2]
        pose.pose.orientation.w = quat[3]

        return pose

    def init_robot_pose(self):
        """Initialize the robot pose from the initial_point parameter."""
        self.initial_point_ = self.get_parameter('initial_point').value
        init_pose = self.get_pose_by_xyyaw(
            self.initial_point_[0],
            self.initial_point_[1],
            self.initial_point_[2]
        )

        self.setInitialPose(init_pose)
        self.waitUntilNav2Active()  # 等待导航可用

        self.get_logger().info(
            f'机器人初始位姿已设置为: '
            f'x={self.initial_point_[0]}, y={self.initial_point_[1]}, yaw={self.initial_point_[2]}'
        )

    def get_target_points(self):
        """Return target points from the target_points parameter."""
        points = []
        self.target_points_ = self.get_parameter('target_points').value

        if len(self.target_points_) % 3 != 0:
            self.get_logger().error('target_points 参数长度必须是 3 的倍数')
            return points

        for index in range(int(len(self.target_points_) / 3)):
            x = self.target_points_[index * 3]
            y = self.target_points_[index * 3 + 1]
            yaw = self.target_points_[index * 3 + 2]
            points.append([x, y, yaw])
            self.get_logger().info(f"获取到目标点{index}->{x},{y},{yaw}")

        return points

    def nav_to_pose(self, target_point):
        """Navigate to a target pose and log the result."""
        self.goToPose(target_point)

        while not self.isTaskComplete():
            feedback = self.getFeedback()
            if feedback is not None:
                self.get_logger().info(f'剩余距离:{feedback.distance_remaining}')

        result = self.getResult()
        self.get_logger().info(f'导航结果:{result}')

    def get_current_pose(self):
        """Return the current map to base_footprint transform."""
        while rclpy.ok():
            try:
                result = self.buffer_.lookup_transform(
                    'map',
                    'base_footprint',
                    Time(),
                    Duration(seconds=1.0)
                )

                transform = result.transform

                self.get_logger().info(
                    f'平移: x={transform.translation.x}, '
                    f'y={transform.translation.y}, '
                    f'z={transform.translation.z}'
                )

                self.get_logger().info(
                    f'旋转四元数: x={transform.rotation.x}, '
                    f'y={transform.rotation.y}, '
                    f'z={transform.rotation.z}, '
                    f'w={transform.rotation.w}'
                )

                rotation_euler = euler_from_quaternion([
                    transform.rotation.x,
                    transform.rotation.y,
                    transform.rotation.z,
                    transform.rotation.w
                ])

                self.get_logger().info(f'旋转RPY:{rotation_euler}')

                return transform

            except Exception as e:
                self.get_logger().warn(f'获取坐标变换失败:原因{str(e)}')

    def run(self):
        """Run patrol navigation forever through all target points."""
        points = self.get_target_points()
        if not points:
            self.get_logger().error('没有可用目标点，程序结束')
            return

        while rclpy.ok():
            for point in points:
                x, y, yaw = point[0], point[1], point[2]
                target_pose = self.get_pose_by_xyyaw(x, y, yaw)
                self.nav_to_pose(target_pose)


def main(args=None):
    """Start the patrol node."""
    rclpy.init(args=args)

    patrol = PatrolNode()   # 节点
    patrol.init_robot_pose()
    patrol.run()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
