"""
语音工具模块 - 使用Android TTS（文本转语音）
替代原项目的pyttsx3，更适合移动端
"""
import time
from threading import Thread, Lock
from queue import Queue

try:
    # 在Android上使用plyer库调用TTS
    from plyer import tts
    ANDROID_TTS_AVAILABLE = True
except ImportError:
    # 开发环境下的占位符
    ANDROID_TTS_AVAILABLE = False
    print("⚠️ 警告：plyer未安装，TTS功能将不可用")
    print("   在Android设备上会自动启用TTS")


class AndroidTTS:
    """Android TTS语音合成类"""
    
    def __init__(self):
        """初始化TTS"""
        self.speech_queue = Queue()
        self.is_speaking = False
        self.lock = Lock()
        self.worker_thread = None
        self.last_speak_time = 0
        self.cooldown = 3.0  # 语音间隔（秒）
        
        # 启动工作线程
        self._start_worker()
    
    def _start_worker(self):
        """启动语音工作线程"""
        if not self.worker_thread or not self.worker_thread.is_alive():
            self.worker_thread = Thread(target=self._speech_worker, daemon=True)
            self.worker_thread.start()
            print("✓ TTS工作线程已启动")
    
    def _speech_worker(self):
        """语音播放工作线程"""
        while True:
            try:
                # 从队列获取语音任务
                text = self.speech_queue.get()
                
                if text is None:  # None表示停止线程
                    break
                
                # 检查冷却时间
                current_time = time.time()
                if current_time - self.last_speak_time < self.cooldown:
                    print(f"[TTS] 跳过（冷却中）: {text}")
                    self.speech_queue.task_done()
                    continue
                
                # 播放语音
                with self.lock:
                    self.is_speaking = True
                    self._do_speak(text)
                    self.last_speak_time = time.time()
                    self.is_speaking = False
                
                self.speech_queue.task_done()
                
            except Exception as e:
                print(f"[TTS] 错误：{e}")
                self.is_speaking = False
    
    def _do_speak(self, text):
        """实际执行语音合成"""
        try:
            if ANDROID_TTS_AVAILABLE:
                # 在Android上使用系统TTS
                print(f"[TTS] 播放: {text}")
                tts.speak(text)
                
                # 等待语音播放完成（估算时间）
                # 中文平均每字0.3秒
                estimated_duration = len(text) * 0.3
                time.sleep(estimated_duration)
            else:
                # 开发环境下只打印文本
                print(f"[TTS模拟] {text}")
                time.sleep(len(text) * 0.1)  # 模拟播放时间
                
        except Exception as e:
            print(f"[TTS] 播放失败：{e}")
    
    def speak(self, text):
        """
        添加语音到队列
        
        Args:
            text: 要播放的文本
        """
        if not text or not text.strip():
            return
        
        print(f"[TTS] 加入队列: {text}")
        self.speech_queue.put(text)
    
    def speak_immediate(self, text):
        """
        立即播放语音（清空队列）
        
        Args:
            text: 要播放的文本
        """
        # 清空队列
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
                self.speech_queue.task_done()
            except:
                break
        
        # 添加新语音
        self.speak(text)
    
    def stop(self):
        """停止TTS服务"""
        self.speech_queue.put(None)
        print("[TTS] 服务已停止")
    
    def is_busy(self):
        """检查是否正在播放"""
        return self.is_speaking or not self.speech_queue.empty()


# 全局TTS实例（单例模式）
_tts_instance = None

def get_tts():
    """获取全局TTS实例"""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = AndroidTTS()
    return _tts_instance


def speak(text):
    """便捷函数：播放语音"""
    tts = get_tts()
    tts.speak(text)


def speak_immediate(text):
    """便捷函数：立即播放语音"""
    tts = get_tts()
    tts.speak_immediate(text)

