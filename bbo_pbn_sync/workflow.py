#!/usr/bin/env python3
"""
BBO PBN → 飞书多维表格 完整工作流
一键完成: 下载 → 解析 → 同步
"""

import os
import sys
import json
import time
import argparse
from datetime import datetime
from typing import List, Dict, Tuple, Optional

from bbo_downloader import BBOPBNDownloader
from pbn_parser import PBNParser
from pbn_to_bitable import PBNBitableSync


class BBOToBitableWorkflow:
    """BBO PBN 到飞书多维表格的完整工作流"""
    
    def __init__(self, output_dir: str = "./pbn_files"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        self.downloader = BBOPBNDownloader(output_dir=output_dir)
        self.parser = PBNParser()
        self.syncer = None
    
    def run(self, event_id: str = None, date_range: Tuple[str, str] = None,
            app_token: str = None, table_id: str = None,
            personal_token: str = None, dry_run: bool = False) -> Dict:
        """
        执行完整工作流
        
        Args:
            event_id: 赛事ID (与date_range二选一)
            date_range: 日期范围元组 (start_date, end_date)
            app_token: 飞书多维表格App Token
            table_id: 飞书多维表格Table ID
            personal_token: 飞书个人访问令牌
            dry_run: 如果为True，只解析不上传
            
        Returns:
            工作流执行结果统计
        """
        result = {
            'started_at': datetime.now().isoformat(),
            'downloaded_files': [],
            'parsed_games': 0,
            'synced_records': 0,
            'errors': []
        }
        
        try:
            # 步骤 1: 下载PBN文件
            print("\n" + "="*60)
            print("步骤 1: 下载BBO PBN文件")
            print("="*60)
            
            if event_id:
                filepath = self.downloader.download_pbn(event_id)
                if filepath:
                    result['downloaded_files'].append(filepath)
            elif date_range:
                start_date, end_date = date_range
                files = self.downloader.download_date_range(start_date, end_date)
                result['downloaded_files'] = files
            else:
                raise ValueError("必须指定 event_id 或 date_range")
            
            if not result['downloaded_files']:
                print("\n✗ 未下载到任何PBN文件")
                result['errors'].append("No files downloaded")
                return result
            
            print(f"\n✓ 下载完成: {len(result['downloaded_files'])} 个文件")
            
            # 步骤 2: 解析PBN文件
            print("\n" + "="*60)
            print("步骤 2: 解析PBN文件")
            print("="*60)
            
            all_records = []
            
            for filepath in result['downloaded_files']:
                print(f"\n解析: {os.path.basename(filepath)}")
                try:
                    games = self.parser.parse_file(filepath)
                    records = self.parser.export_for_bitable()
                    
                    # 添加源文件信息
                    for record in records:
                        record['PBN源文件'] = os.path.basename(filepath)
                        record['导入时间'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    
                    all_records.extend(records)
                    print(f"  ✓ 提取 {len(records)} 条记录")
                except Exception as e:
                    error_msg = f"解析失败 {filepath}: {str(e)}"
                    print(f"  ✗ {error_msg}")
                    result['errors'].append(error_msg)
            
            result['parsed_games'] = len(all_records)
            print(f"\n✓ 解析完成: 共 {len(all_records)} 条记录")
            
            # 步骤 3: 同步到飞书多维表格
            if not dry_run and all_records:
                print("\n" + "="*60)
                print("步骤 3: 同步到飞书多维表格")
                print("="*60)
                
                if not app_token or not table_id:
                    print("✗ 未提供App Token或Table ID，跳过同步")
                else:
                    self.syncer = PBNBitableSync(
                        app_token=app_token,
                        table_id=table_id,
                        personal_token=personal_token
                    )
                    sync_result = self.syncer.sync_records(all_records)
                    result['synced_records'] = sync_result['success']
            elif dry_run:
                print("\n[干运行模式] 数据已解析但未上传")
                output_json = os.path.join(
                    self.output_dir,
                    f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                )
                self.parser.export_to_json(output_json)
                print(f"✓ 数据已保存到: {output_json}")
            
        except Exception as e:
            error_msg = f"工作流执行错误: {str(e)}"
            print(f"\n✗ {error_msg}")
            result['errors'].append(error_msg)
        
        result['completed_at'] = datetime.now().isoformat()
        return result


def main():
    parser = argparse.ArgumentParser(
        description='BBO PBN → 飞书多维表格 完整工作流'
    )
    
    parser.add_argument('--event', '-e', help='赛事ID')
    parser.add_argument('--start-date', '-s', help='开始日期 (YYYY-MM-DD)')
    parser.add_argument('--end-date', help='结束日期 (YYYY-MM-DD)')
    parser.add_argument('--output', '-o', default='./pbn_files', help='PBN文件保存目录')
    parser.add_argument('--app-token', '-a', help='多维表格 App Token')
    parser.add_argument('--table-id', '-t', help='多维表格 Table ID')
    parser.add_argument('--token', '-k', help='飞书个人访问令牌')
    parser.add_argument('--dry-run', '-d', action='store_true', help='干运行模式')
    
    args = parser.parse_args()
    
    date_range = None
    if args.start_date and args.end_date:
        date_range = (args.start_date, args.end_date)
    
    workflow = BBOToBitableWorkflow(output_dir=args.output)
    
    result = workflow.run(
        event_id=args.event,
        date_range=date_range,
        app_token=args.app_token,
        table_id=args.table_id,
        personal_token=args.token,
        dry_run=args.dry_run
    )
    
    print(f"\n完成: 下载 {len(result['downloaded_files'])} 文件, "
          f"解析 {result['parsed_games']} 记录, "
          f"同步 {result['synced_records']} 记录")


if __name__ == "__main__":
    main()
