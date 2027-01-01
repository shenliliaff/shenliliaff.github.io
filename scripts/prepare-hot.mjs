/**
 * 生成 docs/.vuepress/data/hot-ranking.generated.ts
 *
 * 从 data/hot/YYYY-MM.json 聚合全部已核实热点事件，按事件日期降序、同日热度降序、id 升序输出。
 * 采用单行 JSON.parse 载荷，避免 TypeScript / Vite 对 1.2 MB 对象字面量 AST 做高内存类型检查。
 */
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const hotDir = "data/hot";
const outFile = "docs/.vuepress/data/hot-ranking.generated.ts";

const files = readdirSync(hotDir)
  .filter((name) => /^\d{4}-\d{2}\.json$/.test(name))
  .sort()
  .reverse();

const items = [];
const seenIds = new Set();

for (const fileName of files) {
  const fullPath = join(hotDir, fileName);
  const parsed = JSON.parse(readFileSync(fullPath, "utf8"));
  if (!Array.isArray(parsed)) {
    throw new Error(`[prepare-hot] ${fullPath} 必须是 JSON 数组`);
  }
  for (const item of parsed) {
    if (!item?.id || !item?.date) {
      throw new Error(`[prepare-hot] ${fullPath} 存在缺少 id 或 date 的条目`);
    }
    if (seenIds.has(item.id)) {
      throw new Error(`[prepare-hot] 发现重复 id: ${item.id}`);
    }
    seenIds.add(item.id);
    items.push(item);
  }
}

items.sort((a, b) => {
  if (a.date !== b.date) return a.date < b.date ? 1 : -1;
  if (a.heat !== b.heat) return b.heat - a.heat;
  return a.id.localeCompare(b.id);
});

const updatedAt = items[0]?.date ?? "";
const payloadLiteral = JSON.stringify(JSON.stringify(items));

writeFileSync(
  outFile,
  `/* 本文件由 scripts/prepare-hot.mjs 依据 data/hot/*.json 自动生成，请勿手工修改 */
import type { HotItem } from "./hot-ranking.js";

export const hotRankingUpdatedAt: string = ${JSON.stringify(updatedAt)};

export const hotRanking: HotItem[] = JSON.parse(${payloadLiteral}) as HotItem[];
`,
  "utf8",
);

console.log(
  `[prepare-hot] 已生成 ${outFile}，共 ${items.length} 条（${files.length} 个月度文件，更新至 ${updatedAt}）`,
);
