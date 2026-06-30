# -*- coding: utf-8 -*-
"""生成AI大模型课程答辩Word稿"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
import os

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "AI大模型课程答辩稿.docx")
# Fallback to desktop
DESKTOP = os.path.expanduser("~") + "/Desktop/"
OUTPUT_PATH = os.path.join(DESKTOP, "AI大模型课程答辩稿.docx")

doc = Document()

# ============================================================
# 全局样式设置
# ============================================================
style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# 设置页边距
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)

def add_heading_styled(text, level=1):
    """添加带样式的标题"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        if level == 1:
            run.font.size = Pt(22)
            run.font.color.rgb = RGBColor(0, 51, 102)
        elif level == 2:
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(0, 70, 127)
        elif level == 3:
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(0, 90, 150)
    return heading

def add_para(text, bold=False, indent=False, font_size=12):
    """添加正文段落"""
    para = doc.add_paragraph()
    para.paragraph_format.line_spacing = 1.5
    para.paragraph_format.space_after = Pt(6)
    if indent:
        para.paragraph_format.first_line_indent = Cm(0.74)
    run = para.add_run(text)
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.font.size = Pt(font_size)
    run.bold = bold
    return para

def add_bullet(text, level=0):
    """添加项目符号"""
    para = doc.add_paragraph(style='List Bullet')
    para.clear()
    run = para.add_run(text)
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.font.size = Pt(12)
    return para

def add_code_block(code_text):
    """添加代码块（灰色背景的段落）"""
    para = doc.add_paragraph()
    para.paragraph_format.line_spacing = 1.2
    para.paragraph_format.space_before = Pt(6)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.left_indent = Cm(1)
    # 添加灰色底纹
    shading_elm = para.paragraph_format.element.get_or_add_pPr()
    shd = shading_elm.makeelement(qn('w:shd'), {
        qn('w:val'): 'clear',
        qn('w:color'): 'auto',
        qn('w:fill'): 'F0F0F0'
    })
    shading_elm.append(shd)
    run = para.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(50, 50, 50)
    return para

# ============================================================
# 封面
# ============================================================
for _ in range(6):
    doc.add_paragraph()

title_para = doc.add_paragraph()
title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_run = title_para.add_run('AI大模型课程答辩')
title_run.font.name = '黑体'
title_run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
title_run.font.size = Pt(36)
title_run.font.color.rgb = RGBColor(0, 51, 102)
title_run.bold = True

doc.add_paragraph()

subtitle_para = doc.add_paragraph()
subtitle_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub_run = subtitle_para.add_run('—— 基于DeepSeek大模型的旅游问答机器人设计与实现')
sub_run.font.name = '楷体'
sub_run._element.rPr.rFonts.set(qn('w:eastAsia'), '楷体')
sub_run.font.size = Pt(18)
sub_run.font.color.rgb = RGBColor(80, 80, 80)

for _ in range(4):
    doc.add_paragraph()

info_items = [
    '答辩人：梁宸宾',
    '学  号：23211010129',
    '课程名称：AI大模型应用开发',
    '项目名称：短途出行旅游便民问答机器人',
    '答辩日期：2026年6月'
]
for item in info_items:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(item)
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(14)

# 分页
doc.add_page_break()

# ============================================================
# 目录页
# ============================================================
add_heading_styled('目  录', level=1)
toc_items = [
    '一、课程背景与AI大模型概述',
    '    1.1 课程学习背景',
    '    1.2 AI大模型技术发展现状',
    '    1.3 DeepSeek大模型介绍',
    '二、项目背景与需求分析',
    '    2.1 项目选题背景',
    '    2.2 功能需求分析',
    '三、系统架构设计',
    '    3.1 整体架构',
    '    3.2 技术栈选型',
    '四、核心技术实现',
    '    4.1 本地知识库构建与模糊匹配',
    '    4.2 DeepSeek API智能问答集成',
    '    4.3 Streamlit Web交互界面',
    '    4.4 知识库动态扩充与导出',
    '五、项目成果展示',
    '六、课程学习总结与展望',
    '    6.1 学习心得',
    '    6.2 不足与改进方向',
    '    6.3 未来展望',
]
for item in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.8
    r = p.add_run(item)
    r.font.name = '宋体'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(12)

