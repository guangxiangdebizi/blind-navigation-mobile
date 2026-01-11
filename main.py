"""
盲人导航助手 - Kivy移动端主应用
简化版本 - 确保可打包
"""
import os

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.core.window import Window

# Android平台检测
try:
    from android.permissions import request_permissions, Permission
    ANDROID_PLATFORM = True
except ImportError:
    ANDROID_PLATFORM = False

# 设置窗口大小（开发时使用）
if not ANDROID_PLATFORM:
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
        
        # 跳过登录按钮（测试用）
        skip_btn = Button(
            text='游客模式',
            size_hint_y=0.15,
            font_size='18sp',
            background_color=(0.5, 0.5, 0.5, 1)
        )
        skip_btn.bind(on_press=self.skip_login)
        layout.add_widget(skip_btn)
        
        # 状态信息
        self.status_label = Label(
            text='',
            size_hint_y=0.15,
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
        
        # 简化登录逻辑
        app = App.get_running_app()
        app.current_user = {'username': username}
        self.manager.current = 'main'
    
    def skip_login(self, instance):
        """跳过登录"""
        app = App.get_running_app()
        app.current_user = {'username': '游客'}
        self.manager.current = 'main'


class MainScreen(Screen):
    """主界面 - 导航功能"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'main'
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 顶部信息栏
        top_bar = BoxLayout(size_hint_y=0.1)
        self.user_label = Label(text='欢迎使用', font_size='16sp')
        top_bar.add_widget(self.user_label)
        layout.add_widget(top_bar)
        
        # 状态显示区域
        self.status_label = Label(
            text='盲人导航助手\n\n系统就绪\n点击下方按钮开始使用',
            size_hint_y=0.4,
            font_size='18sp',
            halign='center'
        )
        layout.add_widget(self.status_label)
        
        # 功能按钮区域
        btn_layout = BoxLayout(orientation='vertical', size_hint_y=0.4, spacing=15, padding=20)
        
        # 开始导航按钮
        self.nav_btn = Button(
            text='开始盲道导航',
            background_color=(0.2, 0.8, 0.2, 1),
            font_size='22sp'
        )
        self.nav_btn.bind(on_press=self.start_navigation)
        btn_layout.add_widget(self.nav_btn)
        
        # AI助手按钮
        self.ai_btn = Button(
            text='AI地图助手',
            background_color=(0.2, 0.6, 1, 1),
            font_size='22sp'
        )
        self.ai_btn.bind(on_press=self.open_ai_chat)
        btn_layout.add_widget(self.ai_btn)
        
        # 退出按钮
        exit_btn = Button(
            text='退出登录',
            background_color=(0.8, 0.3, 0.3, 1),
            font_size='18sp',
            size_hint_y=0.6
        )
        exit_btn.bind(on_press=self.logout)
        btn_layout.add_widget(exit_btn)
        
        layout.add_widget(btn_layout)
        
        self.add_widget(layout)
        self.is_navigating = False
    
    def on_enter(self):
        """界面进入时触发"""
        app = App.get_running_app()
        if hasattr(app, 'current_user'):
            self.user_label.text = f"用户：{app.current_user['username']}"
    
    def start_navigation(self, instance):
        """开始/停止导航"""
        if not self.is_navigating:
            self.is_navigating = True
            self.nav_btn.text = '停止导航'
            self.nav_btn.background_color = (1, 0.2, 0.2, 1)
            self.status_label.text = '导航中...\n\n正在检测盲道\n请注意安全'
            
            # 请求摄像头权限（Android）
            if ANDROID_PLATFORM:
                request_permissions([
                    Permission.CAMERA,
                    Permission.RECORD_AUDIO,
                    Permission.ACCESS_FINE_LOCATION
                ])
            
            # 模拟导航提示
            Clock.schedule_once(self.simulate_nav_hint, 3)
        else:
            self.is_navigating = False
            self.nav_btn.text = '开始盲道导航'
            self.nav_btn.background_color = (0.2, 0.8, 0.2, 1)
            self.status_label.text = '导航已停止\n\n点击开始重新导航'
            Clock.unschedule(self.simulate_nav_hint)
    
    def simulate_nav_hint(self, dt):
        """模拟导航提示"""
        if self.is_navigating:
            self.status_label.text = '导航中...\n\n[检测中] 请继续直行\n保持在盲道上'
            Clock.schedule_once(self.simulate_nav_hint, 5)
    
    def open_ai_chat(self, instance):
        """打开AI聊天"""
        self.manager.current = 'chat'
    
    def logout(self, instance):
        """退出登录"""
        app = App.get_running_app()
        if hasattr(app, 'current_user'):
            del app.current_user
        self.manager.current = 'login'


class ChatScreen(Screen):
    """AI聊天界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'chat'
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 顶部栏
        top_bar = BoxLayout(size_hint_y=0.1)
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
        
        # 聊天显示区域
        self.chat_display = Label(
            text='你好！我是AI助手\n可以帮你查询地点和规划路线\n\n试试问我：\n- 天安门在哪里\n- 附近有什么餐厅\n- 从北京到上海怎么走',
            size_hint_y=0.6,
            font_size='14sp',
            halign='left',
            valign='top'
        )
        layout.add_widget(self.chat_display)
        
        # 输入区域
        input_layout = BoxLayout(size_hint_y=0.15, spacing=10)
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
    
    def send_message(self, instance):
        """发送消息"""
        message = self.message_input.text.strip()
        if not message:
            return
        
        self.chat_display.text += f'\n\n你: {message}'
        self.message_input.text = ''
        
        # 简化AI回复（需要网络时异步调用DeepSeek）
        self.chat_display.text += '\n\nAI: 收到您的问题，正在处理...'
        
        # 这里可以添加真正的DeepSeek API调用
        Clock.schedule_once(lambda dt: self.mock_ai_response(message), 1)
    
    def mock_ai_response(self, question):
        """模拟AI回复"""
        # 移除"正在处理"
        self.chat_display.text = self.chat_display.text.replace(
            '\n\nAI: 收到您的问题，正在处理...', ''
        )
        
        response = '感谢您的提问！由于网络原因，暂时无法获取详细信息。请确保网络连接正常后重试。'
        self.chat_display.text += f'\n\nAI: {response}'
    
    def go_back(self, instance):
        """返回主界面"""
        self.manager.current = 'main'


class BlindNavigationApp(App):
    """主应用类"""
    def build(self):
        """构建应用界面"""
        self.title = 'BlindNav'
        
        # 创建屏幕管理器
        sm = ScreenManager()
        sm.add_widget(LoginScreen())
        sm.add_widget(MainScreen())
        sm.add_widget(ChatScreen())
        
        return sm
    
    def on_start(self):
        """应用启动时"""
        print("盲人导航助手启动成功")
        
        # Android权限请求
        if ANDROID_PLATFORM:
            request_permissions([
                Permission.INTERNET,
                Permission.ACCESS_NETWORK_STATE
            ])


if __name__ == '__main__':
    BlindNavigationApp().run()
