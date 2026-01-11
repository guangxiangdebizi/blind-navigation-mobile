[app]

# 应用名称
title = 盲人导航助手

# 包名
package.name = blindnavigation

# 包域名
package.domain = com.blindnav

# 源代码目录
source.dir = .

# 源代码包含的文件模式
source.include_exts = py,png,jpg,kv,atlas,json,db,tflite

# 主入口文件
source.main = main.py

# 版本号
version = 1.0.0

# 版本代码（整数，每次发布递增）
version.code = 1

# 应用依赖库
requirements = python3,kivy==2.3.0,pillow,numpy,opencv-python,requests,plyer,pyjnius,android

# 预编译的二进制库
# presplash图片（启动画面）
#presplash.filename = %(source.dir)s/assets/presplash.png

# 应用图标
#icon.filename = %(source.dir)s/assets/icon.png

# 支持的Android架构
android.archs = arm64-v8a, armeabi-v7a

# Android权限
android.permissions = INTERNET,CAMERA,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,RECORD_AUDIO

# Android特性
android.features = android.hardware.camera,android.hardware.camera.autofocus

# Android API级别
android.api = 31
android.minapi = 21
android.ndk = 25b

# 添加Java源代码（如果需要）
#android.add_src = 

# Gradle依赖
android.gradle_dependencies = com.android.support:support-v4:28.0.0

# Android库项目
#android.library_references = 

# Android应用主题
#android.apptheme = "@android:style/Theme.NoTitleBar"

# 方向（landscape, portrait, sensor）
orientation = portrait

# 是否全屏
fullscreen = 0

# 日志级别
log_level = 2

# 警告过滤
warn_on_root = 1


#
# iOS特定配置（如果需要iOS版本）
#
[ios]
ios.kivy_ios_url = https://github.com/kivy/kivy-ios
ios.kivy_ios_branch = master
ios.ios_deploy_url = https://github.com/phonegap/ios-deploy
ios.ios_deploy_branch = 1.10.0


#
# Buildozer配置
#
[buildozer]

# 日志级别（0 = 仅错误, 1 = 信息, 2 = 调试）
log_level = 2

# 警告提示
warn_on_root = 1

# 构建目录
build_dir = ./.buildozer

# 二进制文件输出目录
bin_dir = ./bin

