# 盲人导航助手 - Android移动端

本项目是[盲人导航助手Web版](../blind_navigation/)的移动端版本，专门为Android设备优化，支持完全本地化运行。

## 🎯 主要特性

- ✅ **本地YOLO检测** - 使用TensorFlow Lite在设备上实时检测盲道
- ✅ **实时摄像头** - 调用手机摄像头实时分析盲道方向
- ✅ **Android TTS语音** - 使用系统原生语音合成，低延迟高质量
- ✅ **SQLite数据库** - 轻量级本地数据存储
- ✅ **DeepSeek AI聊天** - 保留AI地图助手功能（需要网络）
- ✅ **完全离线导航** - 核心导航功能无需网络

## 📱 系统要求

- **Android版本**: 5.0 (API 21) 或更高
- **存储空间**: 至少200MB
- **权限需求**:
  - 摄像头（必需）
  - 网络访问（AI功能可选）
  - 位置信息（可选）

## 🚀 构建步骤

### 1. 环境准备

在Linux或macOS上安装Buildozer（Windows用户请使用WSL）：

```bash
# 安装系统依赖（Ubuntu/Debian）
sudo apt update
sudo apt install -y python3-pip build-essential git ffmpeg libsdl2-dev \
    libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev \
    libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev

# 安装Buildozer
pip3 install buildozer cython==0.29.33
```

### 2. 转换YOLO模型

首先需要将原项目的YOLO模型转换为TFLite格式：

```bash
cd blind_navigation_mobile

# 确保已安装ultralytics
pip install ultralytics

# 运行转换脚本
python convert_yolo_to_tflite.py
```

转换成功后，`assets/yolo_model.tflite` 文件会自动生成。

### 3. 配置DeepSeek API（可选）

如果需要使用AI聊天功能，创建 `config.json` 文件：

```json
{
  "deepseek_api_key": "你的API密钥"
}
```

或者在应用内的设置界面中配置。

### 4. 构建APK

```bash
# 首次构建（会下载Android SDK/NDK，需要较长时间）
buildozer android debug

# 后续构建
buildozer android debug

# 构建发布版本
buildozer android release
```

构建完成后，APK文件位于 `bin/` 目录下。

### 5. 安装到设备

```bash
# 通过USB安装（需要开启USB调试）
buildozer android deploy run

# 或手动安装
adb install bin/blindnavigation-1.0.0-arm64-v8a-debug.apk
```

## 📖 使用说明

### 首次使用

1. **注册账号** - 打开应用，点击"注册新账号"
2. **登录** - 使用注册的账号登录
3. **授权权限** - 允许应用访问摄像头和存储

### 盲道导航

1. **开始导航** - 点击"开始导航"按钮
2. **调整角度** - 将手机摄像头对准前方盲道
3. **语音提示** - 系统会自动检测方向变化并语音播报

### AI助手（需要网络）

1. **打开聊天** - 点击"AI助手"按钮
2. **输入问题** - 例如"天安门的坐标"、"附近有什么餐厅"
3. **获取回答** - AI会基于DeepSeek模型给出回答

## 🔧 开发调试

### 在电脑上测试（不打包APK）

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用（会在电脑窗口中显示）
python main.py
```

**注意**: 电脑上测试时，某些Android特定功能（如TTS、摄像头）可能无法正常工作。

### 查看日志

```bash
# 实时查看应用日志
buildozer android logcat

# 或使用adb
adb logcat | grep python
```

## 📂 项目结构

```
blind_navigation_mobile/
├── main.py                      # 主应用入口
├── buildozer.spec               # APK打包配置
├── requirements.txt             # Python依赖
├── convert_yolo_to_tflite.py   # YOLO模型转换脚本
│
├── models/                      # 数据库模型
│   ├── __init__.py
│   └── database.py             # SQLite数据库操作
│
├── utils/                       # 工具模块
│   ├── __init__.py
│   ├── voice_utils.py          # Android TTS语音
│   ├── camera_utils.py         # 摄像头处理
│   └── yolo_detector.py        # YOLO TFLite推理
│
├── services/                    # 服务模块
│   ├── __init__.py
│   └── deepseek_service.py     # DeepSeek AI服务
│
├── screens/                     # UI界面（如果使用KV语言）
│
└── assets/                      # 资源文件
    └── yolo_model.tflite       # 转换后的YOLO模型
```

## 🔄 与Web版的差异

| 功能 | Web版 | 移动端 |
|------|-------|--------|
| 盲道检测 | YOLO (PyTorch) | YOLO (TFLite) |
| 语音合成 | Edge TTS / pyttsx3 | Android TTS |
| AI对话 | Ollama (本地3B模型) | DeepSeek API (联网) |
| 数据库 | MySQL | SQLite |
| 摄像头 | OpenCV + Web | Android Camera2 |
| 地图 | 百度地图 API | DeepSeek + GPS |

## ⚠️ 常见问题

### Q1: 构建失败，提示找不到SDK

**A**: 首次构建时Buildozer会自动下载SDK，需要耐心等待。如果网络不好，可以手动设置代理：

```bash
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890
buildozer android debug
```

### Q2: 模型转换失败

**A**: 确保安装了最新版ultralytics：

```bash
pip install --upgrade ultralytics
```

### Q3: 应用闪退

**A**: 检查logcat日志查找原因：

```bash
adb logcat | grep -E "python|kivy"
```

### Q4: TTS无声音

**A**: 确认手机系统TTS已启用：
- 设置 → 辅助功能 → 文字转语音输出
- 选择合适的中文TTS引擎

### Q5: YOLO检测速度慢

**A**: 可以调整模型输入尺寸（在 `convert_yolo_to_tflite.py` 中修改 `imgsz` 参数）：

```python
model.export(format='tflite', imgsz=224)  # 更小更快，但精度降低
```

## 📝 开发计划

- [x] 基础框架搭建
- [x] YOLO TFLite集成
- [x] 摄像头实时检测
- [x] 语音播报
- [x] 用户登录系统
- [x] DeepSeek AI集成
- [ ] GPS定位和位置分享
- [ ] 离线地图功能
- [ ] 更多个性化设置
- [ ] 优化UI/UX
- [ ] 性能优化

## 📄 许可证

MIT License - 详见 [LICENSE](../LICENSE)

## 🙏 致谢

- 原Web版项目团队
- YOLO模型训练团队
- Kivy框架开发者
- DeepSeek AI

