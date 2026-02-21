# BBO 锦标赛 PBN 下载与飞书多维表格同步方案

## 1. BBO PBN 文件获取方式

### 1.1 BBO VuGraph 存档
BBO的大型锦标赛（如NABC、世界冠军赛等）通过VuGraph直播，赛后提供PBN文件下载。

**典型的PBN文件URL格式：**
```
http://www.bridgebase.com/tools/vugraph_linf.php?id=YYYY-MM-DD
```

或

```
http://www.bridgebase.com/tools/vugraph/view.php?event=EVENT_NAME&round=ROUND_NUM
```

### 1.2 手动下载方式
1. 访问 BBO 的 VuGraph 存档页面
2. 选择具体的锦标赛和轮次
3. 点击下载 PBN 文件

### 1.3 自动化下载脚本

```python
#!/usr/bin/env python3
"""
BBO VuGraph PBN 下载器
用于批量下载BBO大型锦标赛的PBN文件
"""

import requests
import os
import re
from datetime import datetime, timedelta
from urllib.parse import urljoin

class BBOPBNDownloader:
    BASE_URL = "http://www.bridgebase.com"
    
    def __init__(self, output_dir="./pbn_files"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_vugraph_events(self):
        """获取可用的VuGraph赛事列表"""
        url = f"{self.BASE_URL}/tools/vugraph/"
        try:
            response = self.session.get(url, timeout=30)
            if response.status_code == 200:
                # 解析HTML获取赛事列表
                return self._parse_events(response.text)
            else:
                print(f"获取赛事列表失败: HTTP {response.status_code}")
                return []
        except Exception as e:
            print(f"获取赛事列表出错: {e}")
            return []
    
    def _parse_events(self, html):
        """解析HTML提取赛事信息"""
        events = []
        # 这里需要根据实际HTML结构解析
        # 示例：提取赛事名称、日期、PBN链接
        return events
    
    def download_pbn(self, event_id, round_num=None, output_name=None):
        """
        下载指定赛事的PBN文件
        
        Args:
            event_id: 赛事ID
            round_num: 轮次号（可选）
            output_name: 输出文件名（可选）
        """
        if round_num:
            url = f"{self.BASE_URL}/tools/vugraph/view.php?event={event_id}&round={round_num}&format=pbn"
        else:
            url = f"{self.BASE_URL}/tools/vugraph_linf.php?id={event_id}"
        
        try:
            response = self.session.get(url, timeout=30)
            if response.status_code == 200:
                # 检测是否为PBN内容
                content = response.text
                if 'EVENT' in content or 'Deal' in content:
                    if not output_name:
                        output_name = f"{event_id}_round{round_num}.pbn" if round_num else f"{event_id}.pbn"
                    
                    filepath = os.path.join(self.output_dir, output_name)
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"✓ 已下载: {output_name}")
                    return filepath
                else:
                    print(f"✗ 内容不是有效的PBN格式: {url}")
                    return None
            else:
                print(f"✗ 下载失败 HTTP {response.status_code}: {url}")
                return None
        except Exception as e:
            print(f"✗ 下载出错: {e}")
            return None
    
    def download_date_range(self, start_date, end_date):
        """
        下载指定日期范围内的所有PBN文件
        
        Args:
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
        """
        current = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        downloaded = []
        while current <= end:
            date_str = current.strftime("%Y-%m-%d")
            filepath = self.download_pbn(date_str, output_name=f"{date_str}.pbn")
            if filepath:
                downloaded.append(filepath)
            current += timedelta(days=1)
        
        return downloaded


if __name__ == "__main__":
    downloader = BBOPBNDownloader()
    
    # 示例：下载特定赛事
    # downloader.download_pbn("2024-01-15", round_num=1)
    
    # 示例：下载日期范围
    # downloader.download_date_range("2024-01-01", "2024-01-07")
    
    print("BBO PBN下载器已就绪")
```

## 2. PBN 文件解析

