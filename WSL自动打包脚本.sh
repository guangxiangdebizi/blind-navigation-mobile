#!/bin/bash
# WSL自动打包脚本 - 在WSL Ubuntu中运行
# 使用方法：bash WSL自动打包脚本.sh

set -e  # 遇到错误立即停止

echo "=============================================="
echo "  盲人导航助手 - WSL自动打包脚本"
echo "=============================================="
echo ""

# 1. 安装系统依赖
echo "[1/7] 安装系统依赖..."
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3-pip \
    build-essential git ffmpeg libsdl2-dev libsdl2-image-dev \
    libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev \
    libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev

# 2. 创建虚拟环境
echo ""
echo "[2/7] 创建Python 3.12虚拟环境..."
python3.12 -m venv venv_build
source venv_build/bin/activate

# 3. 安装Python依赖
echo ""
echo "[3/7] 安装Python依赖..."
pip install --upgrade pip
pip install buildozer cython==0.29.33
pip install ultralytics opencv-python-headless

# 4. 转换YOLO模型
echo ""
echo "[4/7] 转换YOLO模型为TFLite..."
python convert_yolo_to_tflite.py

# 检查模型是否生成
if [ -f "assets/yolo_model.tflite" ]; then
    echo "✓ YOLO模型转换成功！"
    ls -lh assets/yolo_model.tflite
else
    echo "✗ YOLO模型转换失败！"
    exit 1
fi

# 5. 清理旧的构建文件
echo ""
echo "[5/7] 清理旧的构建文件..."
rm -rf .buildozer bin

# 6. 构建APK
echo ""
echo "[6/7] 开始构建APK..."
echo "  （首次构建需要20-40分钟，请耐心等待...）"
echo ""

buildozer android debug

# 7. 完成
echo ""
echo "=============================================="
echo "  🎉 APK构建完成！"
echo "=============================================="
echo ""

# 查找生成的APK文件
APK_FILE=$(find bin -name "*.apk" | head -n 1)

if [ -n "$APK_FILE" ]; then
    echo "APK文件位置：$APK_FILE"
    echo "文件大小：$(du -h "$APK_FILE" | cut -f1)"
    echo ""
    echo "Windows路径：$(wslpath -w "$APK_FILE")"
    echo ""
    echo "安装到手机："
    echo "  方法1：adb install $APK_FILE"
    echo "  方法2：将APK传到手机，直接点击安装"
else
    echo "✗ 未找到APK文件，请检查构建日志"
    exit 1
fi

echo ""
echo "✓ 全部完成！"

