import streamlit as st
import json
import os
import plotly.express as px
from backend import search_files, EverythingConnectionError


# 初始化Session State
def init_session_state():
    if 'smart_folders' not in st.session_state:
        st.session_state.smart_folders = {
            "All Videos": {
                "search_text": "",
                "kind": "Video",
                "time": "Any",
                "size": "Any"
            },
            "Large Files": {
                "search_text": "",
                "kind": "All",
                "time": "Any",
                "size": ">1GB"
            }
        }
    
    if 'search_text' not in st.session_state:
        st.session_state.search_text = ""
    
    if 'kind' not in st.session_state:
        st.session_state.kind = "All"
    
    if 'time' not in st.session_state:
        st.session_state.time = "Any"
    
    if 'size' not in st.session_state:
        st.session_state.size = "Any"


# 构建Everything查询字符串
def build_query():
    query_parts = []
    
    # 添加基础搜索文本
    if st.session_state.search_text:
        query_parts.append(st.session_state.search_text)
    
    # 映射Kind到Everything语法
    kind_map = {
        "All": "",
        "Video": "ext:mp4;mov;avi;mkv;wmv;flv",
        "Image": "ext:jpg;jpeg;png;gif;bmp;svg",
        "Audio": "ext:mp3;wav;flac;m4a;aac;ogg",
        "Document": "ext:pdf;doc;docx;xls;xlsx;ppt;pptx;txt;rtf",
        "Archive": "ext:zip;rar;7z;tar;gz",
        "Folder": "folder:"
    }
    kind_query = kind_map.get(st.session_state.kind, "")
    if kind_query:
        query_parts.append(kind_query)
    
    # 映射Time到Everything语法
    time_map = {
        "Any": "",
        "Today": "dm:today",
        "This Week": "dm:thisweek",
        "This Month": "dm:thismonth",
        "This Year": "dm:thisyear"
    }
    time_query = time_map.get(st.session_state.time, "")
    if time_query:
        query_parts.append(time_query)
    
    # 映射Size到Everything语法
    size_map = {
        "Any": "",
        ">10MB": "size:>10mb",
        ">100MB": "size:>100mb",
        ">1GB": "size:>1gb"
    }
    size_query = size_map.get(st.session_state.size, "")
    if size_query:
        query_parts.append(size_query)
    
    # 拼接所有查询部分
    return " ".join(query_parts).strip()


# 加载智能文件夹规则
def load_smart_folder(name):
    if name in st.session_state.smart_folders:
        folder = st.session_state.smart_folders[name]
        st.session_state.search_text = folder["search_text"]
        st.session_state.kind = folder["kind"]
        st.session_state.time = folder["time"]
        st.session_state.size = folder["size"]


# 保存智能文件夹规则
def save_smart_folder(name):
    st.session_state.smart_folders[name] = {
        "search_text": st.session_state.search_text,
        "kind": st.session_state.kind,
        "time": st.session_state.time,
        "size": st.session_state.size
    }


# 生成智能摘要
def generate_smart_summary(df):
    """根据DataFrame生成智能摘要"""
    if df.empty:
        return "未找到匹配的文件。"
    
    n_files = len(df)
    summary = [f"共找到 {n_files} 个文件。"]
    
    # 找到最大文件
    if not df['size'].isna().all():
        max_size_idx = df['size'].idxmax()
        max_file = df.loc[max_size_idx]
        summary.append(f"占用空间最大的是 {max_file['name']} ({max_file['size']} MB)。")
    
    # 找到主要文件类型
    if not df['extension'].isna().all():
        top_ext = df['extension'].value_counts().idxmax()
        summary.append(f"主要文件类型是 {top_ext}。")
    
    # 文件较多提示
    if n_files > 1000:
        summary.append("⚠️ 文件较多，建议增加过滤条件。")
    
    return " ".join(summary)