```python
#!/usr/bin/env python3
"""
PBN 文件解析器
将PBN格式的桥牌数据解析为结构化数据
"""

import re
import json
from datetime import datetime
from typing import List, Dict, Optional

class PBNParser:
    """PBN (Portable Bridge Notation) 文件解析器"""
    
    # PBN标签正则表达式
    TAG_PATTERN = re.compile(r'\[([^"]+)\s+"([^"]*)"\]')
    
    # 牌张映射
    SUIT_SYMBOLS = {'S': '♠', 'H': '♥', 'D': '♦', 'C': '♣'}
    
    def __init__(self):
        self.games = []
    
    def parse_file(self, filepath: str) -> List[Dict]:
        """解析单个PBN文件"""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        return self.parse_content(content)
    
    def parse_content(self, content: str) -> List[Dict]:
        """解析PBN内容字符串"""
        games = []
        
        # 分割多个牌局（以事件标签为分隔）
        # 首先找到所有标签位置
        game_blocks = self._split_games(content)
        
        for block in game_blocks:
            game = self._parse_game_block(block)
            if game:
                games.append(game)
        
        self.games.extend(games)
        return games
    
    def _split_games(self, content: str) -> List[str]:
        """将PBN内容分割成单独的牌局块"""
        # 简单的分割策略：查找每个 [Event 标签
        lines = content.split('\n')
        blocks = []
        current_block = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 如果遇到新的Event标签且当前块已有内容，保存当前块
            if line.startswith('[Event ') and current_block:
                blocks.append('\n'.join(current_block))
                current_block = [line]
            else:
                current_block.append(line)
        
        # 添加最后一个块
        if current_block:
            blocks.append('\n'.join(current_block))
        
        return blocks if blocks else [content]
    
    def _parse_game_block(self, block: str) -> Optional[Dict]:
        """解析单个牌局块"""
        game = {
            'event': '',
            'site': '',
            'date': '',
            'round': '',
            'board': '',
            'west': '',
            'north': '',
            'east': '',
            'south': '',
            'dealer': '',
            'vulnerable': '',
            'deal': '',
            'scoring': '',
            'declarer': '',
            'contract': '',
            'result': '',
            'score': '',
            'auction': [],
            'play': [],
            'notes': []
        }
        
        lines = block.split('\n')
        in_auction = False
        in_play = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 解析标签
            tag_match = self.TAG_PATTERN.match(line)
            if tag_match:
                in_auction = False
                in_play = False
                tag_name = tag_match.group(1).strip()
                tag_value = tag_match.group(2)
                
                # 映射标签到字段
                tag_lower = tag_name.lower()
                if tag_lower in game:
                    game[tag_lower] = tag_value
                
                # 检测叫牌开始
                if tag_name == 'Auction':
                    in_auction = True
                
                continue
            
            # 解析叫牌
            if in_auction and not line.startswith('['):
                if line.startswith('*'):
                    in_auction = False
                else:
                    game['auction'].append(line)
                continue
            
            # 解析打牌
            if line and not line.startswith('[') and not in_auction:
                # 可能是打牌记录
                if any(c in line for c in 'SHDC'):
                    game['play'].append(line)
        
        # 只返回有实质内容的牌局
        if game['event'] or game['deal']:
            return game
        return None
    
    def parse_deal(self, deal_str: str) -> Dict[str, List[str]]:
        """
        解析发牌字符串
        格式: N:AKQJ... (北家的牌，然后是东、南、西)
        """
        hands = {'N': [], 'E': [], 'S': [], 'W': []}
        
        if not deal_str or ':' not in deal_str:
            return hands
        
        dealer, cards = deal_str.split(':', 1)
        suits = cards.split('.')
        
        # 解析每家13张牌
        # 格式是：北家四门花色.东家门花色.南家四门花色.西家四门花色
        if len(suits) >= 4:
            # 简化的解析逻辑
            pass
        
        return hands
    
    def get_summary(self) -> Dict:
        """获取解析摘要"""
        return {
            'total_games': len(self.games),
            'events': list(set(g.get('event', '') for g in self.games)),
            'dates': list(set(g.get('date', '') for g in self.games if g.get('date'))),
            'players': self._extract_all_players()
        }
    
    def _extract_all_players(self) -> List[str]:
        """提取所有玩家名称"""
        players = set()
        for game in self.games:
            for seat in ['west', 'north', 'east', 'south']:
                name = game.get(seat, '')
                if name:
                    players.add(name)
        return sorted(list(players))
    
    def export_to_json(self, filepath: str):
        """导出为JSON格式"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.games, f, ensure_ascii=False, indent=2)
    
    def export_records_for_bitable(self) -> List[Dict]:
        """
        导出为适合飞书多维表格的记录格式
        """
        records = []
        for game in self.games:
            record = {
                '赛事名称': game.get('event', ''),
                '比赛地点': game.get('site', ''),
                '比赛日期': game.get('date', ''),
                '轮次': game.get('round', ''),
                '牌号': game.get('board', ''),
                '发牌人': game.get('dealer', ''),
                '局况': self._translate_vulnerable(game.get('vulnerable', '')),
                '西家': game.get('west', ''),
                '北家': game.get('north', ''),
                '东家': game.get('east', ''),
                '南家': game.get('south', ''),
                '定约': game.get('contract', ''),
                '庄家': game.get('declarer', ''),
                '结果': game.get('result', ''),
                '得分': game.get('score', ''),
                '牌谱数据': game.get('deal', ''),
                '叫牌过程': '\n'.join(game.get('auction', [])),
                '打牌过程': '\n'.join(game.get('play', []))
            }
            records.append(record)
        return records
    
    def _translate_vulnerable(self, vul: str) -> str:
        """翻译局况"""
        translations = {
            'None': '无局',
            'Love': '无局',
            'All': '双有',
            'Both': '双有',
            'NS': '南北',
            'EW': '东西',
            'N-S': '南北',
            'E-W': '东西'
        }
        return translations.get(vul, vul)


if __name__ == "__main__":
    parser = PBNParser()
    # 示例用法
    # games = parser.parse_file("sample.pbn")
    # print(json.dumps(parser.get_summary(), ensure_ascii=False, indent=2))
```

