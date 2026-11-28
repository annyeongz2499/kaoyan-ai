import streamlit as st
import pandas as pd
import requests
import json

# ================= 配置区 =================
# 记得把这里的 API_KEY 换成你自己的（比如智谱或DeepSeek的）
API_KEY = st.secrets["API_KEY"]
API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"  # 这里以智谱为例
MODEL_NAME = "glm-5.3-flash"

# 设置网页的标题和图标
st.set_page_config(page_title="考研AI助手", page_icon="🎓", layout="centered")

st.title("🎓 考研院校专业 AI 分析助手")
st.markdown("---")


# ================= 数据读取与展示 =================
# 使用缓存，这样每次选择下拉菜单时不需要重新读数据，加载飞快
@st.cache_data
def load_data():
    # 注意：如果你的 csv 有中文乱码，请加上 encoding='utf-8-sig'
    try:
        df = pd.read_csv('koayandata.csv', encoding='utf-8-sig')
        return df
    except FileNotFoundError:
        return None


df = load_data()

if df is None:
    st.error("❌ 找不到 kanyandata.csv文件，请检查它和代码是否在同一个文件夹！")
else:
    # 第一列：学校选择
    school_list = df['学校'].unique().tolist()
    xxname = st.selectbox("1️⃣ 请选择您的目标院校：", school_list)

    if xxname:
        # 根据选中的学校，过滤出对应的专业
        school_data = df[df['学校'] == xxname]
        zhuanye_list = school_data['专业'].unique().tolist()

        # 第二列：专业选择
        zyname = st.selectbox("2️⃣ 请选择您想报考的专业：", zhuanye_list)

        if zyname:
            # 计算平均分
            zhuanye_data = school_data[school_data['专业'] == zyname]
            pingjunfen = zhuanye_data['总分'].mean()

            # 页面展示分数
            st.info(f"📊 **数据参考：** {xxname} 的 {zyname} 专业，历年录取平均分为 **{pingjunfen:.1f} 分**。")

            # 第三列：输入预估分数
            fenshu = st.number_input("3️⃣ 请输入您的预估分数（总分）：", min_value=0, max_value=500, value=350)

            # 生成 AI 分析按钮
            if st.button("🚀 呼叫 AI 专家进行深度分析", type="primary"):
                if API_KEY == "你的真实API密钥填在这里":
                    st.warning("⚠️ 请先在代码里填写你自己的 API_KEY，才能使用 AI 分析功能！")
                else:
                    with st.spinner("AI 专家正在分析数据，请稍候..."):
                        # 构建提示词
                        prompt = f"""
                        你是一位资深的考研咨询专家。学生情况如下：
                        - 目标院校：{xxname}
                        - 目标专业：{zyname}
                        - 该专业历年录取平均分：{pingjunfen:.1f}分
                        - 学生预估分数：{fenshu}分

                        请提供一份考研分析报告，包含：
                        1. 录取概率评估（冲刺/稳妥/危险）。
                        2. 针对该学生接下来的复习备考建议。
                        3. 简短鼓励的话。
                        要求：条理清晰，字数在300字左右，适合在网页上阅读。
                        """

                        # 调用大模型接口
                        headers = {
                            "Authorization": f"Bearer {API_KEY}",
                            "Content-Type": "application/json"
                        }
                        data = {
                            "model": MODEL_NAME,
                            "messages": [{"role": "user", "content": prompt}],
                            "temperature": 0.7
                        }

                        try:
                            response = requests.post(API_URL, headers=headers, json=data)
                            response.raise_for_status()
                            result = response.json()
                            ai_report = result['choices'][0]['message']['content']

                            # 成功获取结果后的展示
                            st.success("✅ 分析完成！")
                            st.markdown("### 🤖 AI 专家建议")

                            # 把 AI 的回复放在一个好看的框里
                            st.info(ai_report)

                            # 还可以加个保存按钮，允许用户下载
                            st.download_button(
                                label="📥 下载本次分析报告 (TXT)",
                                data=ai_report,
                                file_name=f"{xxname}_{zyname}_分析报告.txt",
                                mime="text/plain"
                            )

                        except Exception as e:
                            st.error(f"AI 分析请求失败，请检查您的网络或 API Key。错误信息: {e}")
