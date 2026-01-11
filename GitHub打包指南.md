# 🚀 GitHub Actions 自动打包APK指南

## 📋 准备工作

✅ 已完成：
- GitHub Actions配置文件已创建（`.github/workflows/build_apk.yml`）
- ONNX模型已复制到项目（`assets/yolo_model.onnx`）
- `.gitignore` 已配置
- Git仓库已初始化

---

## 🎯 打包步骤（5分钟）

### 第1步：上传到GitHub

```bash
# 1. 添加所有文件
git add .

# 2. 提交
git commit -m "Initial commit - 盲人导航助手移动端"

# 3. 在GitHub上创建新仓库
# 访问：https://github.com/new
# 仓库名：blind-navigation-mobile
# 选择：Public 或 Private（都可以）
# 不要勾选任何初始化选项（README、.gitignore等）

# 4. 连接到GitHub仓库（替换YOUR_USERNAME为你的GitHub用户名）
git remote add origin https://github.com/YOUR_USERNAME/blind-navigation-mobile.git

# 5. 推送代码
git branch -M main
git push -u origin main
```

### 第2步：触发构建

推送完成后：

1. 访问你的GitHub仓库
2. 点击顶部的 **"Actions"** 标签
3. 你会看到 "构建APK" 工作流正在运行
4. 等待20-30分钟（首次构建会下载Android SDK）

### 第3步：下载APK

构建完成后：

1. 在Actions页面找到成功的构建（绿色✓）
2. 点击进入构建详情
3. 在页面底部找到 **"Artifacts"** 区域
4. 点击 **"blind-navigation-debug"** 下载APK压缩包
5. 解压后得到 `.apk` 文件

---

## 📱 安装APK

### 方法1：直接安装

1. 将APK文件传输到手机
2. 在手机上打开文件管理器
3. 点击APK文件
4. 允许"未知来源"安装
5. 点击"安装"

### 方法2：ADB安装（需要连接电脑）

```bash
adb install blind-navigation-debug.apk
```

---

## 🔧 重新构建

如果需要修改代码后重新构建：

```bash
# 1. 修改代码
# 2. 提交并推送
git add .
git commit -m "Update: 修改说明"
git push

# GitHub Actions会自动开始构建
```

或者手动触发：

1. 访问GitHub仓库的Actions页面
2. 选择 "构建APK" 工作流
3. 点击 "Run workflow" 按钮
4. 选择分支（main）
5. 点击绿色的 "Run workflow" 按钮

---

## ⚙️ 配置说明

### DeepSeek API密钥

你的API密钥已保存在 `config.json` 中：
- ✅ 已配置，无需额外设置
- ⚠️ 如果不想公开密钥，可以使用GitHub Secrets

### 使用GitHub Secrets（可选）

1. 进入仓库设置：`Settings` → `Secrets and variables` → `Actions`
2. 点击 `New repository secret`
3. Name: `DEEPSEEK_API_KEY`
4. Value: `sk-ba2e3f0e50f9420ba83b15e54bbbcf35`
5. 修改代码读取环境变量：

```python
# 在 services/deepseek_service.py 中
import os
api_key = os.environ.get('DEEPSEEK_API_KEY', 'your-key')
```

---

## 📊 构建时间

| 阶段 | 时间 |
|------|------|
| 检出代码 | ~10秒 |
| 安装依赖 | ~3分钟 |
| 下载Android SDK | ~10分钟（首次） |
| 构建APK | ~8分钟 |
| 上传产物 | ~30秒 |
| **总计** | **~22分钟（首次）** |
| **后续构建** | **~5分钟** |

---

## ❓ 常见问题

### Q1: 构建失败怎么办？

A: 点击失败的构建，查看日志中的错误信息。常见原因：
- Python依赖版本冲突
- 模型文件缺失
- buildozer配置错误

### Q2: 如何查看构建日志？

A: 
1. Actions页面 → 点击构建
2. 点击左侧的构建步骤
3. 展开查看详细日志

### Q3: APK太大怎么办？

A: 
- 使用更小的模型
- 减少依赖库
- 启用ProGuard混淆压缩

---

## 🎉 完成！

现在你可以：
- ✅ 在任何设备上修改代码
- ✅ 推送到GitHub自动构建
- ✅ 随时下载最新APK
- ✅ 分享给团队成员

---

**下一步**：按照"第1步"上传代码到GitHub！

