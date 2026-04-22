#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math

import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.duration import Duration

from tf2_ros import Buffer, TransformListener


def euler_from_quaternion(quaternion):
    """
    四元数转欧拉角（roll, pitch, yaw）
    quaternion: [x, y, z, w]
    """
    x, y, z, w = quaternion

    # Roll (x-axis rotation)
    t0 = 2.0 * (w * x + y * z)
    t1 = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(t0, t1)

    # Pitch (y-axis rotation)
    t2 = 2.0 * (w * y - z * x)
    t2 = max(min(t2, 1.0), -1.0)
    pitch = math.asin(t2)

    # Yaw (z-axis rotation)
    t3 = 2.0 * (w * z + x * y)
    t4 = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(t3, t4)

    return roll, pitch, yaw


class TFBroadcaster(Node):
    def __init__(self):
        super().__init__('TFBroadcaster')

        # 创建 TF Buffer 和 Listener
        self.buffer_ = Buffer()
        self.listener_ = TransformListener(self.buffer_, self)

        # 定时查询坐标变换
        self.timer_ = self.create_timer(1.0, self.get_transform)

    def get_transform(self):
        """
        实时查询坐标关系
        """
        try:
            # 查询 map -> bottle_link 的变换
            result = self.buffer_.lookup_transform(
                'map',
                'base_footprint',
                Time(),
                Duration(seconds=1.0)
            )

            transform = result.transform

            self.get_logger().info(
                f'平移: x={transform.translation.x:.3f}, '
                f'y={transform.translation.y:.3f}, '
                f'z={transform.translation.z:.3f}'
            )

            self.get_logger().info(
                f'旋转四元数: x={transform.rotation.x:.3f}, '
                f'y={transform.rotation.y:.3f}, '
                f'z={transform.rotation.z:.3f}, '
                f'w={transform.rotation.w:.3f}'
            )

            rotation_euler = euler_from_quaternion([
                transform.rotation.x,
                transform.rotation.y,
                transform.rotation.z,
                transform.rotation.w
            ])

            self.get_logger().info(
                f'旋转RPY: roll={rotation_euler[0]:.3f}, '
                f'pitch={rotation_euler[1]:.3f}, '
                f'yaw={rotation_euler[2]:.3f}'
            )

        except Exception as e:
            self.get_logger().warn(f'获取坐标变换失败: 原因 {str(e)}')


def main(args=None):
    rclpy.init(args=args)

    node = TFBroadcaster()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()

