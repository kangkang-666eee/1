import os
from openai import OpenAI

# 填入您提供的 DeepSeek 秘钥
DEEPSEEK_API_KEY = "sk-ddd838bac2134db687273baecb2ebeb3"

def get_deepseek_client():
    return OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

def analyze_task_progress(task_data, history=None):
    """
    使用 DeepSeek 分析任务进度并支持对话历史
    """
    client = get_deepseek_client()
    
    messages = [
        {"role": "system", "content": "你是一个有经验的车载移动采集项目经理。你不仅能分析任务进度，还能根据采集到的 GPS 坐标、拍摄时间、审核状态提供专业的质量分析和执行建议。你的回答应该专业、简洁且具有指导意义。"}
    ]
    
    # 如果有历史记录，添加到消息中
    if history:
        messages.extend(history)
    
    # 添加当前上下文
    context_prompt = f"当前任务上下文信息如下：\n{task_data}\n\n请根据以上信息回答用户的问题或提供分析。"
    messages.append({"role": "user", "content": context_prompt})
    
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI 响应失败: {str(e)}"
