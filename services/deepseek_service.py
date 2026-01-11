"""
DeepSeek AI服务模块 - 保留原项目的AI聊天功能
需要网络连接
"""
import requests
import json


class DeepSeekService:
    """DeepSeek AI服务类"""
    
    def __init__(self, api_key=None, base_url=None):
        """
        初始化DeepSeek服务
        
        Args:
            api_key: API密钥（如果为None，需要用户在设置中配置）
            base_url: API基础URL
        """
        # 从配置文件读取或使用默认值
        self.api_key = api_key or self._load_api_key()
        self.base_url = base_url or "https://api.deepseek.com/v1/chat/completions"
        self.model = "deepseek-chat"
        
        self.session = requests.Session()
        self.conversation_history = []
    
    def _load_api_key(self):
        """从配置文件加载API密钥"""
        try:
            # 尝试从本地配置文件读取
            with open('config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('deepseek_api_key', '')
        except:
            # 如果没有配置文件，返回空字符串
            return ''
    
    def _save_api_key(self, api_key):
        """保存API密钥到配置文件"""
        try:
            config = {}
            try:
                with open('config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
            except:
                pass
            
            config['deepseek_api_key'] = api_key
            
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            self.api_key = api_key
            return True
        except Exception as e:
            print(f"保存API密钥失败：{e}")
            return False
    
    def set_api_key(self, api_key):
        """设置API密钥"""
        return self._save_api_key(api_key)
    
    def chat(self, message, use_history=True):
        """
        发送消息到DeepSeek AI
        
        Args:
            message: 用户消息
            use_history: 是否使用对话历史
            
        Returns:
            AI回复文本
        """
        if not self.api_key:
            return "⚠️ 请先在设置中配置DeepSeek API密钥"
        
        try:
            # 构建消息列表
            messages = []
            
            # 系统提示
            messages.append({
                'role': 'system',
                'content': '你是一个友好的AI助手，专门帮助视障人士进行地图查询和路线规划。请用简洁明了的语言回答问题。'
            })
            
            # 添加历史对话（如果启用）
            if use_history and self.conversation_history:
                messages.extend(self.conversation_history[-6:])  # 只保留最近3轮对话
            
            # 添加当前消息
            messages.append({
                'role': 'user',
                'content': message
            })
            
            # 调用API
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': self.model,
                'messages': messages,
                'temperature': 0.7,
                'max_tokens': 500
            }
            
            print(f"[DeepSeek] 发送请求...")
            
            response = self.session.post(
                self.base_url,
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_reply = result['choices'][0]['message']['content']
                
                # 保存到历史
                if use_history:
                    self.conversation_history.append({
                        'role': 'user',
                        'content': message
                    })
                    self.conversation_history.append({
                        'role': 'assistant',
                        'content': ai_reply
                    })
                
                print(f"[DeepSeek] ✓ 收到回复")
                return ai_reply
            
            elif response.status_code == 401:
                return "❌ API密钥无效，请检查设置"
            
            elif response.status_code == 429:
                return "⚠️ 请求过于频繁，请稍后再试"
            
            else:
                return f"❌ 请求失败（错误码：{response.status_code}）"
                
        except requests.exceptions.Timeout:
            return "⚠️ 请求超时，请检查网络连接"
        
        except requests.exceptions.ConnectionError:
            return "⚠️ 网络连接失败，请检查网络"
        
        except Exception as e:
            print(f"[DeepSeek] 错误：{e}")
            return f"❌ 发生错误：{str(e)}"
    
    def chat_with_location(self, message, latitude, longitude):
        """
        带位置信息的聊天
        
        Args:
            message: 用户消息
            latitude: 纬度
            longitude: 经度
            
        Returns:
            AI回复文本
        """
        location_info = f"\n\n[用户位置：纬度{latitude}，经度{longitude}]"
        return self.chat(message + location_info)
    
    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []
        print("[DeepSeek] 对话历史已清空")
    
    def get_history(self):
        """获取对话历史"""
        return self.conversation_history
    
    def is_configured(self):
        """检查是否已配置API密钥"""
        return bool(self.api_key and len(self.api_key) > 0)


# 测试函数
def test_deepseek():
    """测试DeepSeek服务"""
    service = DeepSeekService()
    
    if not service.is_configured():
        print("⚠️ 未配置API密钥，跳过测试")
        return
    
    print("测试DeepSeek服务...")
    response = service.chat("你好，请介绍一下自己")
    print(f"回复: {response}")


if __name__ == "__main__":
    test_deepseek()

