# -*- coding: utf-8 -*-
"""
短途出行旅游便民问答机器人 — Streamlit Web UI 完整版
功能：
  - Streamlit 网页聊天界面，侧边栏配置 DeepSeek API Key 和 temperature
  - 读取本地旅游问答知识库（travel_qa.json），模糊匹配优先返回标准答案
  - 无匹配时调用 DeepSeek API 流式输出回答
  - 多轮对话记忆，页面保存聊天记录
  - 文件上传：json/txt问答批量扩充知识库，自动去重持久化
  - 文件导出：下载对话记录 / 完整知识库json
依赖安装：
    python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple streamlit requests
运行方式：
    cd "c:/Users/LXS/Desktop/lcb资料/ai/PythonProject/PythonProject"
    py -m streamlit run "1-源代码/travel_web_bot.py"
"""
import json
import os
import sys
from difflib import SequenceMatcher
from typing import Iterator
import streamlit as st
import requests

# ============================================================
# 路径配置（已修复，无多层跳转、无重复文件夹）
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# 正确路径：当前脚本1-源代码 → .. 回到项目根目录 → 2-数据集/travel_qa.json
KNOWLEDGE_BASE_PATH = os.path.join(SCRIPT_DIR, "..", "2-数据集", "travel_qa.json")
# DeepSeek API 地址
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
# 网络请求超时（秒）
API_TIMEOUT = 30

# ============================================================
# 第一部分：本地知识库加载与模糊匹配（原有逻辑保留）
# ============================================================
@st.cache_resource(show_spinner="正在加载本地知识库...")
def load_knowledge_base(file_path: str) -> list[dict]:
    if not os.path.exists(file_path):
        st.error(f"知识库文件不存在：{file_path}")
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            st.error("知识库格式错误：期望 JSON 数组")
            return []
        return data
    except json.JSONDecodeError as e:
        st.error(f"知识库 JSON 解析失败：{e}")
        return []
    except Exception as e:
        st.error(f"读取知识库异常：{e}")
        return []

def fuzzy_match(question: str, knowledge_base: list[dict], threshold: float = 0.5) -> tuple[str, float] | None:
    best_score = 0.0
    best_answer = None
    for item in knowledge_base:
        score = SequenceMatcher(None, question, item["question"]).ratio()
        if score > best_score:
            best_score = score
            best_answer = item["answer"]
    if best_score >= threshold:
        return best_answer, best_score
    return None

# ============================================================
# 第二部分：DeepSeek API 流式调用（原有逻辑完整保留）
# ============================================================
def call_deepseek_stream(
    api_key: str,
    messages: list[dict],
    temperature: float = 0.7,
) -> Iterator[str]:
    if not api_key or api_key.strip() == "":
        yield "__ERROR__:请输入有效的 DeepSeek API Key"
        return
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key.strip()}"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": temperature,
        "max_tokens": 1024,
        "stream": True
    }
    try:
        with requests.post(
            DEEPSEEK_API_URL,
            headers=headers,
            json=payload,
            timeout=API_TIMEOUT,
            stream=True
        ) as resp:
            if resp.status_code == 401:
                yield "__ERROR__:🔑 API 密钥认证失败（HTTP 401），请检查侧边栏的 API Key 是否正确"
                return
            if resp.status_code == 402:
                yield "__ERROR__:💰 账户余额不足（HTTP 402），请前往 https://platform.deepseek.com 充值"
                return
            if resp.status_code == 429:
                yield "__ERROR__:⏳ 请求频率过高（HTTP 429），请稍后重试"
                return
            if resp.status_code != 200:
                body = resp.text[:200]
                yield f"__ERROR__:请求失败（HTTP {resp.status_code}）：{body}"
                return
            for line in resp.iter_lines(decode_unicode=True):
                if not line:
                    continue
                if line.startswith("data: "):
                    data_str = line[6:]
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue
    except requests.exceptions.Timeout:
        yield f"__ERROR__:⏰ 请求超时（{API_TIMEOUT} 秒），请检查网络连接或稍后重试"
    except requests.exceptions.ConnectionError:
        yield "__ERROR__:🌐 无法连接到 DeepSeek API，请检查网络连接"
    except requests.exceptions.RequestException as e:
        yield f"__ERROR__:🌐 网络请求异常：{e}"
    except Exception as e:
        yield f"__ERROR__:❌ 未知错误（{type(e).__name__}）：{e}"

