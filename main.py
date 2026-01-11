"""
盲人导航助手 - Kivy移动端主应用
"""
import os
os.environ['KIVY_VIDEO'] = 'ffpyplayer'

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.core.window import Window

# 导入自定义模块
from models.database import Database
from utils.voice_utils import AndroidTTS
from utils.camera_utils import CameraHandler
from utils.yolo_detector import YOLODetector
from services.deepseek_service import DeepSeekService

# 设置窗口大小（开发时使用，打包后会自动适配手机屏幕）
Window.size = (360, 640)


class LoginScreen(Screen):
    """登录界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'login'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # 标题
        title = Label(
            text='盲人导航助手',
            font_size='24sp',
            size_hint_y=0.2,
            bold=True
        )
        layout.add_widget(title)
        
        # 用户名输入
        self.username_input = TextInput(
            hint_text='用户名',
            multiline=False,
            size_hint_y=0.1,
            font_size='18sp'
        )
        layout.add_widget(self.username_input)
        
        # 密码输入
        self.password_input = TextInput(
            hint_text='密码',
            password=True,
            multiline=False,
            size_hint_y=0.1,
            font_size='18sp'
        )
        layout.add_widget(self.password_input)
        
        # 登录按钮
        login_btn = Button(
            text='登录',
            size_hint_y=0.15,
            font_size='20sp',
            background_color=(0.2, 0.6, 1, 1)
        )
        login_btn.bind(on_press=self.do_login)
        layout.add_widget(login_btn)
        
        # 注册按钮
        register_btn = Button(
            text='注册新账号',
            size_hint_y=0.15,
            font_size='18sp',
            background_color=(0.3, 0.7, 0.3, 1)
        )
        register_btn.bind(on_press=self.go_to_register)
        layout.add_widget(register_btn)
        
        # 状态信息
        self.status_label = Label(
            text='',
            size_hint_y=0.1,
            color=(1, 0, 0, 1)
        )
        layout.add_widget(self.status_label)
        
        self.add_widget(layout)
    
    def do_login(self, instance):
        """执行登录"""
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()
        
        if not username or not password:
            self.status_label.text = '请输入用户名和密码'
            return
        
        db = Database()
        result = db.login_user(username, password)
        
        if result['success']:
            # 保存用户信息到app
            app = App.get_running_app()
            app.current_user = result['user']
            
            # 跳转到主界面
            self.manager.current = 'main'
            self.status_label.text = ''
        else:
            self.status_label.text = result['message']
    
    def go_to_register(self, instance):
        """跳转到注册界面"""
        self.manager.current = 'register'


class RegisterScreen(Screen):
    """注册界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'register'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # 标题
        title = Label(
            text='注册新账号',
            font_size='24sp',
            size_hint_y=0.15,
            bold=True
        )
        layout.add_widget(title)
        
        # 用户名输入
        self.username_input = TextInput(
            hint_text='用户名',
            multiline=False,
            size_hint_y=0.1,
            font_size='18sp'
        )
        layout.add_widget(self.username_input)
        
        # 密码输入
        self.password_input = TextInput(
            hint_text='密码',
            password=True,
            multiline=False,
            size_hint_y=0.1,
            font_size='18sp'
        )
        layout.add_widget(self.password_input)
        
        # 确认密码
        self.confirm_password_input = TextInput(
            hint_text='确认密码',
            password=True,
            multiline=False,
            size_hint_y=0.1,
            font_size='18sp'
        )
        layout.add_widget(self.confirm_password_input)
        
        # 注册按钮
        register_btn = Button(
            text='注册',
            size_hint_y=0.15,
            font_size='20sp',
            background_color=(0.3, 0.7, 0.3, 1)
        )
        register_btn.bind(on_press=self.do_register)
        layout.add_widget(register_btn)
        
        # 返回登录按钮
        back_btn = Button(
            text='返回登录',
            size_hint_y=0.15,
            font_size='18sp',
            background_color=(0.6, 0.6, 0.6, 1)
        )
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)
        
        # 状态信息
        self.status_label = Label(
            text='',
            size_hint_y=0.1,
            color=(1, 0, 0, 1)
        )
        layout.add_widget(self.status_label)
        
        self.add_widget(layout)
    
    def do_register(self, instance):
        """执行注册"""
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()
        confirm = self.confirm_password_input.text.strip()
        
        if not username or not password:
            self.status_label.text = '请填写完整信息'
            return
        
        if password != confirm:
            self.status_label.text = '两次密码不一致'
            return
        
        db = Database()
        result = db.register_user(username, password)
        
        if result['success']:
            self.status_label.text = '注册成功！请登录'
            self.status_label.color = (0, 1, 0, 1)
            # 2秒后跳转到登录界面
            Clock.schedule_once(lambda dt: self.go_back(None), 2)
        else:
            self.status_label.text = result['message']
            self.status_label.color = (1, 0, 0, 1)
    
    def go_back(self, instance):
        """返回登录界面"""
        self.manager.current = 'login'