doc.add_page_break()

# ============================================================
# 第一章：课程背景与AI大模型概述
# ============================================================
add_heading_styled('一、课程背景与AI大模型概述', level=1)

add_heading_styled('1.1 课程学习背景', level=2)
add_para(
    '随着人工智能技术的飞速发展，以GPT系列、DeepSeek、文心一言、通义千问等为代表的大语言模型'
    '（Large Language Model, LLM）正深刻改变着人机交互的方式。AI大模型凭借其强大的自然语言理解'
    '与生成能力，在智能客服、内容创作、代码生成、教育培训等领域展现出巨大的应用潜力。',
    indent=True
)
add_para(
    '本课程"AI大模型应用开发"旨在培养学生掌握大模型API的调用方法、本地知识库的构建技术、'
    '以及基于大模型的实际应用系统开发能力。通过理论与实践相结合的教学方式，使学生能够独立完成'
    '一个完整的AI大模型应用项目的设计与开发。',
    indent=True
)
add_para(
    '课程核心学习内容包括：大模型基本原理与API接口调用、提示词工程（Prompt Engineering）、'
    '检索增强生成（RAG）架构设计、本地知识库构建与模糊匹配算法、Web应用框架（Streamlit）开发、'
    '以及异常处理与用户体验优化等工程实践技能。',
    indent=True
)

add_heading_styled('1.2 AI大模型技术发展现状', level=2)
add_para(
    '当前，AI大模型技术正处于快速发展阶段。国际上，OpenAI的GPT-4o、Anthropic的Claude、'
    'Google的Gemini等闭源模型在多项基准测试中表现卓越；国内，DeepSeek、智谱AI的GLM系列、'
    '阿里通义千问、百度文心一言、字节跳动豆包等大模型百花齐放，在中文理解和生成任务上表现'
    '出色，部分模型已达到国际领先水平。',
    indent=True
)
add_para(
    '大模型应用开发的核心技术路线主要包括：（1）直接API调用模式——通过HTTP请求调用云端大模型'
    '服务，适用于快速原型开发；（2）检索增强生成（RAG）——将本地知识库与大模型结合，先检索'
    '相关信息再交由大模型生成回答，提高准确性和专业性；（3）微调（Fine-tuning）——在特定领域'
    '数据上训练模型，使其更加适应垂直场景的需求。本项目采用了前两种技术路线的结合方案。',
    indent=True
)

add_heading_styled('1.3 DeepSeek大模型介绍', level=2)
add_para(
    'DeepSeek（深度求索）是中国领先的AI大模型，由深度求索公司研发。DeepSeek系列模型在多个'
    '国际基准测试中表现优异，尤其在数学推理、代码生成、中文理解等任务上具有显著优势。其API'
    '接口兼容OpenAI格式，开发友好度高，且定价极具竞争力，非常适合教学实验和个人开发者使用。',
    indent=True
)
add_para(
    'DeepSeek Chat API支持多轮对话、流式输出（Streaming）、温度参数调节等高级功能。其中流式'
    '输出可以实现逐字返回结果，大幅提升用户交互体验；温度参数（Temperature）可以在0~2之间调节，'
    '较低值使回答更加确定和一致，较高值则增加回答的多样性和创造性。本项目充分利用了这些特性，'
    '实现了高质量、可配置的智能问答系统。',
    indent=True
)

doc.add_page_break()

# ============================================================
# 第二章：项目背景与需求分析
# ============================================================
add_heading_styled('二、项目背景与需求分析', level=1)

add_heading_styled('2.1 项目选题背景', level=2)
add_para(
    '随着国内旅游业的快速复苏和持续增长，短途出行、周边游已成为人们休闲生活的重要组成。'
    '然而，游客在出行过程中常常面临诸多信息获取难题：景区是否需要提前预约？公交地铁如何乘坐？'
    '高铁行李携带有哪些限制？酒店入住有哪些注意事项？门票是否有优惠政策？这些高频问题如果'
    '依赖人工客服解答，不仅效率低下，而且难以实现24小时不间断服务。',
    indent=True
)
add_para(
    '基于此背景，本项目设计并实现了一款"短途出行旅游便民问答机器人"，利用AI大模型技术与本地'
    '知识库相结合的方式，为游客提供准确、及时、全天候的旅游出行咨询服务，涵盖景区预约、'
    '公交地铁、高铁出行、酒店入住、门票优惠五大核心场景。',
    indent=True
)