## 3. 飞书多维表格集成

```python
#!/usr/bin/env python3
"""
飞书多维表格 (Bitable) 集成
将解析后的PBN数据同步到飞书多维表格
"""

import os
import json
from typing import List, Dict
from feishu_bitable_api import FeishuBitableAPI  # 需要飞书API封装

class PBNToBitable:
    """PBN数据到飞书多维表格的同步器"""
    
    def __init__(self, app_token: str, table_id: str, personal_token: str = None):
        """
        初始化
        
        Args:
            app_token: 多维表格应用token
            table_id: 表格ID
            personal_token: 飞书个人访问令牌（可选，也可使用应用凭证）
        """
        self.app_token = app_token
        self.table_id = table_id
        self.api = FeishuBitableAPI(personal_token)
    
    def create_bitable_structure(self):
        """
        创建适合存储桥牌数据的多维表格结构
        定义字段类型和属性
        """
        fields = [
            {'field_name': '赛事名称', 'field_type': 'Text'},
            {'field_name': '比赛地点', 'field_type': 'Text'},
            {'field_name': '比赛日期', 'field_type': 'DateTime'},
            {'field_name': '轮次', 'field_type': 'Text'},
            {'field_name': '牌号', 'field_type': 'Number'},
            {'field_name': '发牌人', 'field_type': 'Text'},
            {'field_name': '局况', 'field_type': 'SingleSelect', 
             'property': {'options': [
                 {'name': '无局', 'color': 0},
                 {'name': '南北', 'color': 1},
                 {'name': '东西', 'color': 2},
                 {'name': '双有', 'color': 3}
             ]}},
            {'field_name': '西家', 'field_type': 'Text'},
            {'field_name': '北家', 'field_type': 'Text'},
            {'field_name': '东家', 'field_type': 'Text'},
            {'field_name': '南家', 'field_type': 'Text'},
            {'field_name': '定约', 'field_type': 'Text'},
            {'field_name': '庄家', 'field_type': 'SingleSelect',
             'property': {'options': [
                 {'name': 'W', 'color': 0},
                 {'name': 'N', 'color': 1},
                 {'name': 'E', 'color': 2},
                 {'name': 'S', 'color': 3}
             ]}},
            {'field_name': '结果', 'field_type': 'Text'},
            {'field_name': '得分', 'field_type': 'Number'},
            {'field_name': '牌谱数据', 'field_type': 'Text'},
            {'field_name': '叫牌过程', 'field_type': 'Text'},
            {'field_name': '打牌过程', 'field_type': 'Text'},
            {'field_name': 'PBN源文件', 'field_type': 'Text'},
        ]
        
        return fields
    
    def sync_records(self, records: List[Dict], batch_size: int = 500):
        """
        批量同步记录到多维表格
        
        Args:
            records: 要同步的记录列表
            batch_size: 每批处理的记录数
        """
        total = len(records)
        print(f"开始同步 {total} 条记录到多维表格...")
        
        for i in range(0, total, batch_size):
            batch = records[i:i+batch_size]
            try:
                self._create_records_batch(batch)
                print(f"✓ 已同步 {min(i+batch_size, total)}/{total}")
            except Exception as e:
                print(f"✗ 批量 {i//batch_size + 1} 同步失败: {e}")
        
        print(f"同步完成！共 {total} 条记录")
    
    def _create_records_batch(self, records: List[Dict]):
        """批量创建记录（内部方法）"""
        # 这里调用飞书API批量创建记录
        # 参考 feishu_bitable_create_record 工具
        for record in records:
            self.api.create_record(
                app_token=self.app_token,
                table_id=self.table_id,
                fields=record
            )
    
    def update_existing_records(self, match_field: str, records: List[Dict]):
        """
        更新已存在的记录
        
        Args:
            match_field: 用于匹配记录的字段名
            records: 要更新或插入的记录
        """
        # 先查询现有记录
        existing = self._fetch_existing_records(match_field)
        
        to_update = []
        to_create = []
        
        for record in records:
            match_value = record.get(match_field)
            if match_value in existing:
                record['record_id'] = existing[match_value]
                to_update.append(record)
            else:
                to_create.append(record)
        
        # 批量更新
        for record in to_update:
            self.api.update_record(
                app_token=self.app_token,
                table_id=self.table_id,
                record_id=record['record_id'],
                fields={k: v for k, v in record.items() if k != 'record_id'}
            )
        
        # 批量创建
        self.sync_records(to_create)
    
    def _fetch_existing_records(self, field_name: str) -> Dict[str, str]:
        """获取现有记录用于匹配"""
        # 查询多维表格获取所有记录
        # 返回 {字段值: record_id} 的映射
        return {}


# 使用示例
if __name__ == "__main__":
    # 配置信息
    APP_TOKEN = "YOUR_APP_TOKEN"
    TABLE_ID = "YOUR_TABLE_ID"
    PERSONAL_TOKEN = "YOUR_PERSONAL_TOKEN"
    
    # 初始化同步器
    syncer = PBNToBitable(APP_TOKEN, TABLE_ID, PERSONAL_TOKEN)
    
    # 示例：从解析的PBN数据同步
    # records = parser.export_records_for_bitable()
    # syncer.sync_records(records)
```

