#!/usr/bin/env python3
"""
PBN (Portable Bridge Notation) 文件解析器
将PBN格式的桥牌数据解析为结构化数据
"""

import re
import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict


@dataclass
class BridgeHand:
    """单个牌手的牌"""
    spades: str
    hearts: str
    diamonds: str
    clubs: str
    
    def to_dict(self) -> Dict:
        return {
            '♠': self.spades,
            '♥': self.hearts,
            '♦': self.diamonds,
            '♣': self.clubs
        }
    
    def __str__(self) -> str:
        return f"♠{self.spades} ♥{self.hearts} ♦{self.diamonds} ♣{self.clubs}"


@dataclass
class BridgeGame:
    """单副牌局数据"""
    # 赛事信息
    event: str = ''
    site: str = ''
    date: str = ''
    round: str = ''
    board: str = ''
    
    # 玩家信息
    west: str = ''
    north: str = ''
    east: str = ''
    south: str = ''
    
    # 牌局信息
    dealer: str = ''           # 发牌人: N, E, S, W
    vulnerable: str = ''       # 局况: None, NS, EW, All
    deal: str = ''             # 发牌原始字符串
    
    # 叫牌和打牌
    auction: List[str] = None
    play: List[str] = None
    
    # 结果
    declarer: str = ''         # 庄家
    contract: str = ''         # 定约 (如: 4S, 3NT)
    result: str = ''           # 结果 (如: +1, =, -2)
    score: str = ''            # 得分
    scoring: str = ''          # 计分方式: IMP, MP, etc.
    
    # 原始数据
    raw_tags: Dict = None
    
    def __post_init__(self):
        if self.auction is None:
            self.auction = []
        if self.play is None:
            self.play = []
        if self.raw_tags is None:
            self.raw_tags = {}
    
    def get_hands(self) -> Dict[str, BridgeHand]:
        """解析并返回四家的牌"""
        if not self.deal or ':' not in self.deal:
            return {}
        
        try:
            dealer, hands_str = self.deal.split(':', 1)
            suits = hands_str.split('.')
            
            if len(suits) != 16:  # 4家 x 4门花色
                return {}
            
            # PBN格式: N.ES.WS (北家四门.东家四门.南家四门.西家四门)
            # 但实际顺序取决于发牌人
            hands = {}
            seats = ['N', 'E', 'S', 'W']
            
            for i, seat in enumerate(seats):
                idx = i * 4
                hands[seat] = BridgeHand(
                    spades=suits[idx],
                    hearts=suits[idx+1],
                    diamonds=suits[idx+2],
                    clubs=suits[idx+3]
                )
            
            return hands
        except Exception:
            return {}
    
    def to_bitable_record(self) -> Dict:
        """转换为飞书多维表格记录格式"""
        hands = self.get_hands()
        
        return {
            '赛事名称': self.event,
            '比赛地点': self.site,
            '比赛日期': self.date,
            '轮次': self.round,
            '牌号': self.board,
            '发牌人': self.dealer,
            '局况': self._translate_vulnerable(),
            '西家': self.west,
            '北家': self.north,
            '东家': self.east,
            '南家': self.south,
            '定约': self.contract,
            '庄家': self.declarer,
            '结果': self.result,
            '得分': self._parse_score(),
            '计分方式': self.scoring,
            # 牌详情
            '西家牌': str(hands.get('W', '')),
            '北家牌': str(hands.get('N', '')),
            '东家牌': str(hands.get('E', '')),
            '南家牌': str(hands.get('S', '')),
            '发牌数据': self.deal,
            '叫牌过程': '\n'.join(self.auction),
            '打牌过程': '\n'.join(self.play),
        }
    
    def _translate_vulnerable(self) -> str:
        """翻译局况为中文"""
        translations = {
            'None': '无局',
            'Love': '无局',
            'All': '双有',
            'Both': '双有',
            'NS': '南北',
            'EW': '东西',
            'N-S': '南北',
            'E-W': '东西',
            '-': '无局',
        }
        return translations.get(self.vulnerable, self.vulnerable)
    
    def _parse_score(self) -> Optional[int]:
        """解析得分为数字"""
        try:
            # 移除可能的+号，转换为整数
            score_str = self.score.replace('+', '').strip()
            return int(score_str) if score_str else None
        except (ValueError, AttributeError):
            return None