add_heading_styled('2.2 功能需求分析', level=2)
add_para('本系统需要满足以下核心功能需求：', indent=True)
add_bullet('本地知识库问答：基于预构建的旅游问答知识库，对用户问题进行模糊匹配，快速返回标准答案')
add_bullet('AI智能补答：当本地知识库无法覆盖用户问题时，自动调用DeepSeek大模型API生成智能回答')
add_bullet('多轮连续对话：支持上下文记忆的多轮对话，而非孤立的单轮问答')
add_bullet('命令行交互界面：提供简洁友好的命令行版本，支持quit退出和Ctrl+C中断')
add_bullet('Web可视化界面：基于Streamlit构建现代化网页聊天界面，支持API Key配置和参数调节')
add_bullet('知识库动态扩充：支持用户通过文件上传（JSON/TXT格式）扩充本地知识库，自动去重合并')
add_bullet('对话记录导出：支持将当前对话记录导出为TXT文件，或导出完整知识库JSON文件')
add_bullet('完善的异常处理：覆盖网络超时、API密钥错误、余额不足、请求频率限制等异常场景')

doc.add_page_break()

# ============================================================
# 第三章：系统架构设计
# ============================================================
add_heading_styled('三、系统架构设计', level=1)

add_heading_styled('3.1 整体架构', level=2)
add_para(
    '本系统采用"本地知识库优先 + AI大模型兜底"的双引擎混合架构。用户提问后，系统首先通过'
    '模糊匹配算法在本地知识库中检索最相似的问题；若匹配相似度达到阈值（默认50%），则直接返回'
    '标准答案；否则自动调用DeepSeek API进行智能回答，实现了准确性与覆盖率的平衡。',
    indent=True
)
add_para('系统整体架构如下图所示（文字描述）：', indent=True)
add_para('┌─────────────────────────────────────────────────────┐', indent=True)
add_para('│                   用户交互层                         │', indent=True)
add_para('│   命令行界面 (travel_bot.py) / Web界面 (travel_web_bot.py)  │', indent=True)
add_para('├─────────────────────────────────────────────────────┤', indent=True)
add_para('│                   业务逻辑层                         │', indent=True)
add_para('│   输入预处理 → 模糊匹配引擎 → 对话历史管理 → 答案渲染    │', indent=True)
add_para('├─────────────────────────────────────────────────────┤', indent=True)
add_para('│                   数据与AI层                         │', indent=True)
add_para('│   本地知识库(JSON) ←→ DeepSeek API ←→ 文件I/O         │', indent=True)
add_para('└─────────────────────────────────────────────────────┘', indent=True)

add_heading_styled('3.2 技术栈选型', level=2)
add_para('本项目采用以下技术栈：', indent=True)

# 技术栈表格
table = doc.add_table(rows=9, cols=3)
table.style = 'Light Grid Accent 1'
headers = ['技术类别', '技术选型', '选型理由']
for i, header in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = header
    for para in cell.paragraphs:
        for run in para.runs:
            run.font.bold = True

tech_data = [
    ['编程语言', 'Python 3', '生态丰富、AI领域首选语言'],
    ['大模型API', 'DeepSeek Chat API', '中文能力强、性价比高、兼容OpenAI格式'],
    ['Web框架', 'Streamlit', '纯Python构建Web应用、学习曲线低、适合快速原型'],
    ['模糊匹配', 'difflib.SequenceMatcher', 'Python标准库、零依赖、文本相似度计算'],
    ['HTTP请求', 'requests库', '成熟稳定、支持流式读取和超时控制'],
    ['数据存储', 'JSON文件', '轻量级、人类可读、易于编辑和维护'],
    ['对话管理', 'Session State', 'Streamlit内置状态管理、支持页面重载保持'],
    ['开发工具', 'PyCharm / VS Code', '主流Python IDE、完善的调试和代码提示'],
]
for row_idx, row_data in enumerate(tech_data):
    for col_idx, cell_text in enumerate(row_data):
        table.rows[row_idx + 1].cells[col_idx].text = cell_text