## 4. 完整工作流脚本

```python
#!/usr/bin/env python3
"""
BBO PBN → 飞书多维表格 完整工作流
一键完成下载、解析、同步
"""

import os
import sys
import argparse
from datetime import datetime
from bbo_pbn_downloader import BBOPBNDownloader
from pbn_parser import PBNParser
from pbn_to_bitable import PBNToBitable

def main():
    parser = argparse.ArgumentParser(description='BBO PBN下载并同步到飞书多维表格')
    parser.add_argument('--event', '-e', help='赛事ID或名称')
    parser.add_argument('--start-date', '-s', help='开始日期 (YYYY-MM-DD)')
    parser.add_argument('--end-date', '-ed', help='结束日期 (YYYY-MM-DD)')
    parser.add_argument('--output', '-o', default='./pbn_files', help='PBN文件保存目录')
    parser.add_argument('--app-token', required=True, help='飞书多维表格App Token')
    parser.add_argument('--table-id', required=True, help='飞书多维表格Table ID')
    parser.add_argument('--token', help='飞书个人访问令牌')
    parser.add_argument('--dry-run', action='store_true', help='仅解析不上传')
    
    args = parser.parse_args()
    
    # 步骤1: 下载PBN文件
    print("=" * 50)
    print("步骤 1: 下载BBO PBN文件")
    print("=" * 50)
    
    downloader = BBOPBNDownloader(output_dir=args.output)
    
    downloaded_files = []
    if args.event:
        filepath = downloader.download_pbn(args.event)
        if filepath:
            downloaded_files.append(filepath)
    elif args.start_date and args.end_date:
        downloaded_files = downloader.download_date_range(
            args.start_date, args.end_date
        )
    else:
        print("错误: 请指定 --event 或 --start-date/--end-date")
        sys.exit(1)
    
    if not downloaded_files:
        print("未下载到任何文件，退出")
        sys.exit(1)
    
    print(f"\n共下载 {len(downloaded_files)} 个PBN文件")
    
    # 步骤2: 解析PBN文件
    print("\n" + "=" * 50)
    print("步骤 2: 解析PBN文件")
    print("=" * 50)
    
    pbn_parser = PBNParser()
    all_records = []
    
    for filepath in downloaded_files:
        print(f"解析: {os.path.basename(filepath)}")
        games = pbn_parser.parse_file(filepath)
        records = pbn_parser.export_records_for_bitable()
        
        # 添加源文件信息
        for record in records:
            record['PBN源文件'] = os.path.basename(filepath)
        
        all_records.extend(records)
        print(f"  ✓ 提取 {len(records)} 条记录")
    
    print(f"\n共解析 {len(all_records)} 条牌局记录")
    
    # 步骤3: 同步到飞书多维表格
    if not args.dry_run:
        print("\n" + "=" * 50)
        print("步骤 3: 同步到飞书多维表格")
        print("=" * 50)
        
        syncer = PBNToBitable(
            app_token=args.app_token,
            table_id=args.table_id,
            personal_token=args.token
        )
        
        syncer.sync_records(all_records)
    else:
        print("\n[干运行模式] 数据已解析但未上传")
        # 保存到本地JSON供检查
        output_json = f"pbn_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        pbn_parser.export_to_json(output_json)
        print(f"数据已保存到: {output_json}")
    
    print("\n" + "=" * 50)
    print("工作流完成!")
    print("=" * 50)

if __name__ == "__main__":
    main()
```