class PBNParser:
    """PBN文件解析器"""
    
    # 正则表达式
    TAG_PATTERN = re.compile(r'\[([A-Za-z]+)\s+"([^"]*)"\]')
    
    # 标签映射
    TAG_MAPPING = {
        'Event': 'event',
        'Site': 'site',
        'Date': 'date',
        'Round': 'round',
        'Board': 'board',
        'West': 'west',
        'North': 'north',
        'East': 'east',
        'South': 'south',
        'Dealer': 'dealer',
        'Vulnerable': 'vulnerable',
        'Deal': 'deal',
        'Scoring': 'scoring',
        'Declarer': 'declarer',
        'Contract': 'contract',
        'Result': 'result',
        'Score': 'score',
    }
    
    def __init__(self):
        self.games: List[BridgeGame] = []
    
    def parse_file(self, filepath: str) -> List[BridgeGame]:
        """解析PBN文件"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        return self.parse_content(content)
    
    def parse_content(self, content: str) -> List[BridgeGame]:
        """解析PBN内容"""
        # 分割成独立的牌局
        game_blocks = self._split_into_games(content)
        
        games = []
        for block in game_blocks:
            game = self._parse_game_block(block)
            if game and (game.event or game.deal):
                games.append(game)
        
        self.games.extend(games)
        return games
    
    def _split_into_games(self, content: str) -> List[str]:
        """将PBN内容分割成独立牌局"""
        # 以 [Event 标签作为分隔
        pattern = r'(?=\[Event\s+)'
        blocks = re.split(pattern, content)
        
        # 过滤空块
        return [block.strip() for block in blocks if block.strip()]
    
    def _parse_game_block(self, block: str) -> Optional[BridgeGame]:
        """解析单个牌局块"""
        game = BridgeGame()
        lines = block.split('\n')
        
        in_auction = False
        in_play = False
        auction_declarer = ''
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
                continue
            
            # 解析标签
            tag_match = self.TAG_PATTERN.match(line)
            if tag_match:
                tag_name = tag_match.group(1)
                tag_value = tag_match.group(2)
                
                # 保存原始标签
                game.raw_tags[tag_name] = tag_value
                
                # 映射到标准字段
                if tag_name in self.TAG_MAPPING:
                    setattr(game, self.TAG_MAPPING[tag_name], tag_value)
                
                # 特殊处理Auction标签
                if tag_name == 'Auction':
                    in_auction = True
                    in_play = False
                    auction_declarer = tag_value
                elif tag_name in ['Play', 'Contract', 'Declarer']:
                    in_auction = False
                
                i += 1
                continue
            
            # 解析叫牌
            if in_auction and not line.startswith('['):
                if line.startswith('*'):
                    in_auction = False
                else:
                    game.auction.append(line)
                i += 1
                continue
            
            # 解析打牌
            if in_play and not line.startswith('['):
                if line.startswith('*'):
                    in_play = False
                else:
                    game.play.append(line)
                i += 1
                continue
            
            # 检测Play段落
            if line.startswith('[Play'):
                in_play = True
                in_auction = False
                i += 1
                continue
            
            i += 1
        
        return game
    
    def get_summary(self) -> Dict:
        """获取解析摘要"""
        events = list(set(g.event for g in self.games if g.event))
        dates = list(set(g.date for g in self.games if g.date))
        
        # 统计玩家
        players = set()
        for game in self.games:
            for seat in ['west', 'north', 'east', 'south']:
                name = getattr(game, seat, '')
                if name:
                    players.add(name)
        
        # 统计定约分布
        contracts = {}
        for game in self.games:
            if game.contract:
                contracts[game.contract] = contracts.get(game.contract, 0) + 1
        
        return {
            'total_games': len(self.games),
            'unique_events': len(events),
            'events': events,
            'dates': sorted(dates),
            'unique_players': len(players),
            'players': sorted(list(players))[:20],  # 只显示前20个
            'contract_distribution': dict(sorted(contracts.items(), 
                                                  key=lambda x: x[1], 
                                                  reverse=True)[:10])
        }
    
    def export_to_json(self, filepath: str, indent: int = 2):
        """导出为JSON文件"""
        data = [asdict(game) for game in self.games]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent, default=str)
    
    def export_for_bitable(self) -> List[Dict]:
        """导出为飞书多维表格格式"""
        return [game.to_bitable_record() for game in self.games]
    
    def export_to_csv(self, filepath: str):
        """导出为CSV文件"""
        import csv
        
        records = self.export_for_bitable()
        if not records:
            return
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='解析PBN文件并导出',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 解析PBN文件并显示摘要
  python pbn_parser.py sample.pbn
  
  # 导出为JSON
  python pbn_parser.py sample.pbn --json output.json
  
  # 导出为CSV
  python pbn_parser.py sample.pbn --csv output.csv
  
  # 导出为飞书格式JSON
  python pbn_parser.py sample.pbn --bitable bitable_data.json
        """
    )
    
    parser.add_argument('input', help='输入PBN文件路径')
    parser.add_argument('--json', '-j', help='导出为JSON文件')
    parser.add_argument('--csv', '-c', help='导出为CSV文件')
    parser.add_argument('--bitable', '-b', help='导出为飞书多维表格格式JSON')
    
    args = parser.parse_args()
    
    # 解析PBN文件
    parser = PBNParser()
    try:
        games = parser.parse_file(args.input)
        print(f"成功解析 {len(games)} 副牌")
        
        # 显示摘要
        summary = parser.get_summary()
        print(f"\n摘要:")
        print(f"  赛事: {summary['unique_events']} 个")
        if summary['events']:
            print(f"    - {', '.join(summary['events'][:3])}")
        print(f"  日期: {len(summary['dates'])} 天")
        print(f"  玩家: {summary['unique_players']} 人")
        
        # 导出
        if args.json:
            parser.export_to_json(args.json)
            print(f"\n已导出JSON: {args.json}")
        
        if args.csv:
            parser.export_to_csv(args.csv)
            print(f"已导出CSV: {args.csv}")
        
        if args.bitable:
            records = parser.export_for_bitable()
            with open(args.bitable, 'w', encoding='utf-8') as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
            print(f"已导出飞书格式: {args.bitable} ({len(records)} 条记录)")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