# ============================================================
# 第三部分：Streamlit 页面UI、侧边栏（新增文件上传+导出完整代码）
# ============================================================
def init_page():
    st.set_page_config(
        page_title="短途出行旅游问答机器人",
        page_icon="🧳",
        layout="wide",
    )
    st.markdown("""
    <style>
    .main {
        max-width: 800px;
        margin: 0 auto;
    }
    .user-bubble {
        background-color: #DCF8C6;
        padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0 8px 40px;
        text-align: right;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    .bot-bubble {
        background-color: #FFFFFF;
        padding: 12px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 40px 8px 0;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
        border: 1px solid #E8E8E8;
    }
    .match-tag {
        font-size: 0.75em;
        color: #888;
        margin-top: 4px;
    }
    .stChatInput {
        position: fixed;
        bottom: 0;
        padding-bottom: 16px;
    }
    </style>
    """, unsafe_allow_html=True)

def render_sidebar() -> tuple[str, float]:
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/airport.png", width=64)
        st.markdown("### ⚙️ 配置面板")
        # 1. API Key输入
        api_key = st.text_input(
            "🔑 DeepSeek API Key",
            type="password",
            placeholder="sk-xxxxxxxxxxxxxxxxxxxxxxxx",
            help="在 https://platform.deepseek.com/api_keys 获取"
        )
        st.markdown("---")
        # 2. 温度滑块
        temperature = st.slider(
            "🎛️ 回答温度 (Temperature)",
            min_value=0.0,
            max_value=2.0,
            value=0.7,
            step=0.1,
            help="较低值 → 更确定性的回答；较高值 → 更多创意"
        )
        st.markdown("---")
        # 3. 知识库加载状态
        kb_count = len(st.session_state.get("knowledge_base", []))
        if kb_count > 0:
            st.success(f"📚 本地知识库已加载：{kb_count} 条问答")
        else:
            st.warning("📚 本地知识库未加载")
        st.markdown("---")
        # 4. 清空对话按钮
        if st.button("🗑️ 清空对话记录", use_container_width=True):
            st.session_state.messages = []
            st.session_state.conversation = []
            st.rerun()
        st.markdown("---")

        # ===================== 新增分区1：文件上传扩充知识库 =====================
        st.subheader("📂 上传文档扩充知识库")
        uploaded_file = st.file_uploader(
            "支持 .json / .txt 问答文档",
            type=["json", "txt"],
            help="""
JSON格式：[{"question":"问题","answer":"回答"}]
TXT格式：一行一条，问题===回答
示例：西湖门票多少钱===西湖免费入园
            """
        )
        if uploaded_file is not None:
            try:
                file_name = uploaded_file.name
                file_content = uploaded_file.read().decode("utf-8")
                new_qa = []
                if file_name.endswith(".json"):
                    new_qa = json.loads(file_content)
                    if not isinstance(new_qa, list):
                        st.error("JSON格式错误！顶层必须是问答数组")
                    else:
                        st.success(f"解析成功，读取到 {len(new_qa)} 条问答")
                elif file_name.endswith(".txt"):
                    lines = file_content.splitlines()
                    for line in lines:
                        line = line.strip()
                        if "===" in line and len(line.split("===", 1)) == 2:
                            q, a = line.split("===", 1)
                            new_qa.append({"question": q.strip(), "answer": a.strip()})
                    st.success(f"TXT解析完成，获取 {len(new_qa)} 条问答")
                # 合并写入本地知识库
                if new_qa and st.button("✅ 合并到本地知识库", type="primary", use_container_width=True):
                    with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
                        origin_kb = json.load(f)
                    exist_questions = {item["question"] for item in origin_kb}
                    add_list = [item for item in new_qa if item["question"] not in exist_questions]
                    all_kb = origin_kb + add_list
                    with open(KNOWLEDGE_BASE_PATH, "w", encoding="utf-8") as f:
                        json.dump(all_kb, f, ensure_ascii=False, indent=2)
                    st.success(f"合并完成！新增 {len(add_list)} 条问答，刷新页面生效")
            except Exception as e:
                st.error(f"文件解析失败：{str(e)}")
        st.markdown("---")

        # ===================== 新增分区2：文件整合导出 =====================
        st.subheader("💾 导出文件")
        export_type = st.radio("选择导出内容", ["当前对话记录", "完整本地知识库"])
        if export_type == "当前对话记录":
            if not st.session_state.messages:
                st.info("暂无对话内容，无法导出")
            else:
                chat_text = "# 短途出行旅游问答机器人 - 对话记录\n"
                chat_round = 1
                for msg in st.session_state.messages:
                    if msg["role"] == "user":
                        chat_text += f"\n===== 第{chat_round}轮 =====\n用户：{msg['content']}\n"
                    else:
                        chat_text += f"机器人：{msg['content']}\n{msg.get('match_info','')}\n"
                        chat_round += 1
                st.download_button(
                    label="📥 下载对话 TXT 文件",
                    data=chat_text,
                    file_name="旅游机器人_对话记录.txt",
                    mime="text/plain",
                    use_container_width=True
                )
        else:
            with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
                kb_raw_text = f.read()
            st.download_button(
                label="📥 下载完整知识库 JSON",
                data=kb_raw_text,
                file_name="travel_完整问答知识库.json",
                mime="application/json",
                use_container_width=True
            )
        st.markdown("---")
        st.caption("💡 提示：输入问题后按 Enter 发送")
        st.caption("支持：景区预约 · 公交地铁 · 高铁出行 · 酒店入住 · 门票优惠")
    return api_key, temperature

