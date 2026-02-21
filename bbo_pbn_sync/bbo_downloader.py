#!/usr/bin/env python3
"""
BBO VuGraph PBN 下载器
用于从BBO下载大型锦标赛的PBN文件
"""

import requests
import os
import re
import time
from datetime import datetime, timedelta
from typing import List, Optional

class BBOPBNDownloader:
    """BBO PBN文件下载器"""
    
    BASE_URL = "http://www.bridgebase.com"
    
    # 已知的BBO VuGraph PBN URL模式
    URL_PATTERNS = [
        "{base}/tools/vugraph_linf.php?id={event_id}",
        "{base}/tools/vugraph/view.php?event={event_id}&format=pbn",
        "{base}/tools/vugraph/view.php?event={event_id}&round={round}&format=pbn",
    ]
    
    def __init__(self, output_dir: str = "./pbn_files"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
    
    def download_pbn(self, event_id: str, round_num: Optional[int] = None, 
                     output_name: Optional[str] = None) -> Optional[str]:
        """
        下载指定赛事的PBN文件
        
        Args:
            event_id: 赛事ID或日期 (如 "2024-01-15" 或 "nabc24spring")
            round_num: 轮次号（可选）
            output_name: 输出文件名（可选，默认自动生成）
            
        Returns:
            下载成功的文件路径，失败返回None
        """
        urls_to_try = []
        
        # 构建可能有效的URL列表
        for pattern in self.URL_PATTERNS:
            if '{round}' in pattern and round_num is None:
                continue
            url = pattern.format(
                base=self.BASE_URL,
                event_id=event_id,
                round=round_num if round_num else ''
            )
            urls_to_try.append(url)
        
        # 尝试每个URL
        for url in urls_to_try:
            try:
                print(f"尝试下载: {url}")
                response = self.session.get(url, timeout=30, allow_redirects=True)
                
                if response.status_code == 200:
                    content = response.text
                    
                    # 验证是否为有效的PBN内容
                    if self._is_valid_pbn(content):
                        if not output_name:
                            if round_num:
                                output_name = f"{event_id}_r{round_num}.pbn"
                            else:
                                output_name = f"{event_id}.pbn"
                        
                        # 清理文件名
                        output_name = self._sanitize_filename(output_name)
                        filepath = os.path.join(self.output_dir, output_name)
                        
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(content)
                        
                        print(f"✓ 成功下载: {output_name} ({len(content)} 字符)")
                        return filepath
                    else:
                        print(f"  内容不是有效的PBN格式")
                else:
                    print(f"  HTTP {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                print(f"  请求错误: {e}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 添加延迟避免请求过快
            time.sleep(1)
        
        print(f"✗ 无法下载赛事 {event_id} 的PBN文件")
        return None
    
    def _is_valid_pbn(self, content: str) -> bool:
        """验证内容是否为有效的PBN格式"""
        if not content or len(content) < 100:
            return False
        
        # PBN文件应该包含这些关键标签
        required_indicators = ['[', ']']
        pbn_tags = ['Event', 'Site', 'Date', 'Board', 'West', 'North', 'East', 'South', 'Deal']
        
        # 检查基本格式
        has_brackets = all(tag in content for tag in required_indicators)
        
        # 检查是否包含PBN标签
        has_pbn_tags = any(f"[{tag}" in content for tag in pbn_tags)
        
        # 检查是否不是错误页面
        error_indicators = ['404', 'Not Found', 'Error', '错误', 'could not be found']
        is_error_page = any(err in content for err in error_indicators)
        
        return has_brackets and has_pbn_tags and not is_error_page
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名，移除非法字符"""
        # 移除或替换非法字符
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def download_with_rounds(self, event_id: str, start_round: int = 1, 
                             end_round: int = 10) -> List[str]:
        """
        下载指定赛事的多轮PBN文件
        
        Args:
            event_id: 赛事ID
            start_round: 起始轮次
            end_round: 结束轮次
            
        Returns:
            下载成功的文件路径列表
        """
        downloaded = []
        
        for round_num in range(start_round, end_round + 1):
            filepath = self.download_pbn(event_id, round_num)
            if filepath:
                downloaded.append(filepath)
            else:
                # 如果某一轮下载失败，可能赛事已经结束
                print(f"轮次 {round_num} 下载失败，停止下载")
                break
            
            # 轮次间添加延迟
            time.sleep(2)
        
        return downloaded
    
    def download_date_range(self, start_date: str, end_date: str) -> List[str]:
        """
        下载指定日期范围内的PBN文件
        
        Args:
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            
        Returns:
            下载成功的文件路径列表
        """
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            print("日期格式错误，请使用 YYYY-MM-DD 格式")
            return []
        
        downloaded = []
        current = start
        
        while current <= end:
            date_str = current.strftime("%Y-%m-%d")
            filepath = self.download_pbn(date_str)
            if filepath:
                downloaded.append(filepath)
            
            current += timedelta(days=1)
            time.sleep(1)  # 日期间延迟
        
        return downloaded
    
    def list_sample_events(self) -> List[str]:
        """返回一些已知的BBO大型锦标赛示例ID"""
        return [
            # NABC赛事示例 (需要根据实际日期调整)
            "nabc24spring",      # 2024年春季NABC
            "nabc24summer",      # 2024年夏季NABC
            "nabc24fall",        # 2024年秋季NABC
            # 世界锦标赛示例
            "bermuda2023",       # 2023年百慕大杯
            "venice2022",        # 2022年威尼斯杯
            # 其他重要赛事
            "spingold2024",      # Spingold锦标赛
            "vanderbilt2024",    # Vanderbilt锦标赛
        ]


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='从BBO下载VuGraph PBN文件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 下载特定赛事
  python bbo_downloader.py --event "nabc24spring"
  
  # 下载多轮次
  python bbo_downloader.py --event "spingold2024" --rounds 1-8
  
  # 下载日期范围
  python bbo_downloader.py --date-range 2024-01-01 2024-01-31
  
  # 指定输出目录
  python bbo_downloader.py --event "test" --output ./my_pbn_files
        """
    )
    
    parser.add_argument('--event', '-e', help='赛事ID')
    parser.add_argument('--rounds', '-r', help='轮次范围 (如: 1-8)')
    parser.add_argument('--date-range', '-d', nargs=2, metavar=('START', 'END'),
                       help='日期范围 (YYYY-MM-DD YYYY-MM-DD)')
    parser.add_argument('--output', '-o', default='./pbn_files',
                       help='输出目录 (默认: ./pbn_files)')
    parser.add_argument('--list-examples', action='store_true',
                       help='列出示例赛事ID')
    
    args = parser.parse_args()
    
    downloader = BBOPBNDownloader(output_dir=args.output)
    
    if args.list_examples:
        print("示例BBO赛事ID:")
        for event in downloader.list_sample_events():
            print(f"  - {event}")
        return
    
    if args.event:
        if args.rounds:
            try:
                start, end = map(int, args.rounds.split('-'))
                files = downloader.download_with_rounds(args.event, start, end)
                print(f"\n共下载 {len(files)} 个文件")
            except ValueError:
                print("轮次范围格式错误，请使用如: 1-8")
        else:
            filepath = downloader.download_pbn(args.event)
            if filepath:
                print(f"\n下载成功: {filepath}")
    
    elif args.date_range:
        start_date, end_date = args.date_range
        files = downloader.download_date_range(start_date, end_date)
        print(f"\n共下载 {len(files)} 个文件")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
