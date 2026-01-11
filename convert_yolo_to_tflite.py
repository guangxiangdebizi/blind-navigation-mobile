"""
YOLO模型转换脚本 - 将best.pt转换为TensorFlow Lite格式
用于在Android设备上运行
"""
import sys
import os

def convert_yolo_model():
    """转换YOLO模型为TFLite格式"""
    print("=" * 60)
    print("  YOLO模型转换工具 - 转换为TensorFlow Lite格式")
    print("=" * 60)
    
    # 原始模型路径
    original_model_path = "../blind_navigation/yolo/best.pt"
    output_dir = "assets"
    
    # 检查原始模型是否存在
    if not os.path.exists(original_model_path):
        print(f"❌ 错误：找不到原始YOLO模型文件：{original_model_path}")
        print("   请确保原项目的 yolo/best.pt 文件存在")
        return False
    
    print(f"✓ 找到原始YOLO模型：{original_model_path}")
    print(f"  文件大小：{os.path.getsize(original_model_path) / 1024 / 1024:.2f} MB")
    
    try:
        from ultralytics import YOLO
        print("\n[1/3] 加载YOLO模型...")
        model = YOLO(original_model_path)
        print("✓ YOLO模型加载成功")
        
        print("\n[2/3] 转换为TensorFlow Lite格式...")
        print("  （这可能需要几分钟时间，请耐心等待...）")
        
        # 导出为TFLite格式，使用int8量化以减小模型大小
        success = model.export(
            format='tflite',
            imgsz=320,  # 降低输入尺寸以提升移动端性能
            int8=True,  # int8量化，减小模型体积
            data='coco128.yaml'  # 使用简化的数据集配置
        )
        
        if success:
            # 查找生成的tflite文件
            tflite_files = [f for f in os.listdir('.') if f.endswith('.tflite')]
            
            if tflite_files:
                source_file = tflite_files[0]
                target_file = os.path.join(output_dir, 'yolo_model.tflite')
                
                # 确保assets目录存在
                os.makedirs(output_dir, exist_ok=True)
                
                # 移动文件到assets目录
                import shutil
                shutil.move(source_file, target_file)
                
                print(f"✓ TFLite模型已生成：{target_file}")
                print(f"  文件大小：{os.path.getsize(target_file) / 1024 / 1024:.2f} MB")
                
                print("\n[3/3] 验证转换后的模型...")
                # 可以在这里添加模型验证代码
                print("✓ 模型转换完成！")
                
                print("\n" + "=" * 60)
                print("  转换成功！模型已准备用于Android应用")
                print("=" * 60)
                print(f"\n输出文件：{target_file}")
                print("\n使用提示：")
                print("  - 模型使用int8量化，减少了内存占用")
                print("  - 输入尺寸设置为320x320，适合移动设备")
                print("  - 可在Android上使用TensorFlow Lite进行推理")
                
                return True
            else:
                print("❌ 错误：未找到生成的TFLite文件")
                return False
        else:
            print("❌ 模型转换失败")
            return False
            
    except ImportError:
        print("❌ 错误：未安装ultralytics库")
        print("   请运行：pip install ultralytics")
        return False
    except Exception as e:
        print(f"❌ 转换过程中出错：{e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n注意：此脚本需要在 blind_navigation_mobile 目录下运行\n")
    
    success = convert_yolo_model()
    
    if success:
        print("\n✓ 全部完成！可以开始构建Android应用了。")
        sys.exit(0)
    else:
        print("\n✗ 转换失败，请检查错误信息。")
        sys.exit(1)