class MainScreen(Screen):
    """主界面 - 导航功能"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'main'
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 顶部信息栏
        top_bar = BoxLayout(size_hint_y=0.08)
        self.user_label = Label(text='欢迎使用', font_size='16sp')
        settings_btn = Button(
            text='设置',
            size_hint_x=0.3,
            background_color=(0.5, 0.5, 0.5, 1)
        )
        settings_btn.bind(on_press=self.go_to_settings)
        top_bar.add_widget(self.user_label)
        top_bar.add_widget(settings_btn)
        layout.add_widget(top_bar)
        
        # 摄像头预览区域
        self.camera_image = Image(size_hint_y=0.5)
        layout.add_widget(self.camera_image)
        
        # 语音提示文本
        self.voice_text_label = Label(
            text='系统就绪，点击"开始导航"启动盲道检测',
            size_hint_y=0.15,
            font_size='16sp',
            text_size=(Window.width - 40, None),
            halign='center'
        )
        layout.add_widget(self.voice_text_label)
        
        # 控制按钮区域
        btn_layout = BoxLayout(size_hint_y=0.15, spacing=10)
        
        self.start_btn = Button(
            text='开始导航',
            background_color=(0.2, 0.8, 0.2, 1),
            font_size='20sp'
        )
        self.start_btn.bind(on_press=self.start_navigation)
        
        self.ai_chat_btn = Button(
            text='AI助手',
            background_color=(0.2, 0.6, 1, 1),
            font_size='20sp'
        )
        self.ai_chat_btn.bind(on_press=self.go_to_chat)
        
        btn_layout.add_widget(self.start_btn)
        btn_layout.add_widget(self.ai_chat_btn)
        layout.add_widget(btn_layout)
        
        self.add_widget(layout)
        
        # 初始化组件
        self.camera_handler = None
        self.yolo_detector = None
        self.tts = None
        self.is_navigating = False
    
    def on_enter(self):
        """界面进入时触发"""
        app = App.get_running_app()
        if hasattr(app, 'current_user'):
            self.user_label.text = f"用户：{app.current_user['username']}"
        
        # 初始化TTS
        if not self.tts:
            self.tts = AndroidTTS()
        
        # 初始化YOLO检测器
        if not self.yolo_detector:
            self.yolo_detector = YOLODetector('assets/yolo_model.tflite')
    
    def start_navigation(self, instance):
        """开始/停止导航"""
        if not self.is_navigating:
            # 开始导航
            self.is_navigating = True
            self.start_btn.text = '停止导航'
            self.start_btn.background_color = (1, 0.2, 0.2, 1)
            
            # 初始化摄像头
            if not self.camera_handler:
                self.camera_handler = CameraHandler()
                self.camera_handler.start()
            
            # 语音提示
            self.tts.speak('导航已启动，正在检测盲道')
            self.voice_text_label.text = '导航中...正在检测盲道方向'
            
            # 启动检测循环
            Clock.schedule_interval(self.process_frame, 1.0 / 10)  # 10 FPS
        else:
            # 停止导航
            self.is_navigating = False
            self.start_btn.text = '开始导航'
            self.start_btn.background_color = (0.2, 0.8, 0.2, 1)
            
            # 停止摄像头
            if self.camera_handler:
                self.camera_handler.stop()
            
            self.tts.speak('导航已停止')
            self.voice_text_label.text = '导航已停止'
            
            # 停止检测循环
            Clock.unschedule(self.process_frame)
    
    def process_frame(self, dt):
        """处理视频帧"""
        if not self.camera_handler or not self.is_navigating:
            return
        
        # 获取摄像头帧
        frame = self.camera_handler.get_frame()
        if frame is None:
            return
        
        # YOLO检测
        detections, annotated_frame = self.yolo_detector.detect(frame)
        
        # 更新显示
        self.update_camera_display(annotated_frame)
        
        # 判断转向并语音提示
        if detections and len(detections) >= 2:
            direction = self.yolo_detector.calculate_direction(detections)
            if direction:
                self.handle_direction_change(direction)
    
    def update_camera_display(self, frame):
        """更新摄像头显示"""
        import cv2
        buf = cv2.flip(frame, 0).tobytes()
        texture = Texture.create(
            size=(frame.shape[1], frame.shape[0]),
            colorfmt='bgr'
        )
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
        self.camera_image.texture = texture
    
    def handle_direction_change(self, direction):
        """处理方向变化"""
        app = App.get_running_app()
        user_name = app.current_user.get('username', '用户')
        
        if direction == 'left':
            message = f"{user_name}，请注意左转"
            self.voice_text_label.text = '检测到左转 ←'
        elif direction == 'right':
            message = f"{user_name}，请注意右转"
            self.voice_text_label.text = '检测到右转 →'
        else:
            return
        
        # 语音播报
        self.tts.speak(message)
    
    def go_to_settings(self, instance):
        """跳转到设置界面"""
        self.manager.current = 'settings'
    
    def go_to_chat(self, instance):
        """跳转到AI聊天界面"""
        self.manager.current = 'chat'


class ChatScreen(Screen):
    """AI聊天界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'chat'
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 顶部栏
        top_bar = BoxLayout(size_hint_y=0.08)
        back_btn = Button(
            text='返回',
            size_hint_x=0.3,
            background_color=(0.6, 0.6, 0.6, 1)
        )
        back_btn.bind(on_press=self.go_back)
        title = Label(text='AI地图助手', font_size='18sp', bold=True)
        top_bar.add_widget(back_btn)
        top_bar.add_widget(title)
        layout.add_widget(top_bar)
        
        # 聊天记录显示区域
        self.chat_display = Label(
            text='你好！我是AI助手，可以帮你查询地点、规划路线。\n\n例如：\n- "天安门的坐标"\n- "附近有什么餐厅"\n- "从A到B怎么走"',
            size_hint_y=0.6,
            text_size=(Window.width - 40, None),
            halign='left',
            valign='top'
        )
        layout.add_widget(self.chat_display)
        
        # 输入区域
        input_layout = BoxLayout(size_hint_y=0.12, spacing=10)
        self.message_input = TextInput(
            hint_text='输入你的问题...',
            multiline=False,
            font_size='16sp'
        )
        send_btn = Button(
            text='发送',
            size_hint_x=0.3,
            background_color=(0.2, 0.6, 1, 1)
        )
        send_btn.bind(on_press=self.send_message)
        input_layout.add_widget(self.message_input)
        input_layout.add_widget(send_btn)
        layout.add_widget(input_layout)
        
        self.add_widget(layout)
        
        # 初始化DeepSeek服务
        self.deepseek_service = None
    
    def on_enter(self):
        """进入界面时初始化"""
        if not self.deepseek_service:
            self.deepseek_service = DeepSeekService()
    
    def send_message(self, instance):
        """发送消息到DeepSeek AI"""
        message = self.message_input.text.strip()
        if not message:
            return
        
        # 显示用户消息
        current_text = self.chat_display.text
        self.chat_display.text = f"{current_text}\n\n你: {message}"
        self.message_input.text = ''
        
        # 异步调用AI（需要网络）
        import threading
        def call_ai():
            response = self.deepseek_service.chat(message)
            Clock.schedule_once(
                lambda dt: self.display_ai_response(response), 0
            )
        
        threading.Thread(target=call_ai, daemon=True).start()
        self.chat_display.text += "\n\nAI: 思考中..."
    
    def display_ai_response(self, response):
        """显示AI回复"""
        current_text = self.chat_display.text
        # 移除"思考中..."
        current_text = current_text.replace("\n\nAI: 思考中...", "")
        self.chat_display.text = f"{current_text}\n\nAI: {response}"
    
    def go_back(self, instance):
        """返回主界面"""
        self.manager.current = 'main'


