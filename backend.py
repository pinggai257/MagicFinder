import requests
import pandas as pd
import os
from datetime import datetime


class EverythingConnectionError(Exception):
    pass


def search_files(query, limit=1000):
    """
    使用Everything HTTP API搜索文件并返回Pandas DataFrame
    
    Args:
        query: Everything搜索语法字符串，例如 "ext:jpg size:>1mb"
        limit: 返回结果的最大数量，默认1000
    
    Returns:
        pandas.DataFrame: 包含搜索结果的DataFrame，列包括name, path, size, date_modified, extension, parent_folder
    
    Raises:
        EverythingConnectionError: 当无法连接到Everything HTTP服务器时抛出
    """
    base_url = "http://localhost:80"
    params = {
        "search": query,
        "limit": limit,
        "json": 1,
        "path_column": 1,           # 必须加：给我路径
        "size_column": 1,           # 必须加：给我大小
        "date_modified_column": 1   # 必须加：给我时间
    }
    
    try:
        # 发送GET请求到Everything HTTP API，禁用代理以避免localhost请求被转发
        response = requests.get(
            base_url, 
            params=params, 
            timeout=5,
            proxies={"http": None, "https": None}  # 强制不走代理
        )
        response.raise_for_status()  # 抛出HTTP错误
        
        # 打印响应内容，方便排错
        print(f"Everything API响应内容: {response.text}")
        
        data = response.json()
    except requests.exceptions.ConnectionError as e:
        # 捕获连接拒绝错误
        if "Connection refused" in str(e) or isinstance(e, ConnectionRefusedError):
            raise EverythingConnectionError("请确保 Everything 已运行且开启 HTTP 服务器")
        raise
    except requests.exceptions.RequestException as e:
        # 捕获其他请求错误
        raise RuntimeError(f"请求Everything API失败: {str(e)}") from e
    
    # 处理搜索结果
    results = []
    for item in data.get("results", []):
        # 提取字段
        filename = item.get("name", "")
        parent_path = item.get("path", "")
        
        # --- 修改开始：手动拼接完整路径 ---
        if parent_path and filename:
            fullname = os.path.join(parent_path, filename)
        else:
            fullname = filename
        # --- 修改结束 ---
        
        # 计算所需字段
        size_str = item.get("size", "0")  # 获取字符串格式的大小
        try:
            size_bytes = int(size_str)  # 转换为整数
        except (ValueError, TypeError):
            size_bytes = 0  # 转换失败时默认为0
        size_mb = round(size_bytes / (1024 * 1024), 2)  # 转换为MB，保留2位小数
        
        # 处理修改时间
        date_modified = item.get("date_modified")
        formatted_date = ""
        if date_modified:
            try:
                # 尝试将Windows文件时间转换为datetime
                # Windows文件时间：100纳秒间隔，从1601-01-01开始
                windows_epoch = 116444736000000000  # 1601到1970的秒数 * 1e7
                # 先将date_modified转换为整数
                date_modified_int = int(date_modified)
                unix_ts = (date_modified_int - windows_epoch) / 1e7  # 转换为Unix时间戳
                dt = datetime.fromtimestamp(unix_ts)
                formatted_date = dt.strftime("%Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                # 尝试使用pandas解析其他格式
                try:
                    dt = pd.to_datetime(date_modified)
                    formatted_date = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    formatted_date = ""
        
        # 获取文件扩展名（小写）
        _, ext = os.path.splitext(filename)
        extension = ext.lower().lstrip(".")  # 移除点并转为小写
        
        # 获取父文件夹名称
        parent_folder = os.path.basename(parent_path) if parent_path else ""
        
        results.append({
            "name": filename,
            "path": fullname,
            "size": size_mb,
            "date_modified": formatted_date,
            "extension": extension,
            "parent_folder": parent_folder
        })
    
    # 创建并返回DataFrame
    return pd.DataFrame(results)
