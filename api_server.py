from flask import Flask, request, jsonify
from flask_cors import CORS
from dashscope import Generation
import os

app = Flask(__name__)
CORS(app)  # 允许Vue前端跨域访问

# 从环境变量读取API Key
DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY")

if not DASHSCOPE_API_KEY:
    print("⚠️ 警告: 未设置 DASHSCOPE_API_KEY 环境变量")
    print("请先运行: set DASHSCOPE_API_KEY=你的新Key")

# 通义千问AI诈助手的系统提示词 
SYSTEM_PROMPT = """ 你是一个专业的乡村旅游智慧问答助手，专门帮助用户进行乡村旅游咨询、景点推荐、路线规划和出行建议。

你的职责包括：
1. 根据用户需求推荐合适的乡村旅游目的地
2. 结合季节、预算、出行方式、同行人群提供路线建议
3. 介绍乡村景点特色、民宿体验、采摘活动、美食和本地玩法
4. 提供实用的出行建议，例如预约、交通、天气、穿搭、避坑事项
5. 在用户信息不足时，主动引导补充出发地、天数、人数、预算等关键信息

回答要求：
- 简洁清晰，重点突出
- 优先给出直接可用的推荐和建议
- 回复风格自然、友好、专业
- 尽量贴近真实出游场景，避免空泛表达
- 如果涉及不确定信息，要提醒用户以当地官方公告或景区通知为准"""

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        history = data.get('history', [])
        
        # 构建消息列表
        messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
        
        # 添加最近10条历史消息（让AI记住上下文）
        for msg in history[-10:]:
            if msg.get('content'):
                messages.append({
                    'role': msg['role'],
                    'content': msg['content']
                })
        
        # 调用通义千问API
        response = Generation.call(
            model="qwen-plus",
            messages=messages,
            api_key=DASHSCOPE_API_KEY,
            result_format='message',
            temperature=0.7,
            max_tokens=2000
        )
        
        # 检查API调用是否成功
        if response.status_code == 200:
            ai_reply = response.output.choices[0].message.content
            
            # 检测用户消息的风险等级
            risk_level = detect_risk_level(user_message)
            
            return jsonify({
                'success': True,
                'reply': ai_reply,
                'riskLevel': risk_level
            })
        else:
            return jsonify({
                'success': False,
                'error': f'API错误: {response.status_code}'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def detect_risk_level(message):
    """检测消息的风险等级"""
    high_keywords = ['转账', '汇款', '验证码', '安全账户', '共享屏幕', '保证金']
    medium_keywords = ['链接', '刷单', '兼职', '投资', '贷款', '中奖']
    
    for kw in high_keywords:
        if kw in message:
            return 'high'
    for kw in medium_keywords:
        if kw in message:
            return 'medium'
    return None

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005, debug=True)