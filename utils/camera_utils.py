"""
摄像头处理模块 - 适配Android摄像头
使用OpenCV和Kivy的Camera组件
"""
import cv2
import numpy as np
from threading import Thread, Lock
import time

try:
    # 在Android上使用plyer获取摄像头
    from plyer import camera
    ANDROID_CAMERA_AVAILABLE = True
except ImportError:
    ANDROID_CAMERA_AVAILABLE = False
    print("⚠️ plyer未安装，将使用OpenCV摄像头（开发模式）")


class CameraHandler:
    """摄像头处理类"""
    
    def __init__(self, camera_index=0):
        """
        初始化摄像头
        
        Args:
            camera_index: 摄像头索引（0=后置，1=前置）
        """
        self.camera_index = camera_index
        self.cap = None
        self.frame = None
        self.is_running = False
        self.lock = Lock()
        self.capture_thread = None
        
        # 摄像头参数
        self.width = 640
        self.height = 480
        self.fps = 30
    
    def start(self):
        """启动摄像头"""
        if self.is_running:
            print("[Camera] 摄像头已在运行")
            return True
        
        try:
            # 使用OpenCV打开摄像头
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                print(f"[Camera] ✗ 无法打开摄像头 {self.camera_index}")
                return False
            
            # 设置摄像头参数
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            # 启动捕获线程
            self.is_running = True
            self.capture_thread = Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            
            print(f"[Camera] ✓ 摄像头已启动 ({self.width}x{self.height} @ {self.fps}fps)")
            return True
            
        except Exception as e:
            print(f"[Camera] ✗ 启动失败：{e}")
            return False
    
    def _capture_loop(self):
        """摄像头捕获循环"""
        while self.is_running and self.cap is not None:
            try:
                ret, frame = self.cap.read()
                
                if ret and frame is not None:
                    # 转换为RGB格式（YOLO需要）
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    with self.lock:
                        self.frame = frame_rgb
                else:
                    print("[Camera] ⚠️ 读取帧失败")
                    time.sleep(0.1)
                    
            except Exception as e:
                print(f"[Camera] 捕获错误：{e}")
                time.sleep(0.1)
    
    def get_frame(self):
        """
        获取最新的视频帧
        
        Returns:
            numpy.ndarray: RGB格式的帧，如果没有则返回None
        """
        with self.lock:
            if self.frame is not None:
                return self.frame.copy()
            return None
    
    def stop(self):
        """停止摄像头"""
        self.is_running = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=2.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        print("[Camera] 摄像头已停止")
    
    def is_active(self):
        """检查摄像头是否活动"""
        return self.is_running and self.cap is not None and self.cap.isOpened()
    
    def switch_camera(self):
        """切换前后摄像头"""
        was_running = self.is_running
        
        if was_running:
            self.stop()
        
        # 切换摄像头索引
        self.camera_index = 1 - self.camera_index
        
        if was_running:
            self.start()
        
        print(f"[Camera] 已切换到摄像头 {self.camera_index}")
    
    def get_info(self):
        """获取摄像头信息"""
        if not self.cap:
            return None
        
        return {
            'index': self.camera_index,
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': int(self.cap.get(cv2.CAP_PROP_FPS)),
            'is_running': self.is_running
        }


def test_camera():
    """测试摄像头功能"""
    print("测试摄像头...")
    
    camera = CameraHandler()
    if not camera.start():
        print("✗ 摄像头测试失败")
        return False
    
    print("✓ 摄像头启动成功")
    print(f"  信息: {camera.get_info()}")
    
    # 尝试获取几帧
    for i in range(5):
        frame = camera.get_frame()
        if frame is not None:
            print(f"✓ 第{i+1}帧: {frame.shape}")
        else:
            print(f"✗ 第{i+1}帧: 无数据")
        time.sleep(0.5)
    
    camera.stop()
    print("✓ 摄像头测试完成")
    return True


if __name__ == "__main__":
    test_camera()