class SettingsScreen(Screen):
    """设置界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'settings'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # 顶部栏
        top_bar = BoxLayout(size_hint_y=0.08)
        back_btn = Button(
            text='返回',
            size_hint_x=0.3,
            background_color=(0.6, 0.6, 0.6, 1)
        )
        back_btn.bind(on_press=self.go_back)
        title = Label(text='设置', font_size='18sp', bold=True)
        top_bar.add_widget(back_btn)
        top_bar.add_widget(title)
        layout.add_widget(top_bar)
        
        # 设置项（简化版）
        layout.add_widget(Label(text='语音设置', font_size='16sp', size_hint_y=0.1))
        layout.add_widget(Label(text='（更多设置功能开发中...）', size_hint_y=0.6))
        
        # 登出按钮
        logout_btn = Button(
            text='退出登录',
            size_hint_y=0.15,
            background_color=(1, 0.3, 0.3, 1)
        )
        logout_btn.bind(on_press=self.logout)
        layout.add_widget(logout_btn)
        
        self.add_widget(layout)
    
    def go_back(self, instance):
        """返回主界面"""
        self.manager.current = 'main'
    
    def logout(self, instance):
        """退出登录"""
        app = App.get_running_app()
        if hasattr(app, 'current_user'):
            del app.current_user
        self.manager.current = 'login'


class BlindNavigationApp(App):
    """主应用类"""
    def build(self):
        """构建应用界面"""
        self.title = '盲人导航助手'
        
        # 创建屏幕管理器
        sm = ScreenManager()
        
        # 添加所有界面
        sm.add_widget(LoginScreen())
        sm.add_widget(RegisterScreen())
        sm.add_widget(MainScreen())
        sm.add_widget(ChatScreen())
        sm.add_widget(SettingsScreen())
        
        return sm
    
    def on_start(self):
        """应用启动时"""
        # 初始化数据库
        db = Database()
        db.init_database()
        print("应用启动成功")
    
    def on_stop(self):
        """应用关闭时"""
        print("应用关闭")


if __name__ == '__main__':
    BlindNavigationApp().run()