doc.add_paragraph()

doc.add_page_break()

# ============================================================
# 第四章：核心技术实现
# ============================================================
add_heading_styled('四、核心技术实现', level=1)

add_heading_styled('4.1 本地知识库构建与模糊匹配', level=2)
add_para(
    '本地知识库是本系统的第一道防线，存储了330+条精心整理的旅游问答对，覆盖景区预约、公交地铁、'
    '高铁出行、酒店入住、门票优惠五大类别。每条数据包含question（问题）和answer（标准答案）'
    '两个字段，以JSON数组格式存储，便于程序读取和人工维护。',
    indent=True
)
add_para('知识库数据结构示例：', indent=True)
add_code_block('''[
    {"question": "去本地景区游览需要提前预约吗？",
     "answer": "大部分热门景区需要提前通过官方微信公众号、小程序或App实名预约..."},
    {"question": "乘坐公交能用手机支付吗？",
     "answer": "可以，打开支付宝或微信的乘车码，对准扫码口即可扣费乘车..."}
]''')

add_para(
    '模糊匹配引擎使用Python标准库difflib中的SequenceMatcher算法。该算法基于最长公共子序列'
    '（LCS）计算两个字符串的相似度比率（0~1之间的浮点数）。系统遍历知识库中的所有问题，计算'
    '与用户输入的最高相似度。当最高相似度 ≥ 阈值（默认0.5，即50%）时，直接返回对应的标准答案；'
    '否则转交DeepSeek API处理。这种策略在保证高覆盖率的同时，有效控制了API调用成本。',
    indent=True
)
add_para('模糊匹配核心代码逻辑：', indent=True)
add_code_block('''def fuzzy_match(question, knowledge_base, threshold=0.5):
    best_score = 0.0
    best_answer = None
    for item in knowledge_base:
        score = SequenceMatcher(None, question, item["question"]).ratio()
        if score > best_score:
            best_score = score
            best_answer = item["answer"]
    if best_score >= threshold:
        return best_answer, best_score  # 命中本地库
    return None  # 未命中，转调API''')

add_heading_styled('4.2 DeepSeek API智能问答集成', level=2)
add_para(
    '当本地知识库无法匹配时，系统自动调用DeepSeek Chat API进行智能回答。本系统实现了两种API'
    '调用模式：命令行版本使用非流式调用，Web版本使用流式调用（SSE, Server-Sent Events）。',
    indent=True
)
add_para('API集成的关键技术要点：', bold=True)
add_bullet('多轮对话上下文管理：将历史对话以[{"role":"user","content":"..."},{"role":"assistant","content":"..."}]格式维护，每次请求时携带最近10轮（20条消息），平衡上下文完整性与Token消耗')
add_bullet('流式输出解析：通过iter_lines()逐行读取SSE数据流，解析"data: "前缀的JSON块，提取delta.content增量文本，实现逐字显示效果')
add_bullet('完善的异常捕获链：覆盖401（密钥错误）、402（余额不足）、429（频率限制）、Timeout（超时）、ConnectionError（连接失败）、JSONDecodeError（解析失败）等全链路异常')
add_bullet('参数可配置化：Temperature参数通过Web侧边栏滑块调节（0.0~2.0），平衡回答的确定性与创造性')
add_para('')
add_para('API请求核心参数配置：', bold=True)
add_code_block('''payload = {
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": user_message}],
    "temperature": 0.7,
    "max_tokens": 1024,
    "stream": True   # Web版启用流式输出
}''')

