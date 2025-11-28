"""LangChain Prompt 模板定义"""

from langchain.prompts import PromptTemplate

# 上下文摘要生成 Prompt
CONTEXT_SUMMARY_PROMPT = PromptTemplate(
    input_variables=["messages"],
    template="""请为以下对话生成简洁的摘要,突出关键信息和用户问题:

对话内容:
{messages}

摘要(请用中文,不超过200字):"""
)

# 会话快照摘要生成 Prompt
SNAPSHOT_SUMMARY_PROMPT = PromptTemplate(
    input_variables=["session_info", "messages", "intents"],
    template="""请为以下客服会话生成详细的摘要报告:

会话信息:
{session_info}

对话内容:
{messages}

识别的意图:
{intents}

请生成包含以下内容的摘要:
1. 用户主要问题
2. 对话关键点
3. 问题解决情况
4. 建议的后续行动

摘要(请用中文):"""
)

# 关键消息提取 Prompt
KEY_MESSAGE_EXTRACTION_PROMPT = PromptTemplate(
    input_variables=["messages"],
    template="""从以下对话中提取最关键的3-5条消息:

对话内容:
{messages}

请列出关键消息的序号(用逗号分隔):"""
)
