"""
SQLite数据库模块 - 替代原MySQL数据库
适用于移动端本地存储
"""
import sqlite3
import hashlib
import os
from datetime import datetime


class Database:
    """数据库操作类"""
    
    def __init__(self, db_path='blind_navigation.db'):
        """初始化数据库连接"""
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """连接数据库"""
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # 使结果可以用列名访问
            self.cursor = self.conn.cursor()
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None
    
    def init_database(self):
        """初始化数据库表结构"""
        self.connect()
        
        try:
            # 创建用户表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            ''')
            
            # 创建用户设置表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_settings (
                    user_id INTEGER PRIMARY KEY,
                    name TEXT DEFAULT '用户',
                    gender TEXT DEFAULT '未指定',
                    age TEXT DEFAULT '未指定',
                    voice_speed TEXT DEFAULT '中等',
                    voice_volume TEXT DEFAULT '中等',
                    user_mode TEXT DEFAULT '盲人端',
                    encourage TEXT DEFAULT '开',
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # 创建导航历史表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS navigation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    direction TEXT,
                    location TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            self.conn.commit()
            print("✓ 数据库初始化成功")
            return True
        except Exception as e:
            print(f"✗ 数据库初始化失败：{e}")
            return False
        finally:
            self.close()
    
    def hash_password(self, password):
        """密码哈希"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, password):
        """注册新用户"""
        self.connect()
        
        try:
            # 检查用户名是否已存在
            self.cursor.execute(
                'SELECT id FROM users WHERE username = ?',
                (username,)
            )
            if self.cursor.fetchone():
                return {
                    'success': False,
                    'message': '用户名已存在'
                }
            
            # 创建新用户
            hashed_password = self.hash_password(password)
            self.cursor.execute(
                'INSERT INTO users (username, password) VALUES (?, ?)',
                (username, hashed_password)
            )
            user_id = self.cursor.lastrowid
            
            # 创建默认设置
            self.cursor.execute(
                'INSERT INTO user_settings (user_id) VALUES (?)',
                (user_id,)
            )
            
            self.conn.commit()
            
            return {
                'success': True,
                'message': '注册成功',
                'user_id': user_id
            }
        except Exception as e:
            self.conn.rollback()
            return {
                'success': False,
                'message': f'注册失败：{str(e)}'
            }
        finally:
            self.close()
    
    def login_user(self, username, password):
        """用户登录"""
        self.connect()
        
        try:
            hashed_password = self.hash_password(password)
            
            self.cursor.execute(
                'SELECT id, username FROM users WHERE username = ? AND password = ?',
                (username, hashed_password)
            )
            user = self.cursor.fetchone()
            
            if user:
                # 更新最后登录时间
                self.cursor.execute(
                    'UPDATE users SET last_login = ? WHERE id = ?',
                    (datetime.now(), user['id'])
                )
                self.conn.commit()
                
                return {
                    'success': True,
                    'message': '登录成功',
                    'user': {
                        'id': user['id'],
                        'username': user['username']
                    }
                }
            else:
                return {
                    'success': False,
                    'message': '用户名或密码错误'
                }
        except Exception as e:
            return {
                'success': False,
                'message': f'登录失败：{str(e)}'
            }
        finally:
            self.close()
    
    def get_user_settings(self, user_id):
        """获取用户设置"""
        self.connect()
        
        try:
            self.cursor.execute(
                'SELECT * FROM user_settings WHERE user_id = ?',
                (user_id,)
            )
            settings = self.cursor.fetchone()
            
            if settings:
                return {
                    'name': settings['name'],
                    'gender': settings['gender'],
                    'age': settings['age'],
                    'voice_speed': settings['voice_speed'],
                    'voice_volume': settings['voice_volume'],
                    'user_mode': settings['user_mode'],
                    'encourage': settings['encourage']
                }
            else:
                # 返回默认设置
                return {
                    'name': '用户',
                    'gender': '未指定',
                    'age': '未指定',
                    'voice_speed': '中等',
                    'voice_volume': '中等',
                    'user_mode': '盲人端',
                    'encourage': '开'
                }
        except Exception as e:
            print(f"获取用户设置失败：{e}")
            return None
        finally:
            self.close()
    
    def update_user_settings(self, user_id, settings):
        """更新用户设置"""
        self.connect()
        
        try:
            self.cursor.execute('''
                UPDATE user_settings
                SET name = ?, gender = ?, age = ?, 
                    voice_speed = ?, voice_volume = ?,
                    user_mode = ?, encourage = ?
                WHERE user_id = ?
            ''', (
                settings.get('name', '用户'),
                settings.get('gender', '未指定'),
                settings.get('age', '未指定'),
                settings.get('voice_speed', '中等'),
                settings.get('voice_volume', '中等'),
                settings.get('user_mode', '盲人端'),
                settings.get('encourage', '开'),
                user_id
            ))
            
            self.conn.commit()
            return {
                'success': True,
                'message': '设置已保存'
            }
        except Exception as e:
            self.conn.rollback()
            return {
                'success': False,
                'message': f'保存失败：{str(e)}'
            }
        finally:
            self.close()
    
    def add_navigation_record(self, user_id, direction, location=None):
        """添加导航记录"""
        self.connect()
        
        try:
            self.cursor.execute(
                'INSERT INTO navigation_history (user_id, direction, location) VALUES (?, ?, ?)',
                (user_id, direction, location)
            )
            self.conn.commit()
            return True
        except Exception as e:
            print(f"添加导航记录失败：{e}")
            return False
        finally:
            self.close()

