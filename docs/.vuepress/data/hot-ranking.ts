/**
 * 热点榜单数据（类型定义与聚合入口）
 *
 * 收录规则（重要）：
 * 1. 只收录「已回溯到官方一手信源」的事件——聚合站的二手转述一律不入榜。
 * 2. 每条必须给出 sourceUrl（官方公告 / 官方博客 / 官方直播页）与 sourceName。
 * 3. heat 为站内热度指数（非平台真实播放量），由「权威等级 × 事件量级 × 跨信源印证数」
 *    折算，仅用于站内排序与可视化，不虚构外部数据。
 * 4. 事件先进入 docs/notes/AI 动态追踪.md，才允许同步到本榜单。
 *
 * 数据源已按月拆分到仓库根目录 `data/hot/YYYY-MM.json`（由 `scripts/prepare-hot.mjs`
 * 在构建前编译生成 `./hot-ranking.generated.ts`，请勿手工编辑生成物）。
 */

/** 权威等级：official = 官方一手公告；verified = 官方一手 + 权威媒体交叉印证 */
export type AuthorityLevel = "official" | "verified";

/**
 * 信源精确度：
 * - exact    = 直达该事件的具体官方公告/博文页（最佳，点开即见原文）
 * - section  = 官方域名下的栏目/列表页（内容真实，但需在列表内再找该条）
 * - homepage = 官方站点首页/入口（最弱，仅作兜底）
 */
export type SourcePrecision = "exact" | "section" | "homepage";

/** 事件类别，决定图表配色分组 */
export type HotCategory =
  | "模型发布"
  | "产品发布"
  | "安全对齐"
  | "硬件航天"
  | "行业动态"
  | "学术公益"
  | "开源项目";

export interface HotItem {
  id: string;
  /** 事件标题 */
  title: string;
  /** 一句话客观说明（详情，默认折叠） */
  summary: string;
  /** 关键点提炼：最多 5 条，一眼看懂重点（有则优先展示） */
  keyPoints?: string[];
  /** 归属机构 */
  org: string;
  /** 类别 */
  category: HotCategory;
  /** 事件日期 YYYY-MM-DD */
  date: string;
  /** 站内热度指数，用于排序与条形图 */
  heat: number;
  /** 权威等级 */
  authority: AuthorityLevel;
  /** 信源精确度：是否直达该事件的具体官方页 */
  precision: SourcePrecision;
  /** 官方信源名称 */
  sourceName: string;
  /** 官方信源链接 */
  sourceUrl: string;
  /** 交叉印证的权威媒体（可选） */
  refs?: { name: string; url: string }[];
  /** 关联站内文章（可选） */
  article?: string;
}

export { hotRanking, hotRankingUpdatedAt } from "./hot-ranking.generated.js";