add_heading_styled('4.3 Streamlit Web交互界面', level=2)
add_para(
    'Web版本基于Streamlit框架构建，提供了美观、易用的聊天交互界面。Streamlit作为纯Python的'
    'Web应用框架，无需HTML/CSS/JavaScript前端开发经验，通过简单的Python API即可快速构建'
    '数据驱动的交互式Web应用。',
    indent=True
)
add_para('Web界面设计要点：', bold=True)
add_bullet('自定义CSS样式：仿微信聊天气泡式设计——用户消息为绿色气泡右对齐，机器人回复为白色气泡左对齐')
add_bullet('侧边栏配置面板：集成API Key输入框（密码掩码）、Temperature滑块、知识库状态显示、清空对话按钮')
add_bullet('Session State状态管理：利用st.session_state保存聊天记录、对话上下文和知识库数据，确保页面刷新不丢失')
add_bullet('st.cache_resource缓存：使用装饰器缓存知识库加载结果，避免每次交互都重新读取文件')
add_bullet('固定底部输入框：通过CSS将聊天输入框固定在页面底部，提升交互体验')

add_heading_styled('4.4 知识库动态扩充与导出', level=2)
add_para(
    'Web版本新增了知识库动态扩充功能，用户可通过侧边栏上传JSON或TXT格式的问答文件来扩充本地'
    '知识库。系统会自动解析文件内容、与已有知识库去重合并，并将更新后的数据持久化写入JSON文件。'
    '同时支持将当前对话记录导出为TXT文件、完整知识库导出为JSON文件，满足用户的数据管理需求。',
    indent=True
)
add_para('文件格式支持：', bold=True)
add_bullet('JSON格式：[{"question":"...","answer":"..."}, ...] 标准问答数组')
add_bullet('TXT格式：每行一条，使用"==="分隔问题和答案（例如：西湖门票多少钱===西湖免费入园）')

doc.add_page_break()

# ============================================================
# 第五章：项目成果展示
# ============================================================
add_heading_styled('五、项目成果展示', level=1)

add_para(
    '经过完整的开发与测试，本项目成功实现了以下成果：',
    indent=True
)

add_heading_styled('5.1 命令行版本（travel_bot.py）', level=3)
add_bullet('启动后显示欢迎界面，加载330+条本地知识库问答')
add_bullet('支持多轮连续对话，输入quit/exit/q退出，Ctrl+C安全中断')
add_bullet('本地知识库匹配成功时显示相似度百分比，匹配失败时自动调用DeepSeek API')
add_bullet('对话历史保留最近10轮，通过滑窗机制控制上下文长度')

add_heading_styled('5.2 Web版本（travel_web_bot.py）', level=3)
add_bullet('基于Streamlit的现代化Web聊天界面，仿微信气泡式UI设计')
add_bullet('侧边栏提供API Key配置、Temperature调节、知识库状态、清空对话等完整控制面板')
add_bullet('支持流式输出，回答逐字显示，交互体验流畅')
add_bullet('支持文件上传拓展知识库（JSON/TXT双格式），自动去重合并')
add_bullet('支持对话记录TXT导出和知识库JSON导出')
add_bullet('完善的异常处理，API错误时在界面内友好提示而非报错崩溃')

add_heading_styled('5.3 知识库建设（travel_qa.json）', level=3)
add_bullet('共计330+条高质量旅游问答对，覆盖五大核心场景')
add_bullet('景区预约类：50+条，涵盖预约流程、入园方式、取消政策、特殊人群优待等')
add_bullet('公交地铁类：50+条，涵盖乘车支付、实时查询、行李限制、首末班时间等')
add_bullet('高铁出行类：40+条，涵盖行李规定、安检要求、购票改签、乘车礼仪等')
add_bullet('酒店入住类：40+条，涵盖入住退房、押金发票、宠物政策、安全须知等')
add_bullet('门票优惠类：40+条，涵盖各类人群优惠政策、团购退改、联票套票等')

add_para(
    '项目工程结构清晰规范，代码注释详尽，变量命名语义化，异常处理覆盖全面，'
    '充分体现了良好的软件工程素养和编码规范。',
    indent=True
)

doc.add_page_break()

# ============================================================
# 第六章：课程学习总结与展望
# ============================================================
add_heading_styled('六、课程学习总结与展望', level=1)