# 主应用函数
def main():
    init_session_state()
    
    st.set_page_config(
        page_title="MagicFinder",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("MagicFinder - 智能文件搜索")
    
    # 侧边栏 - 智能文件夹库
    with st.sidebar:
        st.header("智能文件夹库")
        
        # 显示智能文件夹列表
        for folder_name in st.session_state.smart_folders:
            if st.button(folder_name, use_container_width=True):
                load_smart_folder(folder_name)
        
        st.divider()
        
        # 保存新的智能文件夹
        st.header("保存当前规则")
        new_folder_name = st.text_input("智能文件夹名称")
        if st.button("保存", use_container_width=True):
            if new_folder_name:
                save_smart_folder(new_folder_name)
                st.success(f"智能文件夹 '{new_folder_name}' 已保存！")
            else:
                st.error("请输入智能文件夹名称")
    
    # 主区域 - 规则构建器
    st.header("规则构建器")
    
    # 搜索框
    st.session_state.search_text = st.text_input("搜索关键词", value=st.session_state.search_text)
    
    # 过滤器列
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.session_state.kind = st.selectbox(
            "类型",
            options=["All", "Video", "Image", "Audio", "Document", "Archive", "Folder"],
            index=["All", "Video", "Image", "Audio", "Document", "Archive", "Folder"].index(st.session_state.kind)
        )
    
    with col2:
        st.session_state.time = st.selectbox(
            "修改时间",
            options=["Any", "Today", "This Week", "This Month", "This Year"],
            index=["Any", "Today", "This Week", "This Month", "This Year"].index(st.session_state.time)
        )
    
    with col3:
        st.session_state.size = st.selectbox(
            "文件大小",
            options=["Any", ">10MB", ">100MB", ">1GB"],
            index=["Any", ">10MB", ">100MB", ">1GB"].index(st.session_state.size)
        )
    
    # 搜索按钮
    if st.button("搜索"):
        query = build_query()
        st.write(f"构建的查询: {query}")
        
        try:
            # 调用后端搜索
            df = search_files(query)
            
            # 显示结果
            st.header("搜索结果")
            
            # Smart Summary: 替换原来的"找到x个文件"显示
            with st.chat_message("assistant"):
                summary = generate_smart_summary(df)
                st.write(summary)
            
            # 如果有搜索结果，显示可视化图表
            if not df.empty:
                # Dashboard Visualization
                st.subheader("文件统计")
                
                # 创建两列布局用于图表
                col1, col2 = st.columns(2)
                
                # Chart 1: 文件类型分布饼图
                with col1:
                    st.write("📁 文件类型分布")
                    # 统计各扩展名的文件数量
                    extension_counts = df['extension'].value_counts().reset_index()
                    extension_counts.columns = ['extension', 'count']
                    
                    # 绘制饼图
                    fig1 = px.pie(
                        extension_counts,
                        names='extension',
                        values='count',
                        title='文件类型分布',
                        hole=0.3
                    )
                    fig1.update_layout(margin=dict(t=30, b=0, l=0, r=0))
                    st.plotly_chart(fig1, use_container_width=True)
                
                # Chart 2: Top 10 占用空间最大的文件夹柱状图
                with col2:
                    st.write("📊 文件夹占用空间 (Top 10)")
                    # 按父文件夹分组，计算总大小
                    folder_size = df.groupby('parent_folder')['size'].sum().reset_index()
                    folder_size = folder_size.sort_values(by='size', ascending=False).head(10)
                    
                    # 绘制柱状图
                    fig2 = px.bar(
                        folder_size,
                        x='parent_folder',
                        y='size',
                        title='Top 10 文件夹占用空间',
                        labels={'size': '总大小 (MB)', 'parent_folder': '文件夹名称'}
                    )
                    fig2.update_layout(margin=dict(t=30, b=0, l=0, r=0))
                    fig2.update_xaxes(tickangle=45)
                    st.plotly_chart(fig2, use_container_width=True)
                
                st.divider()
                
                # File Actions: 打开文件功能
                st.subheader("文件列表")
                
                # 添加复选框列
                df['select'] = False
                
                # 使用data_editor显示数据并允许选择
                edited_df = st.data_editor(
                    df,
                    column_config={
                        'select': st.column_config.CheckboxColumn(
                            "选择",
                            help="选择要打开的文件",
                            default=False,
                        ),
                        'name': st.column_config.TextColumn("文件名", width="medium"),
                        'path': st.column_config.TextColumn("完整路径", width="wide"),
                        'size': st.column_config.NumberColumn("大小 (MB)", format="%.2f"),
                        'date_modified': st.column_config.TextColumn("修改时间"),
                        'extension': st.column_config.TextColumn("文件类型"),
                        'parent_folder': st.column_config.TextColumn("父文件夹")
                    },
                    use_container_width=True,
                    hide_index=True,
                    disabled=[col for col in df.columns if col != 'select']
                )
                
                # 打开选中文件按钮
                selected_files = edited_df[edited_df['select'] == True]['path'].tolist()
                if st.button("打开选中文件"):
                    if selected_files:
                        for file_path in selected_files:
                            try:
                                os.startfile(file_path)  # Windows Only
                                st.success(f"已打开文件: {file_path}")
                            except Exception as e:
                                st.error(f"无法打开文件 {file_path}: {str(e)}")
                    else:
                        st.warning("请先选择要打开的文件")
                
                # Interactive Preview: 文件选择下拉框
                st.subheader("文件预览")
                if not df.empty:
                    # 为每个文件生成唯一标识（如果文件名重复，使用索引+文件名）
                    file_options = [f"{i}: {row['name']}" for i, row in df.iterrows()]
                    selected_file_option = st.selectbox("选择要预览的文件:", file_options)
                    
                    if selected_file_option:
                        # 解析选中的文件索引
                        selected_idx = int(selected_file_option.split(":")[0])
                        selected_file = df.loc[selected_idx]
                        selected_path = selected_file['path']
                        selected_ext = selected_file['extension'].lower()
                        
                        # 在侧边栏底部添加预览区域
                        with st.sidebar:
                            st.divider()
                            st.header("文件预览")
                            
                            # 处理不同类型的文件
                            if selected_ext in ['jpg', 'png', 'jpeg', 'webp']:
                                # 图片预览
                                st.image(selected_path, caption=selected_file['name'])
                            elif selected_ext in ['py', 'txt', 'md', 'json', 'log']:
                                # 代码/文本预览
                                try:
                                    with open(selected_path, 'r', encoding='utf-8') as f:
                                        content = f.read(1000)
                                        st.code(content, language=selected_ext)
                                        if len(content) >= 1000:
                                            st.caption("仅显示前1000个字符")
                                except UnicodeDecodeError:
                                    # 尝试使用其他编码
                                    try:
                                        with open(selected_path, 'r', encoding='gbk') as f:
                                            content = f.read(1000)
                                            st.code(content, language=selected_ext)
                                            if len(content) >= 1000:
                                                st.caption("仅显示前1000个字符")
                                    except Exception as e:
                                        st.error(f"无法读取文件内容: {str(e)}")
                                except Exception as e:
                                    st.error(f"无法读取文件: {str(e)}")
                            else:
                                # 其他类型，显示详细信息卡片
                                st.write(f"**文件名:** {selected_file['name']}")
                                st.write(f"**大小:** {selected_file['size']} MB")
                                st.write(f"**修改时间:** {selected_file['date_modified']}")
                                st.write(f"**路径:** {selected_path}")
                                st.write(f"**文件类型:** {selected_ext}")
            else:
                st.info("未找到匹配的文件")
        except EverythingConnectionError as e:
            st.error(e)
        except Exception as e:
            st.error(f"搜索失败: {str(e)}")


if __name__ == "__main__":
    main()
