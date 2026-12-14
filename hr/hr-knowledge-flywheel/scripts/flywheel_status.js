/**
 * flywheel_status.js —— 知识飞轮图谱状态扫描（v2：主标记精准计数）
 * 读取 E:\我的文件\TeleClaw\llm-wiki\wiki\concepts 下全部概念卡，
 * 按"卡头掌握程度主标记"统计三色分布并初筛盲区，输出文本报告。
 *
 * 精度修正（2026-08-10 第②轮）：
 *  - 主标记取自卡头「掌握程度：🟢/🟡/⬜」行，每段唯一主标记，避免把
 *    "关联书籍"子行里的 ⬜（如《案例开发》⬜）误计为该概念自身标记。
 *  - 关联概念数取自「## 关联概念」段的 [[wikilink]]，兼容旧卡列表项兜底。
 *
 * 用法：node flywheel_status.js [--json]
 */
const fs = require('fs');
const path = require('path');

const CONCEPTS_DIR = 'E:\\我的文件\\TeleClaw\\llm-wiki\\wiki\\concepts';

function readCards() {
  if (!fs.existsSync(CONCEPTS_DIR)) return [];
  return fs.readdirSync(CONCEPTS_DIR)
    .filter(f => f.endsWith('.md'))
    .map(f => {
      const raw = fs.readFileSync(path.join(CONCEPTS_DIR, f), 'utf8');
      const name = f.replace(/\.md$/, '');
      // 主标记：卡头「掌握程度：🟢/🟡/⬜」行（每段主标记唯一）
      const headColor = (raw.match(/掌握程度[：:]\s*(🟢|🟡|⬜)/) || [])[1] || '';
      // 关联概念数：从「## 关联概念」段提取 [[wikilink]]
      const relSec = (raw.split(/##\s*关联概念/)[1] || '').split(/\n##\s/)[0];
      let related = (relSec.match(/\[\[[^\]]+\]\]/g) || []).length;
      if (related === 0) related = (raw.match(/^\s*-\s+\[{2}/gm) || []).length;
      if (related === 0) related = (raw.match(/^\s*-\s+/gm) || []).length;
      const hasScenario = /应用场景|场景推理|应用方向/.test(raw);
      return {
        name, file: f, related, hasScenario, len: raw.length,
        mainGreen: headColor === '🟢',
        mainYellow: headColor === '🟡',
        mainWhite: headColor === '⬜',
      };
    });
}

function analyze(cards) {
  const total = cards.length;
  const sum = cards.reduce((a, c) => ({
    g: a.g + (c.mainGreen ? 1 : 0),
    y: a.y + (c.mainYellow ? 1 : 0),
    w: a.w + (c.mainWhite ? 1 : 0),
  }), { g: 0, y: 0, w: 0 });
  const isolated = cards.filter(c => c.related < 2);
  const shallowScenario = cards.filter(c => !c.hasScenario && (c.mainGreen || c.mainYellow));
  const whiteHeavy = cards.filter(c => c.mainWhite);
  const thin = cards.filter(c => c.len < 300);
  return { total, sum, isolated, shallowScenario, whiteHeavy, thin };
}

function markOf(c) { return c.mainGreen ? '🟢' : c.mainYellow ? '🟡' : '⬜'; }

function renderText(r) {
  const lines = [];
  lines.push('=== 知识飞轮 · 图谱状态扫描（主标记口径） ===');
  lines.push(`概念卡总数：${r.total}`);
  lines.push(`三色标记分布：🟢已精读 ${r.sum.g} 张 ｜ 🟡已接触 ${r.sum.y} 张 ｜ ⬜可拓展 ${r.sum.w} 张`);
  lines.push('');
  lines.push(`【盲区1·孤立概念】关联<2 的概念（${r.isolated.length}）：`);
  r.isolated.slice(0, 15).forEach(c => lines.push(`  - ${c.name}（关联${c.related}·${markOf(c)}）`));
  lines.push('');
  lines.push(`【盲区2·场景推理缺失】有标记但无应用场景段落（${r.shallowScenario.length}）：`);
  r.shallowScenario.slice(0, 15).forEach(c => lines.push(`  - ${c.name}`));
  lines.push('');
  lines.push(`【盲区3·可拓展堆积】主标记⬜的概念（${r.whiteHeavy.length}）：`);
  r.whiteHeavy.slice(0, 15).forEach(c => lines.push(`  - ${c.name}（${markOf(c)}）`));
  lines.push('');
  lines.push(`【待完善·过薄卡片】<300字（${r.thin.length}）：`);
  r.thin.slice(0, 15).forEach(c => lines.push(`  - ${c.name}（${c.len}字）`));
  return lines.join('\n');
}

const cards = readCards();
if (!cards.length) { console.log('未找到概念卡，请先运行飞轮产出 wiki 卡片。'); process.exit(0); }
const r = analyze(cards);
if (process.argv.includes('--json')) {
  console.log(JSON.stringify({
    ...r,
    cards: cards.map(c => ({ name: c.name, mark: markOf(c), related: c.related, hasScenario: c.hasScenario })),
  }, null, 2));
} else {
  console.log(renderText(r));
}
