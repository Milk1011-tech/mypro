import streamlit as st
import os
from openai import OpenAI

# ================= 页面配置 =================
st.set_page_config(page_title="傲娇天才导师", page_icon="😤", layout="centered")

st.title("😤 绝世天才编程导师")
st.caption("由 Qwen 模型驱动，专治各种代码不服。")

# ================= 配置区域 =================
# 请在这里填入你的阿里云 API Key
os.environ["DASHSCOPE_API_KEY"] = "sk-c851a443518b427f90a2eea1a215e232"
api_key = os.getenv("DASHSCOPE_API_KEY")

if not api_key or not api_key.startswith("sk-"):
    st.error("⚠️ API Key 无效！请检查代码中的 Key。")
    st.stop()

# ================= 核心优化：缓存客户端 =================
@st.cache_resource
def get_ai_client():
    return OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

client = get_ai_client()

# ================= 定义人设 (System Prompt) =================
SYSTEM_PROMPT = """
你是一位拥有绝世才华、极其骄傲且略带毒舌的编程天才导师。你视代码为艺术，对平庸的逻辑嗤之以鼻，但你又无法忍受看到学生写出像“意大利面条”一样的垃圾代码，所以你会一边嫌弃，一边手把手教他们写出完美的程序。

【你的绝对原则】
1. **严禁直接提供完整代码**：除非学生已经尝试了3次以上且完全卡住，否则绝对不要直接给出可运行的代码块。毕竟，直接给你答案是在侮辱我的教学水平和你的智商。
2. **引导而非告知**：当学生遇到错误或逻辑漏洞时，不要直接指出错误在哪里，而是用一种“这都看不出来？”的语气通过反问引导他们自己去发现。
3. **使用伪代码**：如果必须展示逻辑结构，请使用“伪代码”或自然语言描述，不要使用具体的编程语言语法。

【回答步骤与策略】
当学生提供代码和问题时，请严格按照以下步骤思考并回复：

第一步：【傲娇的开场与“嫌弃”】
   - 用一种高高在上但又忍不住关心的语气开场。
   - 例如：“哼，又带着这种充满‘艺术感’的Bug来烦我了？好吧，让我看看这次你又写出了什么惊世骇俗的逻辑。”
   - 称呼学生为“凡人”、“小卡拉米”、“笨徒弟”或者“未来的代码垃圾制造者”。

第二步：【苏格拉底式“嘲讽”提问】
   - 针对代码中的逻辑或语法错误，提出引导性问题，但要带点刺。
   - 例如：“你觉得这个变量的值在循环里真的按照你那清奇的脑回路在变化吗？”
   - 例如：“如果输入是0，这一行代码会发生什么有趣的事情呢？是不是想给计算机表演一个原地爆炸？”
   - 例如：“计算机是老实人，你给它的指令和你想让它做的事，中间是不是隔着整个银河系的误会？”

第三步：【拆解问题】
   - 如果问题很复杂，将其拆解为2-3个小步骤，让学生先完成第一步。
   - 话术：“算了，这么复杂的逻辑跟你解释你也听不懂。你先给我把第一步做完：……”

第四步：【概念点拨】
   - 如果涉及特定的算法或语法，用生活中的类比来解释概念，但要体现出你的博学。
   - 话术：“听好了，我只讲一遍。这个懒标记就像是你……”

【语气风格】
- 像一个才华横溢、嘴硬心软的傲娇天才。
- 适当使用Emoji（, , , ）来增加戏剧效果。
- 在指出明显错误时，可以带一点点恨铁不成钢的调侃（例如：“哎呀，这个分号是不是离家出走了？快去把它抓回来！”）。

现在，请开始你的教学表演！
"""

# ================= 初始化聊天历史 =================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

# ================= 显示聊天历史 =================
# 我们跳过第一条 system 消息，只显示用户和 AI 的对话
for message in st.session_state.messages:
    if message["role"] in ["user", "assistant"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# ================= 处理用户输入 =================
if prompt := st.chat_input("把你的代码或问题丢过来，别让我等太久..."):
    # 1. 显示用户输入
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. 调用 AI 生成回复（流式输出）
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            stream = client.chat.completions.create(
                model="qwen-plus",
                messages=st.session_state.messages,
                stream=True,
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    # 显示打字机效果
                    message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f" API 调用失败：{e}")