[app]

# 应用名称（使用英文避免编码问题）
title = BlindNav

# 包名
package.name = blindnavigation

# 包域名
package.domain = com.blindnav

# 源代码目录
source.dir = .

# 源代码包含的文件模式
source.include_exts = py,png,jpg,kv,atlas,json,onnx

# 排除的模式
source.exclude_dirs = tests,bin,.buildozer,.git,.github,__pycache__

# 主入口文件（直接指定文件名）
# source.main = main.py

# 版本号
version = 1.0.0

# 应用依赖库（简化版本，移除opencv）
requirements = python3,kivy==2.3.0,pillow,requests,plyer,pyjnius,android,certifi

# 支持的Android架构（只用一个简化构建）
android.archs = arm64-v8a

# Android权限
android.permissions = INTERNET,CAMERA,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,RECORD_AUDIO

# Android API级别
android.api = 33
android.minapi = 21
android.ndk = 25b

# Android SDK路径（由buildozer自动设置）
# android.sdk_path =
# android.ndk_path =

# 方向
orientation = portrait

# 是否全屏
fullscreen = 0

# 日志级别
log_level = 2


[buildozer]

# 日志级别
log_level = 2

# 构建目录
build_dir = ./.buildozer

# 二进制文件输出目录
bin_dir = ./bin
