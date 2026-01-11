# 🚀 Windows打包完整方案（终极版）

## ✅ 当前进度

**已完成**：
- ✅ Python 3.12虚拟环境（`venv312`）
- ✅ TensorFlow 2.20.0 安装成功
- ✅ YOLO → ONNX 转换成功（`best.onnx` 11.6 MB）
- ✅ DeepSeek API 已配置
- ✅ 完整移动端代码已创建

**问题**：
- ❌ TFLite转换需要Linux（ai-edge-litert只支持Linux）
- ❌ Buildozer打包需要Linux环境

---

## 🎯 实际可行方案（3选1）

### ⭐ 方案1：使用WSL完成打包（最简单）

**时间：30分钟**

#### 步骤1：安装WSL

在Windows PowerShell（管理员）中运行：

```powershell
wsl --install Ubuntu
```

重启电脑后，设置Ubuntu用户名和密码。

#### 步骤2：进入WSL并转换模型

```bash
# 打开WSL终端
wsl

# 进入项目目录（WSL可以访问Windows文件）
cd /mnt/c/Users/26214/Desktop/blindproject/blind_navigation_mobile

# 安装Python 3.12和依赖
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3-pip \
    build-essential git ffmpeg libsdl2-dev libsdl2-image-dev \
    libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev \
    libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev

# 创建虚拟环境
python3.12 -m venv venv_wsl
source venv_wsl/bin/activate

# 安装依赖
pip install ultralytics tensorflow ai-edge-litert

# 转换YOLO模型
python convert_yolo_to_tflite.py
```

#### 步骤3：构建APK

```bash
# 安装Buildozer
pip install buildozer cython==0.29.33

# 构建APK
buildozer android debug

# APK位置
ls -lh bin/*.apk
```

APK会生成在 `bin/` 目录，你可以在Windows中访问：
`C:\Users\26214\Desktop\blindproject\blind_navigation_mobile\bin\`

---

### 方案2：使用GitHub Actions云端打包（全自动）

**时间：10分钟设置 + 20分钟等待**

创建 `.github/workflows/build_apk.yml` 文件：

```yaml
name: Build APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python 3.12
      uses: actions/setup-python@v2
      with:
        python-version: 3.12
    
    - name: Install dependencies
      run: |
        sudo apt-get update
        sudo apt-get install -y build-essential git ffmpeg \
          libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev \
          libsdl2-ttf-dev libportmidi-dev libswscale-dev \
          libavformat-dev libavcodec-dev zlib1g-dev
        
        pip install buildozer cython==0.29.33
        pip install ultralytics tensorflow ai-edge-litert
    
    - name: Convert YOLO model
      run: python convert_yolo_to_tflite.py
    
    - name: Build APK
      run: buildozer android debug
    
    - name: Upload APK
      uses: actions/upload-artifact@v2
      with:
        name: app-debug.apk
        path: bin/*.apk
```

推送代码到GitHub后，Actions会自动构建，下载生成的APK即可。

---

### 方案3：使用ONNX模型（跳过TFLite）

**时间：现在立即可用**

ONNX模型已经生成好了！修改代码使用ONNX Runtime：

#### 优点：
- ✅ 模型已转换完成（11.6 MB）
- ✅ ONNX Runtime在Android上性能很好
- ✅ 跳过TFLite转换

#### 修改点：

在 `utils/yolo_detector.py` 中，将TFLite改为ONNX Runtime：

```python
import onnxruntime as ort

class YOLODetector:
    def __init__(self, model_path):
        self.session = ort.InferenceSession(model_path)
        # ... 其他代码
```

然后使用WSL或GitHub Actions打包即可。

---

## 🎁 我推荐的组合方案

**最快方案**：使用WSL（方案1）
- 30分钟内完成
- 本地控制
- 一次配置，永久使用

**最省事方案**：GitHub Actions（方案2）
- 全自动化
- 无需本地Linux
- 适合团队协作

**兼容性最好**：ONNX模型（方案3）
- 现有ONNX可直接用
- Android性能优秀
- 跳过复杂转换

---

## 🚀 立即开始（推荐WSL）

### 一键命令（在Windows PowerShell管理员中运行）：

```powershell
# 1. 安装WSL
wsl --install Ubuntu

# 重启后，打开Ubuntu终端，运行：
cd /mnt/c/Users/26214/Desktop/blindproject/blind_navigation_mobile
bash WSL自动打包脚本.sh
```

我已经创建好了自动化脚本 `WSL自动打包脚本.sh`，只需运行即可！

---

## ❓ 需要我做什么？

请回复：
- **A** - 帮我配置WSL并完成打包
- **B** - 帮我设置GitHub Actions
- **C** - 修改代码使用ONNX模型
- **D** - 我自己来，给我文档就行

---

**当前ONNX模型位置**：
`C:\Users\26214\Desktop\blindproject\blind_navigation\yolo\best.onnx`（11.6 MB）

这个模型可以直接用于Android应用！🎉