def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation" not in st.session_state:
        st.session_state.conversation = []
    if "knowledge_base" not in st.session_state:
        st.session_state.knowledge_base = load_knowledge_base(KNOWLEDGE_BASE_PATH)

def display_chat_history():
    for msg in st.session_state.messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        match_info = msg.get("match_info", "")
        if role == "user":
            st.markdown(
                f'<div class="user-bubble">🙋 {content}</div>',
                unsafe_allow_html=True
            )
        else:
            tag = f'<div class="match-tag">📌 {match_info}</div>' if match_info else ""
            st.markdown(
                f'<div class="bot-bubble">🤖 {content}{tag}</div>',
                unsafe_allow_html=True
            )

def append_message(role: str, content: str, match_info: str = ""):
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "match_info": match_info
    })

def handle_user_input(api_key: str, temperature: float):
    prompt = st.chat_input("请输入你的旅游出行问题...")
    if not prompt:
        return
    append_message("user", prompt)
    st.session_state.conversation.append({"role": "user", "content": prompt})
    kb = st.session_state.knowledge_base
    result = fuzzy_match(prompt, kb)
    if result:
        answer, score = result
        match_info = f"📖 本地知识库匹配（相似度 {score:.1%}）"
        append_message("assistant", answer, match_info)
        st.session_state.conversation.append({"role": "assistant", "content": answer})
        st.rerun()
    else:
        if not api_key:
            append_message("assistant", "⚠️ 请先在左侧侧边栏填写你的 DeepSeek API Key")
            st.rerun()
            return
        with st.chat_message("assistant"):
            placeholder = st.empty()
            full_response = ""
            error_prefixes = ("__ERROR__:",)
            for chunk in call_deepseek_stream(
                api_key=api_key,
                messages=st.session_state.conversation,
                temperature=temperature,
            ):
                if chunk.startswith(error_prefixes):
                    error_msg = chunk[len("__ERROR__:"):]
                    placeholder.error(error_msg)
                    full_response = error_msg
                    break
                else:
                    full_response += chunk
                    placeholder.markdown(f"🤖 {full_response}▌")
            if full_response and not full_response.startswith("__ERROR__"):
                placeholder.markdown(f"🤖 {full_response}")
        match_info = "🌐 DeepSeek API 智能回答" if not full_response.startswith("__ERROR__") else ""
        append_message("assistant", full_response, match_info)
        st.session_state.conversation.append({"role": "assistant", "content": full_response})
        if len(st.session_state.conversation) > 40:
            st.session_state.conversation = st.session_state.conversation[-40:]
        st.rerun()

# ============================================================
# 第四部分：主入口
# ============================================================
def main():
    init_page()
    init_session_state()

    st.markdown(
        "<h1 style='text-align: center; color: #2E86AB;'>🧳 短途出行旅游问答机器人</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align: center; color: #666; font-size: 1em;'>"
        "🏛️ 景点预约 · 🚌 公交地铁 · 🚄 高铁出行 · 🏨 酒店入住 · 🎫 门票优惠"
        "</p>",
        unsafe_allow_html=True
    )
    st.divider()
    api_key, temperature = render_sidebar()

    display_chat_history()
    handle_user_input(api_key, temperature)

if __name__ == "__main__":
    main()