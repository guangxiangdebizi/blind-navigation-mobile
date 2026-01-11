"""
YOLO检测器模块 - 使用TensorFlow Lite在移动端运行
检测盲道并判断转向
"""
import numpy as np
import cv2
import time
from threading import Lock

try:
    import tflite_runtime.interpreter as tflite
    TFLITE_AVAILABLE = True
except ImportError:
    try:
        import tensorflow.lite as tflite
        TFLITE_AVAILABLE = True
    except ImportError:
        TFLITE_AVAILABLE = False
        print("⚠️ TensorFlow Lite未安装")


class YOLODetector:
    """YOLO TFLite检测器类"""
    
    def __init__(self, model_path, conf_threshold=0.5, iou_threshold=0.4):
        """
        初始化YOLO检测器
        
        Args:
            model_path: TFLite模型文件路径
            conf_threshold: 置信度阈值
            iou_threshold: IOU阈值
        """
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.input_shape = None
        
        self.lock = Lock()
        self.last_direction = None
        self.last_direction_time = 0
        self.direction_cooldown = 5.0  # 5秒内不重复提示同一方向
        
        # 加载模型
        self._load_model()
    
    def _load_model(self):
        """加载TFLite模型"""
        if not TFLITE_AVAILABLE:
            print("[YOLO] ✗ TensorFlow Lite不可用")
            return False
        
        try:
            print(f"[YOLO] 加载模型: {self.model_path}")
            
            # 创建解释器
            self.interpreter = tflite.Interpreter(model_path=self.model_path)
            self.interpreter.allocate_tensors()
            
            # 获取输入输出详情
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            
            # 获取输入形状
            self.input_shape = self.input_details[0]['shape']
            print(f"[YOLO] ✓ 模型加载成功")
            print(f"[YOLO]   输入形状: {self.input_shape}")
            print(f"[YOLO]   输出数量: {len(self.output_details)}")
            
            return True
            
        except Exception as e:
            print(f"[YOLO] ✗ 模型加载失败：{e}")
            return False
    
    def preprocess(self, image):
        """
        预处理输入图像
        
        Args:
            image: OpenCV图像（RGB格式）
            
        Returns:
            预处理后的图像数组
        """
        # 获取目标尺寸
        input_height = self.input_shape[1]
        input_width = self.input_shape[2]
        
        # 调整大小
        resized = cv2.resize(image, (input_width, input_height))
        
        # 归一化到[0, 1]
        input_data = resized.astype(np.float32) / 255.0
        
        # 添加batch维度
        input_data = np.expand_dims(input_data, axis=0)
        
        return input_data
    
    def detect(self, image):
        """
        执行检测
        
        Args:
            image: OpenCV图像（RGB格式）
            
        Returns:
            (detections, annotated_image)
            detections: 检测结果列表 [{'bbox': [x1,y1,x2,y2], 'conf': 0.9, 'class': 0}, ...]
            annotated_image: 标注后的图像
        """
        if self.interpreter is None:
            print("[YOLO] 模型未加载")
            return [], image
        
        with self.lock:
            try:
                # 预处理
                input_data = self.preprocess(image)
                
                # 推理
                self.interpreter.set_tensor(self.input_details[0]['index'], input_data)
                self.interpreter.invoke()
                
                # 获取输出
                # 注意：不同版本的YOLO输出格式可能不同，这里需要根据实际模型调整
                output_data = self.interpreter.get_tensor(self.output_details[0]['index'])
                
                # 解析检测结果
                detections = self._parse_detections(output_data, image.shape)
                
                # 标注图像
                annotated_image = self._annotate_image(image.copy(), detections)
                
                return detections, annotated_image
                
            except Exception as e:
                print(f"[YOLO] 检测错误：{e}")
                return [], image
    
    def _parse_detections(self, output_data, image_shape):
        """
        解析模型输出
        
        Args:
            output_data: 模型输出
            image_shape: 原始图像形状
            
        Returns:
            检测结果列表
        """
        detections = []
        
        try:
            # YOLOv8 TFLite输出格式：[batch, num_boxes, num_classes + 4]
            # 前4个是bbox坐标，后面是类别概率
            
            image_height, image_width = image_shape[:2]
            
            # 移除batch维度
            output = output_data[0]
            
            for detection in output:
                # 提取bbox和置信度
                x1, y1, x2, y2 = detection[:4]
                scores = detection[4:]
                
                # 获取最高置信度的类别
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                # 过滤低置信度检测
                if confidence < self.conf_threshold:
                    continue
                
                # 将归一化坐标转换为像素坐标
                x1 = int(x1 * image_width)
                y1 = int(y1 * image_height)
                x2 = int(x2 * image_width)
                y2 = int(y2 * image_height)
                
                # 计算中心点
                center_x = (x1 + x2) / 2
                center_y = (y1 + y2) / 2
                
                detections.append({
                    'bbox': [x1, y1, x2, y2],
                    'center': (center_x, center_y),
                    'conf': float(confidence),
                    'class': int(class_id)
                })
        
        except Exception as e:
            print(f"[YOLO] 解析检测结果错误：{e}")
        
        return detections
    
    def _annotate_image(self, image, detections):
        """
        在图像上标注检测结果
        
        Args:
            image: 原始图像
            detections: 检测结果
            
        Returns:
            标注后的图像
        """
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            conf = det['conf']
            
            # 绘制矩形框
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # 绘制中心点
            center_x, center_y = det['center']
            cv2.circle(image, (int(center_x), int(center_y)), 5, (255, 0, 0), -1)
            
            # 绘制标签
            label = f"盲道: {conf:.2f}"
            cv2.putText(image, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return image
    
    def calculate_direction(self, detections, slope_threshold=0.3):
        """
        根据检测结果计算盲道方向
        
        Args:
            detections: 检测结果列表
            slope_threshold: 斜率阈值
            
        Returns:
            方向字符串：'left', 'right', 'straight' 或 None
        """
        if len(detections) < 2:
            return None
        
        # 检查冷却时间
        current_time = time.time()
        if current_time - self.last_direction_time < self.direction_cooldown:
            return None
        
        # 提取中心点
        centers = [det['center'] for det in detections]
        
        # 按y坐标排序（从上到下）
        centers_sorted = sorted(centers, key=lambda c: c[1])
        
        # 提取x和y坐标
        xs = np.array([c[0] for c in centers_sorted])
        ys = np.array([c[1] for c in centers_sorted])
        
        # 计算线性拟合斜率
        if len(xs) >= 2:
            slope = np.polyfit(ys, xs, 1)[0]
            
            print(f"[YOLO] 斜率: {slope:.3f}")
            
            # 判断方向
            direction = None
            if slope < -slope_threshold:
                direction = 'left'
                print(f"[YOLO] → 检测到左转")
            elif slope > slope_threshold:
                direction = 'right'
                print(f"[YOLO] → 检测到右转")
            else:
                direction = 'straight'
                # print(f"[YOLO] → 直行")
            
            # 如果方向变化，更新时间戳
            if direction != self.last_direction and direction in ['left', 'right']:
                self.last_direction = direction
                self.last_direction_time = current_time
                return direction
        
        return None
    
    def get_model_info(self):
        """获取模型信息"""
        if self.interpreter is None:
            return None
        
        return {
            'input_shape': self.input_shape.tolist(),
            'conf_threshold': self.conf_threshold,
            'iou_threshold': self.iou_threshold
        }


def test_detector():
    """测试检测器"""
    print("测试YOLO检测器...")
    
    model_path = '../assets/yolo_model.tflite'
    detector = YOLODetector(model_path)
    
    if detector.interpreter is None:
        print("✗ 检测器测试失败")
        return False
    
    print("✓ 检测器初始化成功")
    print(f"  模型信息: {detector.get_model_info()}")
    
    # 创建测试图像
    test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    detections, annotated = detector.detect(test_image)
    print(f"✓ 检测完成，发现 {len(detections)} 个目标")
    
    return True


if __name__ == "__main__":
    test_detector()

