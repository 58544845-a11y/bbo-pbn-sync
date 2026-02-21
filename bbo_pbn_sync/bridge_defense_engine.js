/**
 * BridgeDefense Pro - 核心逻辑
 * 防守练习引擎
 */

// ============ 数据模型 ============

const SUITS = {
    SPADES: { symbol: '♠', color: 'black', char: 'S' },
    HEARTS: { symbol: '♥', color: 'red', char: 'H' },
    DIAMONDS: { symbol: '♦', color: 'red', char: 'D' },
    CLUBS: { symbol: '♣', color: 'black', char: 'C' }
};

const RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A'];
const RANK_VALUES = { '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14 };

const SEATS = ['N', 'E', 'S', 'W'];

// ============ 练习题库 ============

const PROBLEMS_DB = [
    {
        id: 'OL001',
        type: 'OPENING_LEAD',
        difficulty: 1,
        title: '明显的首攻',
        
        deal: {
            N: { S: 'Q84', H: 'K52', D: 'J63', C: '952' },
            E: { S: 'A965', H: 'J73', D: 'Q54', C: '643' },
            S: { S: 'KJ72', H: 'Q106', D: 'A', C: 'AKJ7' },
            W: { S: 'Q103', H: 'A984', D: 'K9872', C: 'Q8' }
        },
        
        auction: ['1S', 'pass', '2S', 'pass', '4S', 'pass', 'pass', 'pass'],
        contract: { suit: 'S', level: 4, declarer: 'W', doubled: false },
        vulnerability: 'NS',
        
        yourSeat: 'S',
        scenario: { trick: 1, leader: 'S', playedCards: [] },
        
        correctAnswer: { suit: 'D', rank: 'A' },
        
        explanation: {
            summary: '首攻♦A是最佳选择',
            points: [
                '♦A是肯定的赢张，不会损失',
                '可以看到同伴的♦J，有机会继续攻♦',
                '♠K虽然是大牌，但可能被A吃后帮庄家飞牌',
                '♣A虽然安全，但攻击性差'
            ],
            followUp: '兑现♦A后，观察同伴的信号。如果同伴鼓励，继续攻♦；否则考虑换攻。'
        },
        
        commonMistakes: [
            { play: { suit: 'S', rank: 'K' }, reason: '♠K可能被A吃，帮庄家建立飞牌路线' },
            { play: { suit: 'C', rank: 'A' }, reason: '虽然安全，但错失击败定约的机会' },
            { play: { suit: 'H', rank: 'Q' }, reason: '可能帮庄家建立红桃赢墩' }
        ],
        
        tags: ['首攻', '安全', '肯定赢张']
    },
    
    {
        id: 'OL002',
        type: 'OPENING_LEAD',
        difficulty: 2,
        title: '攻击型首攻',
        
        deal: {
            N: { S: 'J52', H: 'A3', D: 'QJ987', C: '543' },
            E: { S: 'K874', H: '976', D: '432', C: 'A72' },
            S: { S: 'Q1096', H: 'KJ82', D: '6', C: 'KQ98' },
            W: { S: 'A3', H: 'Q1054', D: 'AK105', C: 'J106' }
        },
        
        auction: ['1NT', 'pass', '3NT', 'pass', 'pass', 'pass'],
        contract: { suit: 'NT', level: 3, declarer: 'W', doubled: false },
        vulnerability: 'EW',
        
        yourSeat: 'S',
        scenario: { trick: 1, leader: 'S', playedCards: [] },
        
        correctAnswer: { suit: 'S', rank: 'Q' },
        
        explanation: {
            summary: '首攻♠Q攻击庄家的弱门',
            points: [
                '对方叫1NT-3NT，表示均型牌',
                '你有♠Q1096长套，是攻击的最佳选择',
                '方块单张虽然可以争取将吃，但3NT定约没有将牌',
                '需要尽快建立黑桃赢张，在庄家建立方块前击败定约'
            ],
            followUp: '继续攻黑桃，直到同伴能进手回攻。'
        },
        
        commonMistakes: [
            { play: { suit: 'D', rank: '6' }, reason: '3NT定约没有将牌，单张无用' },
            { play: { suit: 'C', rank: 'K' }, reason: '草花只有4张，不如黑桃5张有威胁' },
            { play: { suit: 'H', rank: 'K' }, reason: '红桃有A被盖，不是好的攻击选择' }
        ],
        
        tags: ['首攻', '无将定约', '长套攻击']
    },
    
    {
        id: 'SIG001',
        type: 'SIGNALING',
        difficulty: 2,
        title: '姿态信号',
        
        deal: {
            N: { S: 'AQ', H: 'K', D: 'A', C: 'AKQ' },
            E: { S: '3', H: '2', D: '3', C: '32' },
            S: { S: '2', H: '3', D: '2', C: '54' },
            W: { S: 'KJ', H: 'QJ', D: 'QJ', C: 'J' }
        },
        
        auction: ['1S', 'pass', '4S', 'pass', 'pass', 'pass'],
        contract: { suit: 'S', level: 4, declarer: 'W', doubled: false },
        vulnerability: 'NONE',
        
        yourSeat: 'N',
        scenario: { 
            trick: 2, 
            leader: 'N',
            playedCards: [
                { seat: 'N', suit: 'C', rank: 'A' },
                { seat: 'E', suit: 'C', rank: '?' }, // 玩家需要选择
                { seat: 'S', suit: 'C', rank: '5' },
                { seat: 'W', suit: 'C', rank: 'J' }
            ]
        },
        
        correctAnswer: { suit: 'C', rank: '3' },
        
        explanation: {
            summary: '垫小牌表示不鼓励继续攻草花',
            points: [
                '你在草花上已经没有大牌',
                '同伴的♣5是姿态信号：大牌=鼓励，小牌=不鼓励',
                '你应该跟最小牌3，表示草花没有兴趣',
                '同伴应该换攻其他花色寻找你的进手'
            ],
            followUp: '希望同伴能换攻找到你的♥K或♦A。'
        },
        
        commonMistakes: [
            { play: { suit: 'C', rank: '2' }, reason: '虽然也是小牌，但应该跟牌时尽量跟有用的小牌' }
        ],
        
        tags: ['信号', '姿态信号', '垫牌']
    }
];

// ============ 牌局生成器 ============

class DealGenerator {
    constructor() {
        this.deck = this.createDeck();
    }
    
    createDeck() {
        const deck = [];
        for (const suit of Object.values(SUITS)) {
            for (const rank of RANKS) {
                deck.push({ suit: suit.char, rank });
            }
        }
        return deck;
    }
    
    shuffle() {
        for (let i = this.deck.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [this.deck[i], this.deck[j]] = [this.deck[j], this.deck[i]];
        }
    }
    
    deal() {
        this.shuffle();
        const hands = { N: [], E: [], S: [], W: [] };
        const seats = ['N', 'E', 'S', 'W'];
        
        for (let i = 0; i < 52; i++) {
            hands[seats[i % 4]].push(this.deck[i]);
        }
        
        return hands;
    }
    
    formatHand(cards) {
        const bySuit = { S: [], H: [], D: [], C: [] };
        for (const card of cards) {
            bySuit[card.suit].push(card.rank);
        }
        
        // 排序
        for (const suit of Object.keys(bySuit)) {
            bySuit[suit].sort((a, b) => RANK_VALUES[b] - RANK_VALUES[a]);
        }
        
        return {
            S: bySuit.S.join(''),
            H: bySuit.H.join(''),
            D: bySuit.D.join(''),
            C: bySuit.C.join('')
        };
    }
}

// ============ 评估引擎 ============

class DefenseEvaluator {
    /**
     * 评估首攻选择
     */
    static evaluateOpeningLead(deal, contract, lead) {
        const scores = {
            safety: 0,      // 安全性
            attack: 0,      // 攻击性
            cooperation: 0, // 同伴配合
            targeting: 0    // 针对定约
        };
        
        const reasons = [];
        
        // 1. 安全性评估
        if (this.isSafeLead(deal, contract.declarer, lead)) {
            scores.safety = 30;
            reasons.push('安全的首攻，不会帮助庄家');
        } else {
            scores.safety = -20;
            reasons.push('有风险，可能帮助庄家建立赢张');
        }
        
        // 2. 攻击性评估
        const attackScore = this.evaluateAttack(deal, lead);
        scores.attack = attackScore.score;
        reasons.push(...attackScore.reasons);
        
        // 3. 同伴配合
        const partnerSeat = this.getPartnerSeat(lead.seat);
        const partnerHand = deal[partnerSeat];
        const cooperation = this.evaluateCooperation(lead, partnerHand);
        scores.cooperation = cooperation.score;
        reasons.push(...cooperation.reasons);
        
        // 4. 定约针对
        const targeting = this.evaluateTargeting(contract, lead);
        scores.targeting = targeting.score;
        reasons.push(...targeting.reasons);
        
        const totalScore = Object.values(scores).reduce((a, b) => a + b, 0);
        
        return {
            totalScore,
            scores,
            reasons,
            grade: this.getGrade(totalScore)
        };
    }
    
    static isSafeLead(deal, declarerSeat, lead) {
        // 检查是否会给庄家免费飞牌机会
        // 简化逻辑：有A的首攻通常安全
        if (lead.rank === 'A') return true;
        
        // K领出需要Q支持才安全
        if (lead.rank === 'K') {
            // 检查是否有Q
            const hand = deal[lead.seat];
            const suitCards = hand[lead.suit];
            return suitCards.includes('Q');
        }
        
        return false;
    }
    
    static evaluateAttack(deal, lead) {
        const hand = deal[lead.seat];
        const suitCards = hand[lead.suit];
        const length = suitCards.length;
        
        let score = 0;
        const reasons = [];
        
        // 长套加分
        if (length >= 5) {
            score += 25;
            reasons.push(`${length}张套，有建立潜力`);
        } else if (length === 4) {
            score += 10;
            reasons.push('4张套');
        }
        
        // 大牌强度
        const honors = ['A', 'K', 'Q', 'J'];
        const honorCount = suitCards.split('').filter(c => honors.includes(c)).length;
        if (honorCount >= 2) {
            score += 15;
            reasons.push('大牌较强');
        }
        
        return { score, reasons };
    }
    
    static evaluateCooperation(lead, partnerHand) {
        const suitCards = partnerHand[lead.suit];
        const length = suitCards.length;
        
        let score = 0;
        const reasons = [];
        
        if (length >= 3) {
            score += 20;
            reasons.push(`同伴${lead.suit}有${length}张支持`);
        }
        
        // 检查同伴是否有进手
        const hasEntry = this.hasEntry(partnerHand);
        if (hasEntry) {
            score += 10;
            reasons.push('同伴有进手张');
        }
        
        return { score, reasons };
    }
    
    static evaluateTargeting(contract, lead) {
        let score = 0;
        const reasons = [];
        
        // 无将定约偏好长套攻击
        if (contract.suit === 'NT') {
            if (lead.length >= 5) {
                score += 15;
                reasons.push('无将定约，长套攻击有效');
            }
        }
        
        return { score, reasons };
    }
    
    static hasEntry(hand) {
        // 简化判断：有A或K即认为有进手
        for (const suit of Object.values(hand)) {
            if (suit.includes('A') || suit.includes('K')) {
                return true;
            }
        }
        return false;
    }
    
    static getPartnerSeat(seat) {
        const partners = { N: 'S', S: 'N', E: 'W', W: 'E' };
        return partners[seat];
    }
    
    static getGrade(score) {
        if (score >= 80) return 'EXCELLENT';
        if (score >= 60) return 'GOOD';
        if (score >= 40) return 'ACCEPTABLE';
        if (score >= 20) return 'POOR';
        return 'BAD';
    }
}

// ============ 练习引擎 ============

class PracticeEngine {
    constructor() {
        this.currentProblem = null;
        this.score = 0;
        this.streak = 0;
        this.history = [];
    }
    
    loadProblem(problemId) {
        this.currentProblem = PROBLEMS_DB.find(p => p.id === problemId);
        return this.currentProblem;
    }
    
    getRandomProblem(type, difficulty) {
        const filtered = PROBLEMS_DB.filter(p => {
            if (type && p.type !== type) return false;
            if (difficulty && p.difficulty !== difficulty) return false;
            return true;
        });
        
        if (filtered.length === 0) return null;
        return filtered[Math.floor(Math.random() * filtered.length)];
    }
    
    checkAnswer(answer) {
        if (!this.currentProblem) return null;
        
        const correct = this.isAnswerCorrect(answer);
        
        // 更新统计
        if (correct) {
            this.streak++;
            this.score += 10 * this.currentProblem.difficulty;
        } else {
            this.streak = 0;
        }
        
        // 记录历史
        this.history.push({
            problemId: this.currentProblem.id,
            answer,
            correct,
            timestamp: new Date()
        });
        
        return {
            correct,
            explanation: this.currentProblem.explanation,
            streak: this.streak,
            score: this.score
        };
    }
    
    isAnswerCorrect(answer) {
        const correct = this.currentProblem.correctAnswer;
        return answer.suit === correct.suit && answer.rank === correct.rank;
    }
    
    getHint() {
        if (!this.currentProblem) return null;
        
        const exp = this.currentProblem.explanation;
        return {
            summary: exp.summary,
            pointCount: exp.points.length
        };
    }
    
    getProgress() {
        const total = this.history.length;
        const correct = this.history.filter(h => h.correct).length;
        
        return {
            total,
            correct,
            accuracy: total > 0 ? (correct / total * 100).toFixed(1) : 0,
            streak: this.streak,
            score: this.score
        };
    }
}

// ============ 用户系统 ============

class UserSystem {
    constructor() {
        this.user = this.loadUser();
    }
    
    loadUser() {
        // 从localStorage加载
        const saved = localStorage.getItem('bridgeDefenseUser');
        if (saved) {
            return JSON.parse(saved);
        }
        
        return {
            id: this.generateId(),
            name: '玩家',
            level: 1,
            xp: 0,
            ratings: {
                openingLead: 1000,
                signaling: 1000,
                planning: 1000
            },
            unlockedTypes: ['OPENING_LEAD'],
            achievements: []
        };
    }
    
    saveUser() {
        localStorage.setItem('bridgeDefenseUser', JSON.stringify(this.user));
    }
    
    generateId() {
        return 'user_' + Math.random().toString(36).substr(2, 9);
    }
    
    addXP(amount) {
        this.user.xp += amount;
        
        // 升级检查
        const newLevel = Math.floor(this.user.xp / 100) + 1;
        if (newLevel > this.user.level) {
            this.user.level = newLevel;
            this.onLevelUp(newLevel);
        }
        
        this.saveUser();
    }
    
    onLevelUp(level) {
        // 解锁新内容
        if (level >= 3 && !this.user.unlockedTypes.includes('SIGNALING')) {
            this.user.unlockedTypes.push('SIGNALING');
            alert(`🎉 升级到${level}级！解锁新模块：信号练习`);
        }
        
        if (level >= 5 && !this.user.unlockedTypes.includes('PLANNING')) {
            this.user.unlockedTypes.push('PLANNING');
            alert(`🎉 升级到${level}级！解锁新模块：防守计划`);
        }
    }
    
    updateRating(type, result) {
        // 简单的ELO评分系统
        const k = 32;
        const rating = this.user.ratings[type];
        const expected = 0.5; // 简化处理
        const actual = result === 'win' ? 1 : result === 'draw' ? 0.5 : 0;
        
        this.user.ratings[type] += k * (actual - expected);
        this.saveUser();
    }
}

// ============ 导出 ============

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        PROBLEMS_DB,
        DealGenerator,
        DefenseEvaluator,
        PracticeEngine,
        UserSystem,
        SUITS,
        RANKS,
        SEATS
    };
}