add_heading_styled('6.1 学习心得', level=2)
add_para(
    '通过AI大模型课程的学习和本项目的开发实践，我获得了以下核心收获：',
    indent=True
)
add_bullet('深入理解了大模型API的调用机制：从HTTP请求构建、请求头设置、JSON数据解析到流式输出处理，掌握了完整的API集成技术栈')
add_bullet('掌握了检索增强生成（RAG）架构的设计思想：理解了"本地知识库检索 + 大模型生成"混合架构的优势——兼顾回答准确性和覆盖广度，同时有效控制API调用成本')
add_bullet('提升了全栈开发能力：从Python后端逻辑到Streamlit Web前端，从JSON数据处理到文件I/O操作，完整经历了一个AI应用的开发全流程')
add_bullet('强化了工程化思维：包括异常处理（覆盖6+种异常场景）、配置管理（集中配置API Key和参数）、对话历史管理（滑窗机制控制Token消耗）、代码注释规范等多个工程实践方面')
add_bullet('认识到提示词工程的重要性：通过Temperature参数调节和上下文消息构建，理解了如何控制大模型输出质量和风格')
add_bullet('体验到用户体验设计的重要性：从命令行到Web界面的迭代升级，从纯文本输出到气泡式聊天UI，理解了好的产品需要关注交互细节')

add_heading_styled('6.2 不足与改进方向', level=2)
add_para(
    '在项目开发过程中，我也认识到系统存在一些不足和可改进之处：',
    indent=True
)
add_bullet('向量化检索替代简单模糊匹配：当前使用difflib.SequenceMatcher进行字符级相似度计算，当问题表述方式差异较大时匹配效果不佳。可引入文本嵌入（Embedding）+ 向量数据库（如ChromaDB、FAISS）实现语义级相似度检索，大幅提升本地匹配的准确率和召回率')
add_bullet('多模态能力扩展：当前仅支持文本问答，未来可集成图片识别（如识别景区导览图、公交线路图）和语音交互功能，为用户提供更加便捷的服务体验')
add_bullet('用户认证与个性化：目前为单用户模式，可增加用户登录、历史记录云端存储、个性化偏好设置等功能')
add_bullet('部署上线：当前仅支持本地运行，可部署到云服务器（如阿里云、腾讯云）或使用Streamlit Cloud，实现公网访问')
add_bullet('多语言支持：可扩展英文、日文等多语种问答能力，服务国际游客群体')
add_bullet('实时数据接入：可接入景区、交通、酒店的实时API数据，提供动态的、有时效性的信息服务')

add_heading_styled('6.3 未来展望', level=2)
add_para(
    'AI大模型技术正处于爆发式发展阶段，其应用前景极其广阔。通过本课程的学习，我不仅掌握了'
    '大模型应用开发的核心技术，更重要的是建立了"AI + 行业场景"的思维方式——将AI能力与具体'
    '业务需求相结合，创造出真正有价值的应用。',
    indent=True
)
add_para(
    '未来，我计划继续深入学习和探索以下方向：Agent智能体开发（让AI具备自主规划、工具调用'
    '和环境交互的能力）、多模态大模型应用（融合文本、图像、语音的综合性AI应用）、以及大模型'
    '在垂直行业（教育、医疗、法律等）的深度应用。我相信，随着大模型技术的不断进步和成本的持续'
    '降低，AI将成为人人可用的基础设施，深刻改变我们的工作方式和生活方式。',
    indent=True
)

add_para('')
add_para('')

# 致谢
thanks_para = doc.add_paragraph()
thanks_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
thanks_run = thanks_para.add_run('感谢各位老师的指导与聆听！')
thanks_run.font.name = '楷体'
thanks_run._element.rPr.rFonts.set(qn('w:eastAsia'), '楷体')
thanks_run.font.size = Pt(16)
thanks_run.font.color.rgb = RGBColor(0, 51, 102)
thanks_run.bold = True

add_para('')
q_and_a = doc.add_paragraph()
q_and_a.alignment = WD_ALIGN_PARAGRAPH.CENTER
q_and_a_run = q_and_a.add_run('请各位老师批评指正')
q_and_a_run.font.name = '宋体'
q_and_a_run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
q_and_a_run.font.size = Pt(14)
q_and_a_run.font.color.rgb = RGBColor(120, 120, 120)

# ============================================================
# 保存文档
# ============================================================
doc.save(OUTPUT_PATH)
print(f"[SUCCESS] Word答辩稿已成功生成！")
print(f"[FILE] 文件路径：{OUTPUT_PATH}")