## 5. 使用说明

### 5.1 环境准备
```bash
# 安装依赖
pip install requests

# 配置飞书访问令牌
export FEISHU_TOKEN="your_personal_access_token"
```

### 5.2 下载特定赛事
```bash
python workflow.py --event "nabc_2024_spring" --app-token "xxx" --table-id "xxx"
```

### 5.3 下载日期范围
```bash
python workflow.py --start-date 2024-01-01 --end-date 2024-01-31 \
    --app-token "xxx" --table-id "xxx"
```

### 5.4 仅解析不上传（测试）
```bash
python workflow.py --event "test_event" --dry-run
```

## 6. 注意事项

1. **BBO访问限制**: BBO可能对频繁请求有限制，建议添加适当的延迟
2. **PBN格式变化**: 不同赛事的PBN格式可能略有差异，需要根据实际情况调整解析器
3. **飞书API限制**: 注意飞书API的调用频率限制，使用批量操作减少请求次数
4. **数据验证**: 建议先使用 `--dry-run` 模式验证数据解析正确后再上传

## 7. 待完善事项

- [ ] 确认BBO VuGraph PBN下载的最新URL格式
- [ ] 添加请求重试和错误处理机制
- [ ] 实现增量同步（只同步新数据）
- [ ] 添加牌局数据可视化展示
- [ ] 支持更多PBN标签字段
